"""Read-only Google Ads GAQL REST client & Google Ads Editor CSV tools backed by TokenVault."""

from __future__ import annotations

import csv
import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

from agent_marketer.integrations.meta_token_vault import TokenVault

GOOGLE_ADS_API_BASE = "https://googleads.googleapis.com/v26"
GOOGLE_OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"
GAQL_LIBRARY_PATH = Path(__file__).resolve().parents[3] / "tools" / "google_ads" / "gaql_library.yaml"


def normalize_customer_id(customer_id: str) -> str:
    """Normalize a Google Ads customer ID to digits only (no hyphens)."""
    return re.sub(r"[^0-9]", "", customer_id.strip())


def resolve_date_range(date_preset: str) -> tuple[str, str]:
    """Convert preset name into finite YYYY-MM-DD bounds required by GAQL."""
    today = date.today()
    if date_preset == "today":
        return today.isoformat(), today.isoformat()
    if date_preset == "yesterday":
        y = today - timedelta(days=1)
        return y.isoformat(), y.isoformat()
    if date_preset == "last_14d":
        return (today - timedelta(days=13)).isoformat(), today.isoformat()
    if date_preset == "last_30d":
        return (today - timedelta(days=29)).isoformat(), today.isoformat()
    if date_preset == "this_month":
        return today.replace(day=1).isoformat(), today.isoformat()
    if date_preset == "last_month":
        first_this = today.replace(day=1)
        last_prev = first_this - timedelta(days=1)
        return last_prev.replace(day=1).isoformat(), last_prev.isoformat()
    return (today - timedelta(days=6)).isoformat(), today.isoformat()


def load_gaql_presets(path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Load canonical GAQL presets from tools/google_ads/gaql_library.yaml."""
    target = path or GAQL_LIBRARY_PATH
    if not target.is_file():
        return {}
    data = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
    return dict(data.get("presets") or {})


def build_gaql_from_preset(preset_name: str, date_preset: str = "last_7d", extra_conditions: list[str] | None = None) -> str:
    """Build a GAQL query string from a named preset in gaql_library.yaml."""
    presets = load_gaql_presets()
    preset = presets.get(preset_name)
    if not preset:
        raise ValueError(f"Unknown GAQL preset: {preset_name}")
    start_date, end_date = resolve_date_range(date_preset)
    fields = ", ".join(preset["fields"])
    resource = preset["resource"]
    conds = [c.format(start_date=start_date, end_date=end_date) for c in preset.get("conditions", [])]
    if extra_conditions:
        conds.extend(extra_conditions)
    query = f"SELECT {fields} FROM {resource}"
    if conds:
        query += " WHERE " + " AND ".join(conds)
    if preset.get("orderings"):
        query += " ORDER BY " + ", ".join(preset["orderings"])
    if preset.get("limit"):
        query += f" LIMIT {int(preset['limit'])}"
    return query


class GoogleAdsAPIError(RuntimeError):
    """Structured Google Ads API error."""


class GoogleAdsClient:
    """Read-only Google Ads GAQL client and Google Ads Editor CSV adapter."""

    def __init__(self, vault: TokenVault, gaql_path: Path | None = None) -> None:
        self.vault = vault
        self.gaql_path = gaql_path or GAQL_LIBRARY_PATH

    def _refresh_oauth_access_token(self, client_id: str, client_secret: str, refresh_token: str) -> str:
        """Exchange an OAuth refresh token for a short-lived Google Ads access token."""
        body = urllib.parse.urlencode(
            {
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            GOOGLE_OAUTH_TOKEN_URL,
            data=body,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")
            raise GoogleAdsAPIError(f"فشل تجديد Google OAuth Token: {err_body or exc.code}") from exc

        access_tok = str(data.get("access_token") or "").strip()
        if not access_tok:
            raise GoogleAdsAPIError("استجابة Google OAuth لم تتضمن access_token.")
        expires_in = max(120, int(data.get("expires_in", 3600) or 3600) - 120)
        exp_iso = (datetime.now(timezone.utc) + timedelta(seconds=expires_in)).isoformat()
        self.vault.set_setting("GOOGLE_ADS_OAUTH_ACCESS_TOKEN", access_tok, category="google_ads", is_secret=True)
        self.vault.set_setting("GOOGLE_ADS_OAUTH_EXPIRES_AT", exp_iso, category="google_ads", is_secret=False)
        return access_tok

    def _resolve_access_token(self, customer_id: str | None = None) -> str:
        if customer_id:
            norm = normalize_customer_id(customer_id)
            stored = self.vault.get_token(norm)
            if stored and stored.access_token and stored.access_token not in ("csv-import", "env-adc", "oauth-vault"):
                return stored.access_token

        cached_tok = self.vault.get_setting("GOOGLE_ADS_OAUTH_ACCESS_TOKEN")
        cached_exp = self.vault.get_setting("GOOGLE_ADS_OAUTH_EXPIRES_AT")
        if cached_tok and cached_exp:
            try:
                if datetime.now(timezone.utc) < datetime.fromisoformat(cached_exp):
                    return cached_tok
            except ValueError:
                pass

        client_id = self.vault.get_setting("GOOGLE_ADS_CLIENT_ID")
        client_secret = self.vault.get_setting("GOOGLE_ADS_CLIENT_SECRET")
        refresh_tok = self.vault.get_setting("GOOGLE_ADS_REFRESH_TOKEN")
        if client_id and client_secret and refresh_tok:
            return self._refresh_oauth_access_token(client_id, client_secret, refresh_tok)

        direct_tok = self.vault.get_setting("GOOGLE_ADS_ACCESS_TOKEN")
        if direct_tok:
            return direct_tok
        raise ValueError("لا يوجد توكن Google Ads نشط؛ اضبط مفاتيح OAuth من شاشة النظام أو استخدم استيراد Editor CSV.")

    def _build_headers(self, access_token: str) -> dict[str, str]:
        dev_token = self.vault.get_setting("GOOGLE_ADS_DEVELOPER_TOKEN")
        if not dev_token:
            raise ValueError("GOOGLE_ADS_DEVELOPER_TOKEN غير مضبوط؛ أضفه من شاشة النظام أو استخدم استيراد Editor CSV مؤقتاً.")
        headers = {
            "Authorization": f"Bearer {access_token}",
            "developer-token": dev_token,
            "Content-Type": "application/json",
        }
        login_cid = normalize_customer_id(self.vault.get_setting("GOOGLE_ADS_LOGIN_CUSTOMER_ID"))
        if login_cid:
            headers["login-customer-id"] = login_cid
        return headers

    def search(self, customer_id: str, query: str, access_token: str | None = None) -> list[dict[str, Any]]:
        """Execute a read-only GAQL query via Google Ads REST API v18."""
        cid = normalize_customer_id(customer_id)
        tok = access_token or self._resolve_access_token(cid)
        headers = self._build_headers(tok)

        req = urllib.request.Request(
            f"{GOOGLE_ADS_API_BASE}/customers/{cid}/googleAds:search",
            data=json.dumps({"query": query}).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return list(data.get("results", []))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            raise GoogleAdsAPIError(body or f"HTTP {exc.code}") from exc

    def list_accessible_customer_ids(self, access_token: str | None = None) -> list[str]:
        """List accessible Google Ads customer IDs for the active OAuth token."""
        tok = access_token or self._resolve_access_token(None)
        headers = self._build_headers(tok)
        req = urllib.request.Request(
            f"{GOOGLE_ADS_API_BASE}/customers:listAccessibleCustomers",
            headers=headers,
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return [normalize_customer_id(r.split("/")[-1]) for r in data.get("resourceNames", []) if r]
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            raise GoogleAdsAPIError(body or f"HTTP {exc.code}") from exc

    def test_connection(self, customer_id: str | None = None) -> dict[str, Any]:
        """Verify Developer Token + OAuth configuration via accessible customers or account probe."""
        cid = normalize_customer_id(customer_id or "")
        tok = self._resolve_access_token(cid or None)
        if cid:
            info = self.probe_account(cid, access_token=tok)
            return {"ok": True, "mode": "customer_probe", **info}
        ids = self.list_accessible_customer_ids(access_token=tok)
        return {"ok": True, "mode": "accessible_customers", "customers": ids, "count": len(ids)}

    def sync_accessible_accounts(self, access_token: str | None = None) -> list[dict[str, Any]]:
        """Discover accessible Google Ads accounts and register them in TokenVault."""
        tok = access_token or self._resolve_access_token(None)
        ids = self.list_accessible_customer_ids(access_token=tok)
        synced: list[dict[str, Any]] = []
        for cid in ids:
            try:
                info = self.probe_account(cid, access_token=tok)
            except Exception:
                info = {"account_id": cid, "name": f"GAds {cid}", "currency": "—", "time_zone": "—"}
            self.vault.store_token(
                cid,
                "oauth-vault",
                provider_type="oauth_refresh",
                scopes="adwords",
                client_slug=str(info.get("name") or f"GAds {cid}"),
                platform="google_ads",
            )
            synced.append(info)
        return synced

    @staticmethod
    def friendly_error_message(exc: Exception) -> str:
        """Convert common Google Ads API errors into actionable Arabic diagnostics."""
        raw = str(exc)
        if "CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION" in raw:
            return "مشروع Google Cloud ما زال في وضع الاختبار (Test). انتظر اعتماد مستوى Explorer في Cloud Console أو استخدم أدوات Editor CSV مؤقتاً."
        if "invalid_grant" in raw or "UNAUTHENTICATED" in raw:
            return "انتهت صلاحية جلسة Google OAuth. اضغط «ربط عبر OAuth» لإعادة التفويض."
        return raw

    def probe_account(self, customer_id: str, access_token: str | None = None) -> dict[str, Any]:
        """Inspect customer descriptive_name, currency_code, and time_zone."""
        cid = normalize_customer_id(customer_id)
        q = build_gaql_from_preset("account_info")
        rows = self.search(cid, q, access_token=access_token)
        cust = (rows[0].get("customer", {}) if rows else {})
        info = {
            "account_id": cid,
            "name": cust.get("descriptiveName") or cust.get("descriptive_name") or cid,
            "currency": cust.get("currencyCode") or cust.get("currency_code") or "—",
            "time_zone": cust.get("timeZone") or cust.get("time_zone") or "—",
        }
        self.vault.record_probe(cid, "google_ads", f"currency={info['currency']}", platform="google_ads")
        return info

    def get_campaigns(self, customer_id: str, date_preset: str = "last_7d") -> list[dict[str, Any]]:
        """Fetch campaign metrics normalized from cost_micros, falling back to cached CSV imports."""
        cid = normalize_customer_id(customer_id)
        try:
            q = build_gaql_from_preset("campaign_performance", date_preset=date_preset)
            rows = self.search(cid, q)
            out: list[dict[str, Any]] = []
            for row in rows:
                c = row.get("campaign", {})
                m = row.get("metrics", {})
                cost_micros = int(m.get("costMicros") or m.get("cost_micros") or 0)
                cpc_micros = int(m.get("averageCpc") or m.get("average_cpc") or 0)
                spend = round(cost_micros / 1_000_000, 2)
                impr = int(m.get("impressions", 0) or 0)
                clicks = int(m.get("clicks", 0) or 0)
                conv = round(float(m.get("conversions", 0) or 0), 2)
                cpc = round(cpc_micros / 1_000_000, 2) if cpc_micros else (round(spend / clicks, 2) if clicks > 0 else 0.0)
                cpm = round((spend / impr) * 1000, 2) if impr > 0 else 0.0
                cpr = round(spend / conv, 2) if conv > 0 else 0.0
                out.append(
                    {
                        "id": str(c.get("id", "")),
                        "name": c.get("name", ""),
                        "status": c.get("status", "UNKNOWN"),
                        "channel": c.get("advertisingChannelType") or c.get("advertising_channel_type") or "",
                        "spend": spend,
                        "impressions": impr,
                        "clicks": clicks,
                        "ctr": round(float(m.get("ctr", 0) or 0) * 100, 2),
                        "cpc": cpc,
                        "cpm": cpm,
                        "conversions": conv,
                        "results": conv,
                        "cost_per_result": cpr,
                        "impression_share": m.get("searchImpressionShare") or m.get("search_impression_share") or "—",
                    }
                )
            self.vault.save_sweep_cache(date_preset, [{"account_id": cid, "campaigns": out}], platform="google_ads")
            return out
        except Exception:
            cache = self.vault.get_sweep_cache("csv_import", platform="google_ads").get(cid, {})
            if isinstance(cache.get("campaigns"), list):
                return list(cache["campaigns"])
            raise

    def get_ad_groups(self, customer_id: str, campaign_id: str, date_preset: str = "last_7d") -> list[dict[str, Any]]:
        """Fetch ad group performance under a campaign."""
        cid = normalize_customer_id(customer_id)
        q = build_gaql_from_preset("ad_group_performance", date_preset=date_preset, extra_conditions=[f"campaign.id = {int(campaign_id)}"])
        rows = self.search(cid, q)
        out: list[dict[str, Any]] = []
        for row in rows:
            ag = row.get("adGroup") or row.get("ad_group") or {}
            m = row.get("metrics", {})
            cost_micros = int(m.get("costMicros") or m.get("cost_micros") or 0)
            spend = round(cost_micros / 1_000_000, 2)
            clicks = int(m.get("clicks", 0) or 0)
            conv = round(float(m.get("conversions", 0) or 0), 2)
            out.append(
                {
                    "id": str(ag.get("id", "")),
                    "name": ag.get("name", ""),
                    "status": ag.get("status", ""),
                    "spend": spend,
                    "clicks": clicks,
                    "ctr": round(float(m.get("ctr", 0) or 0) * 100, 2),
                    "cpc": round(spend / clicks, 2) if clicks > 0 else 0.0,
                    "conversions": conv,
                    "results": conv,
                    "cost_per_result": round(spend / conv, 2) if conv > 0 else 0.0,
                }
            )
        return out

    def get_search_term_waste(self, customer_id: str, date_preset: str = "last_30d") -> list[dict[str, Any]]:
        """Identify zero-conversion high-spend search terms for negative keyword additions."""
        cid = normalize_customer_id(customer_id)
        q = build_gaql_from_preset("search_term_waste", date_preset=date_preset)
        rows = self.search(cid, q)
        out: list[dict[str, Any]] = []
        for row in rows:
            st = row.get("searchTermView") or row.get("search_term_view") or {}
            c = row.get("campaign", {})
            ag = row.get("adGroup") or row.get("ad_group") or {}
            m = row.get("metrics", {})
            cost_micros = int(m.get("costMicros") or m.get("cost_micros") or 0)
            out.append(
                {
                    "search_term": st.get("searchTerm") or st.get("search_term") or "",
                    "campaign": c.get("name", ""),
                    "ad_group": ag.get("name", ""),
                    "clicks": int(m.get("clicks", 0) or 0),
                    "spend": round(cost_micros / 1_000_000, 2),
                    "conversions": round(float(m.get("conversions", 0) or 0), 2),
                }
            )
        return out

    def import_editor_csv(self, csv_text: str, customer_id: str, client_slug: str = "") -> list[dict[str, Any]]:
        """Parse a Google Ads Editor / Report CSV and store normalized campaign rows in TokenVault cache."""
        cid = normalize_customer_id(customer_id)
        if not cid:
            raise ValueError("Customer ID is required")
        reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff")))
        campaigns: list[dict[str, Any]] = []
        for idx, raw in enumerate(reader, start=1):
            name = raw.get("Campaign") or raw.get("Campaign Name") or raw.get("campaign") or ""
            if not name or name.startswith("Total"):
                continue
            cost_raw = str(raw.get("Cost") or raw.get("Spend") or "0").replace(",", "").strip()
            clicks_raw = str(raw.get("Clicks") or "0").replace(",", "").strip()
            conv_raw = str(raw.get("Conversions") or "0").replace(",", "").strip()
            ctr_raw = str(raw.get("CTR") or "0").replace("%", "").strip()
            campaigns.append(
                {
                    "id": str(raw.get("Campaign ID") or f"csv-{idx}"),
                    "name": name,
                    "status": raw.get("Campaign Status") or raw.get("Status") or "Paused",
                    "channel": raw.get("Campaign Type") or raw.get("Type") or "Search",
                    "spend": round(float(cost_raw or 0), 2),
                    "clicks": int(float(clicks_raw or 0)),
                    "ctr": round(float(ctr_raw or 0), 2),
                    "conversions": round(float(conv_raw or 0), 2),
                    "impression_share": raw.get("Search Impr. share") or "—",
                }
            )
        self.vault.store_token(cid, "csv-import", provider_type="editor_csv", scopes="csv_offline", client_slug=client_slug or f"GAds {cid}", platform="google_ads")
        self.vault.save_sweep_cache("csv_import", [{"account_id": cid, "campaigns": campaigns}], platform="google_ads")
        return campaigns

    @staticmethod
    def export_editor_csv(rows: list[dict[str, Any]]) -> str:
        """Export campaigns in Google Ads Editor CSV format enforcing Paused default status."""
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=["Campaign", "Campaign Status", "Campaign Type", "Spend", "Clicks", "CTR", "Conversions"])
        writer.writeheader()
        for r in rows:
            writer.writerow(
                {
                    "Campaign": r.get("name", ""),
                    "Campaign Status": "Paused",
                    "Campaign Type": r.get("channel", "Search"),
                    "Spend": r.get("spend", 0),
                    "Clicks": r.get("clicks", 0),
                    "CTR": r.get("ctr", 0),
                    "Conversions": r.get("conversions", 0),
                }
            )
        return stream.getvalue()

    @staticmethod
    def export_negative_keywords_csv(waste_rows: list[dict[str, Any]]) -> str:
        """Export wasted search terms as Google Ads Editor Negative Keywords CSV."""
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=["Campaign", "Ad Group", "Keyword", "Criterion Type"])
        writer.writeheader()
        for r in waste_rows:
            term = str(r.get("search_term") or "").strip()
            if term:
                writer.writerow(
                    {
                        "Campaign": r.get("campaign", ""),
                        "Ad Group": r.get("ad_group", ""),
                        "Keyword": term,
                        "Criterion Type": "Negative Exact",
                    }
                )
        return stream.getvalue()
