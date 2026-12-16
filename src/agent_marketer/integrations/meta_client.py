"""Read-only Meta Graph API v21.0 client with rate-limit awareness and portfolio sweep."""

from __future__ import annotations

import json
import mimetypes
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

from agent_marketer.integrations.meta_credentials import compute_appsecret_proof
from agent_marketer.integrations.meta_token_vault import TokenVault

GRAPH_BASE = "https://graph.facebook.com/v21.0"


class MetaAPIError(RuntimeError):
    """Structured Meta Graph API error."""

    def __init__(self, code: int | None, subcode: int | None, message: str) -> None:
        self.code = code
        self.subcode = subcode
        super().__init__(message)


class MetaGraphClient:
    """Rate-limit-aware read-only client backed by TokenVault."""

    def __init__(self, vault: TokenVault, app_secret: str | None = None, max_retries: int = 2) -> None:
        self.vault = vault
        self.app_secret = app_secret
        self.max_retries = max_retries
        self.last_usage: dict[str, Any] = {}

    @staticmethod
    def normalize_account_id(account_id: str) -> str:
        return account_id if account_id.startswith("act_") else f"act_{account_id}"

    def _resolve_token(self, account_id: str, access_token: str | None = None) -> str:
        if access_token:
            return access_token
        stored = self.vault.get_token(self.normalize_account_id(account_id))
        if not stored:
            raise ValueError(f"No stored token found in TokenVault for {account_id}")
        return stored.access_token

    def _proof(self, access_token: str) -> str | None:
        secret = self.app_secret if self.app_secret is not None else self.vault.get_setting("META_APP_SECRET")
        return compute_appsecret_proof(access_token, secret or None)

    def get(self, path: str, params: dict[str, Any] | None = None, *, access_token: str) -> dict[str, Any]:
        """Execute a GET request against Graph API v21.0 with appsecret_proof and rate-limit backoff."""
        query = dict(params or {})
        query["access_token"] = access_token
        proof = self._proof(access_token)
        if proof:
            query["appsecret_proof"] = proof
        url = f"{GRAPH_BASE}/{path.lstrip('/')}?{urllib.parse.urlencode(query)}"

        for attempt in range(self.max_retries + 1):
            try:
                with urllib.request.urlopen(url, timeout=20) as resp:
                    self._capture_usage(resp.headers)
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8", errors="ignore")
                err = self._parse_error(body, exc.code)
                if exc.code in (429, 500, 502, 503) or err.code in (4, 17, 32, 613):
                    if attempt < self.max_retries:
                        time.sleep(min(2**attempt, 4))
                        continue
                raise err from exc
        raise MetaAPIError(None, None, "Exhausted retries")

    def _capture_usage(self, headers: Any) -> None:
        for key in ("X-Business-Use-Case-Usage", "X-App-Usage"):
            raw = headers.get(key)
            if raw:
                try:
                    self.last_usage[key] = json.loads(raw)
                except json.JSONDecodeError:
                    pass

    @staticmethod
    def _parse_error(body: str, status_code: int) -> MetaAPIError:
        try:
            err = json.loads(body).get("error", {})
            code = err.get("code")
            subcode = err.get("error_subcode")
            msg = err.get("message", body)
            if code == 190:
                msg = f"Token expired or invalid (code 190): {msg}"
            return MetaAPIError(code=code, subcode=subcode, message=msg)
        except json.JSONDecodeError:
            return MetaAPIError(code=status_code, subcode=None, message=body or f"HTTP {status_code}")

    ZERO_DECIMAL_CURRENCIES = frozenset({"JPY", "KRW", "VND", "CLP", "ISK", "PYG", "UGX", "RWF", "GNF", "MGA", "XOF", "XAF"})

    ACCOUNT_STATUS_MAP: dict[int, tuple[str, str]] = {
        1: ("نشط", "ok"),
        2: ("معطّل", "warn"),
        3: ("غير مسدّد", "warn"),
        7: ("قيد المراجعة", "warn"),
        8: ("قيد التسوية", "warn"),
        9: ("فترة سماح", "warn"),
        100: ("قيد الإغلاق", "muted"),
        101: ("مغلق", "muted"),
    }

    DISABLE_REASON_MAP: dict[int, str] = {
        0: "",
        1: "انتهاك سياسات الإعلانات",
        2: "مراجعة الهوية/النشاط",
        3: "مشكلة في الدفع/الرصيد",
        4: "نشاط غير معتاد",
        5: "عدم نشاط طويل",
    }

    RESULT_LABELS_AR: dict[str, str] = {
        "onsite_conversion.messaging_conversation_started_7d": "محادثات رسائل",
        "onsite_conversion.total_messaging_connection": "تواصل رسائل",
        "purchase": "مشتريات",
        "omni_purchase": "مشتريات",
        "offsite_conversion.fb_pixel_purchase": "مشتريات",
        "lead": "عملاء محتملون",
        "onsite_conversion.lead_grouped": "عملاء محتملون",
        "offsite_conversion.fb_pixel_lead": "عملاء محتملون",
        "complete_registration": "تسجيلات",
        "link_click": "نقرات رابط",
        "landing_page_view": "مشاهدات صفحة",
        "post_engagement": "تفاعل مع المنشور",
        "video_view": "مشاهدات فيديو",
        "clicks": "نقرات",
        "reach": "وصول",
    }

    PRIMARY_ACTION_TYPES = (
        "purchase",
        "omni_purchase",
        "offsite_conversion.fb_pixel_purchase",
        "lead",
        "onsite_conversion.lead_grouped",
        "offsite_conversion.fb_pixel_lead",
        "onsite_conversion.messaging_conversation_started_7d",
        "onsite_conversion.total_messaging_connection",
        "complete_registration",
        "link_click",
        "landing_page_view",
        "post_engagement",
        "video_view",
    )

    @classmethod
    def _minor_to_major(cls, raw: Any, currency: str | None) -> float:
        if raw in (None, "", "—"):
            return 0.0
        try:
            val = float(raw)
        except (TypeError, ValueError):
            return 0.0
        if (currency or "").upper() in cls.ZERO_DECIMAL_CURRENCIES:
            return round(val, 2)
        return round(val / 100.0, 2)

    @classmethod
    def _major_to_minor(cls, amount_major: float, currency: str | None = None) -> int:
        if amount_major <= 0:
            raise ValueError("amount_major must be positive")
        cur = (currency or "").upper()
        return round(amount_major) if cur in cls.ZERO_DECIMAL_CURRENCIES else round(amount_major * 100)

    @classmethod
    def _resolve_action_priority(cls, objective: str = "", optimization_goal: str = "") -> tuple[str, ...]:
        goal = optimization_goal.upper().strip()
        obj = objective.upper().strip()
        msg_types = ("onsite_conversion.messaging_conversation_started_7d", "onsite_conversion.total_messaging_connection")
        lead_types = ("lead", "onsite_conversion.lead_grouped", "offsite_conversion.fb_pixel_lead")
        sale_types = ("purchase", "omni_purchase", "offsite_conversion.fb_pixel_purchase")
        traffic_types = ("link_click", "landing_page_view")

        if goal == "CONVERSATIONS" or obj == "MESSAGES":
            head = msg_types
        elif goal in ("LEAD_GENERATION", "QUALITY_LEAD") or obj in ("OUTCOME_LEADS", "LEAD_GENERATION"):
            head = lead_types
        elif goal in ("OFFSITE_CONVERSIONS", "VALUE") or obj in ("OUTCOME_SALES", "CONVERSIONS"):
            head = sale_types
        elif goal in ("LINK_CLICKS", "LANDING_PAGE_VIEWS") or obj in ("OUTCOME_TRAFFIC", "LINK_CLICKS"):
            head = traffic_types
        elif goal in ("POST_ENGAGEMENT", "PAGE_LIKES") or obj == "POST_ENGAGEMENT":
            head = ("post_engagement", *msg_types)
        elif goal == "THRUPLAY" or obj == "VIDEO_VIEWS":
            head = ("video_view",)
        else:
            return cls.PRIMARY_ACTION_TYPES
        return head + tuple(t for t in cls.PRIMARY_ACTION_TYPES if t not in head)

    def probe(self, account_id: str, access_token: str | None = None) -> dict[str, Any]:
        """Inspect account status, disable reason, currency, timezone, balance, funding source, and spend_cap."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id, access_token)
        data = self.get(
            norm_id,
            {
                "fields": (
                    "id,name,account_status,disable_reason,currency,timezone_name,"
                    "amount_spent,spend_cap,balance,funding_source_details"
                )
            },
            access_token=tok,
        )
        currency = str(data.get("currency") or "")
        st_code = int(data.get("account_status") or 0) if str(data.get("account_status") or "").isdigit() else 0
        st_label, st_tone = self.ACCOUNT_STATUS_MAP.get(st_code, (f"حالة {st_code}" if st_code else "غير معروف", "muted"))
        dr_code = int(data.get("disable_reason") or 0) if str(data.get("disable_reason") or "").isdigit() else 0
        dr_label = self.DISABLE_REASON_MAP.get(dr_code, f"سبب {dr_code}" if dr_code else "")

        bal_major = self._minor_to_major(data.get("balance"), currency)
        spent_major = self._minor_to_major(data.get("amount_spent"), currency)
        cap_major = self._minor_to_major(data.get("spend_cap"), currency)
        rem_cap = round(max(0.0, cap_major - spent_major), 2) if cap_major > 0 else None
        funding_details = data.get("funding_source_details") or {}
        funding_display = str(funding_details.get("display_string") or "") if isinstance(funding_details, dict) else ""

        enriched = {
            **data,
            "balance_major": bal_major,
            "amount_spent_major": spent_major,
            "spend_cap_major": cap_major,
            "remaining_cap": rem_cap,
            "funding_display": funding_display,
            "account_status_label": st_label,
            "account_status_tone": st_tone,
            "disable_reason_label": dr_label,
        }
        self.vault.record_probe(norm_id, "graph_client", f"status={data.get('account_status')}")
        return enriched

    @classmethod
    def _extract_metrics(
        cls,
        metric: dict[str, Any],
        *,
        objective: str = "",
        optimization_goal: str = "",
    ) -> dict[str, Any]:
        spend = round(float(metric.get("spend", 0) or 0), 2)
        impressions = int(float(metric.get("impressions", 0) or 0))
        reach = int(float(metric.get("reach", 0) or 0))
        clicks = int(float(metric.get("clicks", 0) or 0))
        ctr = round(float(metric.get("ctr", 0) or 0), 2)
        freq = round(float(metric.get("frequency", 0) or 0), 2)
        cpc = round(float(metric.get("cpc", 0) or 0), 2)
        if cpc == 0 and clicks > 0 and spend > 0:
            cpc = round(spend / clicks, 2)
        cpm = round(float(metric.get("cpm", 0) or 0), 2)
        if cpm == 0 and impressions > 0 and spend > 0:
            cpm = round((spend / impressions) * 1000, 2)

        actions = metric.get("actions") or []
        action_map = {str(a.get("action_type", "")): float(a.get("value", 0) or 0) for a in actions if isinstance(a, dict)}
        results = 0.0
        result_type = ""
        for atype in cls._resolve_action_priority(objective, optimization_goal):
            if action_map.get(atype, 0) > 0:
                results = round(action_map[atype], 2)
                result_type = atype
                break
        if results == 0 and optimization_goal.upper() == "REACH" and reach > 0:
            results = float(reach)
            result_type = "reach"
        elif results == 0 and clicks > 0:
            results = float(clicks)
            result_type = "clicks"
        cpr = round(spend / results, 2) if results > 0 and spend > 0 else 0.0
        return {
            "spend": spend,
            "impressions": impressions,
            "reach": reach,
            "clicks": clicks,
            "ctr": ctr,
            "cpc": cpc,
            "cpm": cpm,
            "frequency": freq,
            "results": int(results) if results == int(results) else results,
            "result_type": result_type,
            "result_label": cls.RESULT_LABELS_AR.get(result_type, result_type),
            "cost_per_result": cpr,
        }

    def insights(self, account_id: str, date_preset: str = "last_7d", level: str = "campaign", access_token: str | None = None) -> list[dict[str, Any]]:
        """Fetch deduplicated campaign/ad insights for an account."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id, access_token)
        data = self.get(
            f"{norm_id}/insights",
            {
                "date_preset": date_preset,
                "level": level,
                "fields": "campaign_id,campaign_name,spend,impressions,reach,clicks,ctr,cpc,cpm,frequency,actions",
                "limit": 100,
            },
            access_token=tok,
        )
        return data.get("data", [])

    def sync_portfolio_accounts(self, business_id: str, access_token: str, provider_type: str = "partner_agency") -> list[dict[str, Any]]:
        """Discover owned and partner client ad accounts under a Business Portfolio."""
        discovered: dict[str, dict[str, Any]] = {}
        for edge in ("owned_ad_accounts", "client_ad_accounts"):
            try:
                res = self.get(
                    f"{business_id}/{edge}",
                    {"fields": "id,name,account_status,currency", "limit": 100},
                    access_token=access_token,
                )
                for acc in res.get("data", []):
                    acc_id = acc["id"]
                    discovered[acc_id] = {**acc, "edge": edge}
                    self.vault.store_token(
                        account_id=acc_id,
                        access_token=access_token,
                        provider_type=provider_type,
                        scopes="ads_read",
                        client_slug=acc.get("name"),
                    )
            except MetaAPIError:
                continue
        return list(discovered.values())

    def sweep_portfolio(self, date_preset: str = "last_7d") -> list[dict[str, Any]]:
        """Run a read-only health & spend/fatigue sweep across all Meta accounts in TokenVault."""
        results: list[dict[str, Any]] = []
        for entry in self.vault.list_status(platform="meta"):
            acc_id = str(entry["account_id"])
            try:
                info = self.probe(acc_id)
                rows = self.insights(acc_id, date_preset=date_preset, level="account")
                em = self._extract_metrics(rows[0] if rows else {})
                results.append(
                    {
                        "account_id": acc_id,
                        "name": info.get("name") or entry.get("client_slug"),
                        "currency": info.get("currency"),
                        "account_status": info.get("account_status"),
                        "account_status_label": info.get("account_status_label"),
                        "account_status_tone": info.get("account_status_tone"),
                        "disable_reason_label": info.get("disable_reason_label"),
                        "timezone_name": info.get("timezone_name"),
                        "balance": info.get("balance_major", 0.0),
                        "amount_spent": info.get("amount_spent_major", 0.0),
                        "spend_cap": info.get("spend_cap"),
                        "spend_cap_major": info.get("spend_cap_major", 0.0),
                        "remaining_cap": info.get("remaining_cap"),
                        "funding_display": info.get("funding_display", ""),
                        **em,
                        "fatigue_warning": em["frequency"] > 4.0,
                        "expires_soon": entry.get("expires_soon", False),
                    }
                )
            except Exception as exc:
                results.append({"account_id": acc_id, "error": str(exc), "expires_soon": entry.get("expires_soon", False)})
        self.vault.save_sweep_cache(date_preset, results)
        return results

    @staticmethod
    def _serialize_form_value(val: Any) -> str:
        if isinstance(val, bool):
            return "true" if val else "false"
        if isinstance(val, (dict, list)):
            return json.dumps(val, ensure_ascii=False)
        return str(val)

    def post(self, path: str, payload: dict[str, Any], *, access_token: str) -> dict[str, Any]:
        """Execute a POST request against Graph API v21.0 with appsecret_proof."""
        body_params = {k: self._serialize_form_value(v) for k, v in payload.items() if v is not None}
        body_params["access_token"] = access_token
        proof = self._proof(access_token)
        if proof:
            body_params["appsecret_proof"] = proof
        encoded = urllib.parse.urlencode(body_params).encode("utf-8")
        req = urllib.request.Request(f"{GRAPH_BASE}/{path.lstrip('/')}", data=encoded, method="POST")
        for attempt in range(self.max_retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=20) as resp:
                    self._capture_usage(resp.headers)
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                err = self._parse_error(exc.read().decode("utf-8", errors="ignore"), exc.code)
                if exc.code in (429, 500, 502, 503) or err.code in (4, 17, 32, 613):
                    if attempt < self.max_retries:
                        time.sleep(min(2**attempt, 4))
                        continue
                raise err from exc
        raise MetaAPIError(None, None, "Exhausted retries")

    def post_multipart(
        self,
        path: str,
        fields: dict[str, Any],
        files: dict[str, str | Path],
        *,
        access_token: str,
        timeout: int = 90,
    ) -> dict[str, Any]:
        """Execute a multipart/form-data POST request against Graph API v21.0."""
        boundary = f"----AgentMarketerBoundary{uuid.uuid4().hex}"
        chunks: list[bytes] = []

        all_fields = {k: self._serialize_form_value(v) for k, v in fields.items() if v is not None}
        all_fields["access_token"] = access_token
        proof = self._proof(access_token)
        if proof:
            all_fields["appsecret_proof"] = proof

        for key, val in all_fields.items():
            chunks.append(f"--{boundary}\r\n".encode("utf-8"))
            chunks.append(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("utf-8"))
            chunks.append(val.encode("utf-8"))
            chunks.append(b"\r\n")

        for field_name, raw_path in files.items():
            fpath = Path(raw_path)
            if not fpath.is_file():
                raise FileNotFoundError(f"Media file not found: {fpath}")
            mime = mimetypes.guess_type(fpath.name)[0] or "application/octet-stream"
            chunks.append(f"--{boundary}\r\n".encode("utf-8"))
            chunks.append(
                f'Content-Disposition: form-data; name="{field_name}"; filename="{fpath.name}"\r\n'.encode("utf-8")
            )
            chunks.append(f"Content-Type: {mime}\r\n\r\n".encode("utf-8"))
            chunks.append(fpath.read_bytes())
            chunks.append(b"\r\n")

        chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(chunks)
        req = urllib.request.Request(
            f"{GRAPH_BASE}/{path.lstrip('/')}",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            method="POST",
        )
        for attempt in range(self.max_retries + 1):
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    self._capture_usage(resp.headers)
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                err = self._parse_error(exc.read().decode("utf-8", errors="ignore"), exc.code)
                if exc.code in (429, 500, 502, 503) or err.code in (4, 17, 32, 613):
                    if attempt < self.max_retries:
                        time.sleep(min(2**attempt, 4))
                        continue
                raise err from exc
        raise MetaAPIError(None, None, "Exhausted retries")

    def get_campaigns_with_insights(self, account_id: str, date_preset: str = "last_7d") -> list[dict[str, Any]]:
        """Fetch campaigns (with inline adset goals/budgets) merged with their insights."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        camps = self.get(
            f"{norm_id}/campaigns",
            {
                "fields": "id,name,effective_status,daily_budget,lifetime_budget,objective,adsets{optimization_goal,daily_budget,lifetime_budget,effective_status}",
                "limit": 100,
            },
            access_token=tok,
        ).get("data", [])
        ins_rows = self.insights(norm_id, date_preset=date_preset, level="campaign", access_token=tok)
        ins_map = {str(r.get("campaign_id")): r for r in ins_rows}

        merged: list[dict[str, Any]] = []
        for c in camps:
            cid = str(c["id"])
            adsets_raw = (c.get("adsets") or {}).get("data") or []
            active_adsets = [a for a in adsets_raw if str(a.get("effective_status") or "").upper() == "ACTIVE"]
            goal_source = active_adsets or adsets_raw
            primary_goal = str(goal_source[0].get("optimization_goal") or "") if goal_source else ""
            objective = str(c.get("objective") or "")

            em = self._extract_metrics(ins_map.get(cid, {}), objective=objective, optimization_goal=primary_goal)
            daily_minor = c.get("daily_budget")
            lifetime_minor = c.get("lifetime_budget")
            budget_mode = "CBO" if (daily_minor or lifetime_minor) else "ABO"
            abo_daily = round(
                sum(float(a.get("daily_budget") or 0) / 100 for a in (active_adsets or adsets_raw) if a.get("daily_budget")),
                2,
            )
            merged.append(
                {
                    "id": cid,
                    "name": c.get("name"),
                    "effective_status": c.get("effective_status"),
                    "objective": objective,
                    "optimization_goal": primary_goal,
                    "budget_mode": budget_mode,
                    "adset_count": len(adsets_raw),
                    "abo_daily_budget": abo_daily if abo_daily > 0 else None,
                    "daily_budget": round(int(daily_minor) / 100, 2) if daily_minor else None,
                    "lifetime_budget": round(int(lifetime_minor) / 100, 2) if lifetime_minor else None,
                    **em,
                }
            )
        return merged

    def get_adsets_with_insights(
        self,
        account_id: str,
        campaign_id: str,
        date_preset: str = "last_7d",
        *,
        objective: str = "",
    ) -> list[dict[str, Any]]:
        """Fetch ad sets under a campaign merged with adset-level insights."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        adsets = self.get(
            f"{campaign_id}/adsets",
            {"fields": "id,name,effective_status,daily_budget,lifetime_budget,optimization_goal,bid_strategy", "limit": 100},
            access_token=tok,
        ).get("data", [])
        ins_rows = self.get(
            f"{campaign_id}/insights",
            {
                "date_preset": date_preset,
                "level": "adset",
                "fields": "adset_id,spend,impressions,reach,clicks,ctr,cpc,cpm,frequency,actions",
                "limit": 100,
            },
            access_token=tok,
        ).get("data", [])
        ins_map = {str(r.get("adset_id")): r for r in ins_rows}

        merged: list[dict[str, Any]] = []
        for s in adsets:
            sid = str(s["id"])
            goal = str(s.get("optimization_goal") or "")
            daily_minor = s.get("daily_budget")
            merged.append(
                {
                    "id": sid,
                    "name": s.get("name"),
                    "effective_status": s.get("effective_status"),
                    "optimization_goal": goal,
                    "bid_strategy": s.get("bid_strategy") or "",
                    "daily_budget": round(int(daily_minor) / 100, 2) if daily_minor else None,
                    **self._extract_metrics(ins_map.get(sid, {}), objective=objective, optimization_goal=goal),
                }
            )
        return merged

    def get_ads_with_insights(
        self,
        account_id: str,
        campaign_id: str,
        date_preset: str = "last_7d",
        *,
        objective: str = "",
        optimization_goal: str = "",
    ) -> list[dict[str, Any]]:
        """Fetch ads under a campaign merged with ad-level insights."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        ads = self.get(
            f"{campaign_id}/ads",
            {"fields": "id,name,effective_status", "limit": 100},
            access_token=tok,
        ).get("data", [])
        ins_rows = self.get(
            f"{campaign_id}/insights",
            {
                "date_preset": date_preset,
                "level": "ad",
                "fields": "ad_id,spend,impressions,reach,clicks,ctr,cpc,cpm,frequency,actions",
                "limit": 100,
            },
            access_token=tok,
        ).get("data", [])
        ins_map = {str(r.get("ad_id")): r for r in ins_rows}

        return [
            {
                "id": str(a["id"]),
                "name": a.get("name"),
                "effective_status": a.get("effective_status"),
                **self._extract_metrics(ins_map.get(str(a["id"]), {}), objective=objective, optimization_goal=optimization_goal),
            }
            for a in ads
        ]

    def set_entity_status(self, account_id: str, entity_id: str, status: str) -> dict[str, Any]:
        """Update campaign or ad status (ACTIVE/PAUSED) with audit logging."""
        if status not in ("ACTIVE", "PAUSED"):
            raise ValueError("status must be ACTIVE or PAUSED")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        res = self.post(entity_id, {"status": status}, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"set_status:{entity_id}={status}")
        return res

    def update_campaign_budget(self, account_id: str, campaign_id: str, daily_budget_major: float, currency: str | None = None) -> dict[str, Any]:
        """Update campaign daily_budget (major currency units) with audit logging."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        minor = self._major_to_minor(daily_budget_major, currency)
        res = self.post(campaign_id, {"daily_budget": str(minor)}, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"set_budget:{campaign_id}={minor}")
        return res

    def get_permissions(self, account_id: str) -> list[dict[str, Any]]:
        """Inspect granted/declined permissions for the stored account token."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        return self.get("me/permissions", access_token=tok).get("data", [])

    # ------------------------------------------------------------------
    # Paid Ads Campaign Creation (PAUSED by default)
    # ------------------------------------------------------------------

    def upload_ad_image(self, account_id: str, image_path: str | Path) -> dict[str, Any]:
        """Upload a local image to /{account_id}/adimages and return hash + url."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        fpath = Path(image_path)
        res = self.post_multipart(f"{norm_id}/adimages", {}, {"filename": fpath}, access_token=tok)
        images = res.get("images", {})
        info = images.get(fpath.name) or (next(iter(images.values())) if images else {})
        self.vault.record_probe(norm_id, "mutation", f"upload_image:{fpath.name}:{info.get('hash', '')}")
        return {"hash": info.get("hash"), "url": info.get("url"), "raw": res}

    def upload_ad_video(self, account_id: str, video_path: str | Path, *, title: str | None = None) -> dict[str, Any]:
        """Upload a local video to /{account_id}/advideos and return video id."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        fpath = Path(video_path)
        fields = {"title": title or fpath.stem}
        res = self.post_multipart(f"{norm_id}/advideos", fields, {"source": fpath}, access_token=tok, timeout=180)
        self.vault.record_probe(norm_id, "mutation", f"upload_video:{fpath.name}:{res.get('id', '')}")
        return res

    def create_campaign(
        self,
        account_id: str,
        name: str,
        objective: str,
        *,
        daily_budget_major: float | None = None,
        currency: str | None = None,
        status: str = "PAUSED",
        special_ad_categories: list[str] | None = None,
        bid_strategy: str | None = None,
        allow_active: bool = False,
    ) -> dict[str, Any]:
        """Create a Meta Ads campaign (PAUSED by default)."""
        if status not in ("PAUSED", "ACTIVE"):
            raise ValueError("status must be PAUSED or ACTIVE")
        if status == "ACTIVE" and not allow_active:
            raise ValueError("New campaigns must default to PAUSED unless allow_active=True.")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        payload: dict[str, Any] = {
            "name": name,
            "objective": objective,
            "status": status,
            "special_ad_categories": special_ad_categories if special_ad_categories is not None else [],
        }
        if daily_budget_major is not None:
            payload["daily_budget"] = str(self._major_to_minor(daily_budget_major, currency))
            payload["bid_strategy"] = bid_strategy or "LOWEST_COST_WITHOUT_CAP"
        res = self.post(f"{norm_id}/campaigns", payload, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"create_campaign:{res.get('id', '')}:{status}")
        return res

    def create_adset(
        self,
        account_id: str,
        campaign_id: str,
        name: str,
        *,
        optimization_goal: str,
        targeting: dict[str, Any],
        billing_event: str = "IMPRESSIONS",
        promoted_object: dict[str, Any] | None = None,
        destination_type: str | None = None,
        daily_budget_major: float | None = None,
        currency: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        status: str = "PAUSED",
        allow_active: bool = False,
    ) -> dict[str, Any]:
        """Create a Meta Ad Set (PAUSED by default) with Advantage+ age normalization."""
        if status not in ("PAUSED", "ACTIVE"):
            raise ValueError("status must be PAUSED or ACTIVE")
        if status == "ACTIVE" and not allow_active:
            raise ValueError("New ad sets must default to PAUSED unless allow_active=True.")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)

        norm_targeting = dict(targeting)
        auto = norm_targeting.get("targeting_automation")
        if isinstance(auto, dict) and auto.get("advantage_audience") == 1:
            if "age_max" in norm_targeting and int(norm_targeting["age_max"]) < 65:
                min_age = int(norm_targeting.get("age_min", 18))
                max_age = int(norm_targeting["age_max"])
                norm_targeting.setdefault("age_range", [min_age, max_age])
                norm_targeting["age_max"] = 65

        payload: dict[str, Any] = {
            "name": name,
            "campaign_id": campaign_id,
            "optimization_goal": optimization_goal,
            "billing_event": billing_event,
            "targeting": norm_targeting,
            "status": status,
        }
        if promoted_object is not None:
            payload["promoted_object"] = promoted_object
        if destination_type:
            payload["destination_type"] = destination_type
        if daily_budget_major is not None:
            payload["daily_budget"] = str(self._major_to_minor(daily_budget_major, currency))
        if start_time:
            payload["start_time"] = start_time
        if end_time:
            payload["end_time"] = end_time

        res = self.post(f"{norm_id}/adsets", payload, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"create_adset:{res.get('id', '')}:{status}")
        return res

    def get_creative_status(self, account_id: str, creative_id: str) -> dict[str, Any]:
        """Fetch creative status to detect WITH_ISSUES (error_subcode 1487790)."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        return self.get(creative_id, {"fields": "id,name,status"}, access_token=tok)

    def create_ad_creative(
        self,
        account_id: str,
        name: str,
        object_story_spec: dict[str, Any],
        *,
        degrees_of_freedom_spec: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create an Ad Creative and return its id."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        payload: dict[str, Any] = {"name": name, "object_story_spec": object_story_spec}
        if degrees_of_freedom_spec is not None:
            payload["degrees_of_freedom_spec"] = degrees_of_freedom_spec
        res = self.post(f"{norm_id}/adcreatives", payload, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"create_creative:{res.get('id', '')}")
        return res

    def create_ad(
        self,
        account_id: str,
        adset_id: str,
        name: str,
        creative_id: str,
        *,
        status: str = "PAUSED",
        allow_active: bool = False,
        check_creative: bool = True,
    ) -> dict[str, Any]:
        """Create an Ad (PAUSED by default) after optional WITH_ISSUES creative check."""
        if status not in ("PAUSED", "ACTIVE"):
            raise ValueError("status must be PAUSED or ACTIVE")
        if status == "ACTIVE" and not allow_active:
            raise ValueError("New ads must default to PAUSED unless allow_active=True.")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        if check_creative:
            cinfo = self.get_creative_status(norm_id, creative_id)
            if cinfo.get("status") == "WITH_ISSUES":
                raise MetaAPIError(100, 1487790, f"Creative {creative_id} has status WITH_ISSUES; aborting create_ad.")
        payload = {"name": name, "adset_id": adset_id, "creative": {"creative_id": creative_id}, "status": status}
        res = self.post(f"{norm_id}/ads", payload, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"create_ad:{res.get('id', '')}:{status}")
        return res

    # ------------------------------------------------------------------
    # Organic Publishing (Facebook Page & Instagram Graph API v21.0)
    # ------------------------------------------------------------------

    def get_page_access_token(self, account_id: str, page_id: str) -> str:
        """Exchange the stored user/system token for a Page Access Token."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        data = self.get(page_id, {"fields": "access_token"}, access_token=tok)
        page_tok = data.get("access_token")
        if not page_tok:
            raise MetaAPIError(None, None, f"Unable to retrieve Page Access Token for page {page_id}")
        return str(page_tok)

    @staticmethod
    def _validate_schedule_unix(scheduled_publish_time: int | None) -> int | None:
        if scheduled_publish_time is None:
            return None
        now = int(time.time())
        if scheduled_publish_time < now + 600:
            raise ValueError("scheduled_publish_time must be at least 10 minutes in the future.")
        if scheduled_publish_time > now + (30 * 86400):
            raise ValueError("scheduled_publish_time must be within 30 days in the future.")
        return int(scheduled_publish_time)

    def publish_fb_photo(
        self,
        account_id: str,
        page_id: str,
        image_path: str | Path,
        *,
        caption: str = "",
        scheduled_publish_time: int | None = None,
        published: bool | None = None,
    ) -> dict[str, Any]:
        """Publish or schedule a Facebook Page photo post."""
        sched = self._validate_schedule_unix(scheduled_publish_time)
        page_tok = self.get_page_access_token(account_id, page_id)
        is_pub = False if sched is not None else (True if published is None else published)
        fields: dict[str, Any] = {"caption": caption, "published": is_pub}
        if sched is not None:
            fields["scheduled_publish_time"] = sched
        res = self.post_multipart(f"{page_id}/photos", fields, {"source": Path(image_path)}, access_token=page_tok)
        self.vault.record_probe(self.normalize_account_id(account_id), "mutation", f"fb_photo:{page_id}:{res.get('id', '')}")
        return res

    def publish_fb_video(
        self,
        account_id: str,
        page_id: str,
        video_path: str | Path,
        *,
        description: str = "",
        title: str | None = None,
        scheduled_publish_time: int | None = None,
    ) -> dict[str, Any]:
        """Publish or schedule a Facebook Page video / Reel."""
        sched = self._validate_schedule_unix(scheduled_publish_time)
        page_tok = self.get_page_access_token(account_id, page_id)
        fpath = Path(video_path)
        fields: dict[str, Any] = {"description": description, "title": title or fpath.stem}
        if sched is not None:
            fields["published"] = False
            fields["scheduled_publish_time"] = sched
        res = self.post_multipart(f"{page_id}/videos", fields, {"source": fpath}, access_token=page_tok, timeout=180)
        self.vault.record_probe(self.normalize_account_id(account_id), "mutation", f"fb_video:{page_id}:{res.get('id', '')}")
        return res

    def publish_fb_photo_story(self, account_id: str, page_id: str, image_path: str | Path) -> dict[str, Any]:
        """Publish a Facebook Page photo Story (unpublished photo -> /photo_stories)."""
        page_tok = self.get_page_access_token(account_id, page_id)
        up = self.post_multipart(
            f"{page_id}/photos",
            {"published": False},
            {"source": Path(image_path)},
            access_token=page_tok,
        )
        photo_id = up.get("id")
        if not photo_id:
            raise MetaAPIError(None, None, "Failed to upload unpublished photo for Facebook Story.")
        res = self.post(f"{page_id}/photo_stories", {"photo_id": photo_id}, access_token=page_tok)
        self.vault.record_probe(self.normalize_account_id(account_id), "mutation", f"fb_story:{page_id}:{res.get('post_id', photo_id)}")
        return res

    def publish_ig_media(
        self,
        account_id: str,
        ig_user_id: str,
        *,
        media_url: str,
        caption: str = "",
        media_type: str = "IMAGE",
        max_polls: int = 12,
        poll_interval: float = 3.0,
    ) -> dict[str, Any]:
        """Publish an Instagram image, Story, or Reel from a public HTTPS URL."""
        if not media_url.startswith("https://"):
            raise ValueError("Instagram Graph API requires a publicly accessible HTTPS media_url.")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        mtype = media_type.upper()
        payload: dict[str, Any] = {"caption": caption}
        if mtype == "REELS":
            payload["media_type"] = "REELS"
            payload["video_url"] = media_url
        elif mtype == "STORIES":
            payload["media_type"] = "STORIES"
            if media_url.lower().endswith((".mp4", ".mov")):
                payload["video_url"] = media_url
            else:
                payload["image_url"] = media_url
        else:
            payload["image_url"] = media_url

        container = self.post(f"{ig_user_id}/media", payload, access_token=tok)
        creation_id = container.get("id")
        if not creation_id:
            raise MetaAPIError(None, None, "Instagram media container creation failed.")

        if mtype in ("REELS", "STORIES"):
            for _ in range(max_polls):
                status_info = self.get(str(creation_id), {"fields": "status_code"}, access_token=tok)
                code = status_info.get("status_code")
                if code == "FINISHED":
                    break
                if code == "ERROR":
                    raise MetaAPIError(None, None, f"Instagram media container {creation_id} failed processing.")
                time.sleep(poll_interval)

        res = self.post(f"{ig_user_id}/media_publish", {"creation_id": creation_id}, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"ig_publish:{ig_user_id}:{res.get('id', '')}")
        return res

    # ------------------------------------------------------------------
    # Automated Rules (adrules_library) & Objective-Aware Watchdog
    # ------------------------------------------------------------------

    def list_ad_rules(self, account_id: str, *, limit: int = 50) -> list[dict[str, Any]]:
        """List Meta Automated Rules configured on an ad account."""
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        return self.get(
            f"{norm_id}/adrules_library",
            {"fields": "id,name,status,evaluation_spec,execution_spec,schedule_spec", "limit": limit},
            access_token=tok,
        ).get("data", [])

    def create_ad_rule(
        self,
        account_id: str,
        name: str,
        *,
        evaluation_spec: dict[str, Any],
        execution_spec: dict[str, Any],
        schedule_spec: dict[str, Any],
        status: str = "ENABLED",
    ) -> dict[str, Any]:
        """Create a Meta Automated Rule on /{account_id}/adrules_library."""
        if status not in ("ENABLED", "DISABLED"):
            raise ValueError("status must be ENABLED or DISABLED")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        res = self.post(
            f"{norm_id}/adrules_library",
            {
                "name": name,
                "status": status,
                "evaluation_spec": evaluation_spec,
                "execution_spec": execution_spec,
                "schedule_spec": schedule_spec,
            },
            access_token=tok,
        )
        self.vault.record_probe(norm_id, "mutation", f"create_ad_rule:{res.get('id', '')}:{name}")
        return res

    def set_ad_rule_status(self, account_id: str, rule_id: str, status: str) -> dict[str, Any]:
        """Enable or disable an existing Meta Automated Rule."""
        if status not in ("ENABLED", "DISABLED"):
            raise ValueError("status must be ENABLED or DISABLED")
        norm_id = self.normalize_account_id(account_id)
        tok = self._resolve_token(norm_id)
        res = self.post(rule_id, {"status": status}, access_token=tok)
        self.vault.record_probe(norm_id, "mutation", f"set_ad_rule_status:{rule_id}={status}")
        return res

    def evaluate_account_health(
        self,
        account_id: str,
        *,
        date_preset: str = "last_3d",
        max_cpa: float | None = None,
        min_ctr: float = 1.0,
        max_frequency: float = 4.0,
        min_cap_days: float = 3.0,
    ) -> dict[str, Any]:
        """Objective-aware read-only health & spend-cap runway diagnostic."""
        norm_id = self.normalize_account_id(account_id)
        probe_info = self.probe(norm_id)
        campaigns = self.get_campaigns_with_insights(norm_id, date_preset=date_preset)

        active_daily_budget = sum(
            float(c.get("daily_budget") or c.get("abo_daily_budget") or 0.0)
            for c in campaigns
            if c.get("effective_status") == "ACTIVE"
        )
        rem_cap = probe_info.get("remaining_cap")
        runway_days = round(float(rem_cap) / active_daily_budget, 2) if (rem_cap is not None and active_daily_budget > 0) else None

        alerts: list[dict[str, Any]] = []
        if runway_days is not None and runway_days < min_cap_days:
            alerts.append(
                {
                    "severity": "warning",
                    "code": "spend_cap_runway_low",
                    "detail": f"Remaining spend cap ({rem_cap}) covers ~{runway_days} days at {active_daily_budget}/day.",
                }
            )

        for camp in campaigns:
            spend = float(camp.get("spend") or 0.0)
            if spend <= 0:
                continue
            ctr = float(camp.get("ctr") or 0.0)
            freq = float(camp.get("frequency") or 0.0)
            cpr = camp.get("cost_per_result")
            if freq > max_frequency:
                alerts.append(
                    {
                        "severity": "warning",
                        "code": "creative_fatigue",
                        "campaign_id": camp["id"],
                        "campaign_name": camp.get("name"),
                        "detail": f"Frequency {freq:.2f}x exceeds {max_frequency:.2f}x.",
                    }
                )
            if ctr < min_ctr:
                alerts.append(
                    {
                        "severity": "warning",
                        "code": "low_ctr",
                        "campaign_id": camp["id"],
                        "campaign_name": camp.get("name"),
                        "detail": f"CTR {ctr:.2f}% is below {min_ctr:.2f}%.",
                    }
                )
            if max_cpa is not None and cpr not in (None, "—") and float(cpr) > max_cpa:
                alerts.append(
                    {
                        "severity": "warning",
                        "code": "high_cost_per_result",
                        "campaign_id": camp["id"],
                        "campaign_name": camp.get("name"),
                        "detail": f"Cost per result ({cpr}) exceeds target ({max_cpa}).",
                    }
                )

        return {
            "account_id": norm_id,
            "currency": probe_info.get("currency"),
            "account_status": probe_info.get("account_status_label"),
            "remaining_cap": rem_cap,
            "active_daily_budget": round(active_daily_budget, 2),
            "cap_runway_days": runway_days,
            "date_preset": date_preset,
            "campaigns_evaluated": len(campaigns),
            "alerts": alerts,
        }
