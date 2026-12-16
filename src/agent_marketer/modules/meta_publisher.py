"""Safety-gated Meta Ads campaign builder and organic publishing orchestrator."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_marketer.core.safety import SafetyManager
from agent_marketer.integrations.meta_client import MetaGraphClient


class MetaPublisherService:
    """Orchestrates dry-run validation, approval gates, and Graph API v21.0 publishing."""

    def __init__(self, client: MetaGraphClient, safety: SafetyManager) -> None:
        self.client = client
        self.safety = safety

    def _resolve_media_path(self, raw_path: str | Path) -> Path:
        candidate = Path(raw_path)
        if not candidate.is_absolute():
            return self.safety.validate_workspace_path(candidate)
        if not candidate.is_file():
            raise FileNotFoundError(f"Media file not found: {candidate}")
        return candidate

    @staticmethod
    def _parse_schedule_iso(schedule_iso: str | None) -> int | None:
        if not schedule_iso:
            return None
        dt = datetime.fromisoformat(schedule_iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())

    def publish_campaign_plan(self, plan: dict[str, Any], *, dry_run: bool = False) -> dict[str, Any]:
        """Validate and optionally create a PAUSED Meta Ads campaign hierarchy from a plan dict."""
        account_id = self.client.normalize_account_id(str(plan["account_id"]))
        camp_spec = dict(plan["campaign"])
        adsets_spec = list(plan.get("adsets", []))
        if not adsets_spec:
            raise ValueError("Campaign plan must include at least one adset.")

        status = str(camp_spec.get("status", "PAUSED")).upper()
        allow_active = bool(plan.get("allow_active", False))
        if status == "ACTIVE" and not allow_active:
            raise ValueError("Campaign status must be PAUSED unless allow_active=True is explicitly set.")

        preview = {
            "mode": "dry_run" if dry_run else "execute",
            "account_id": account_id,
            "campaign": {
                "name": camp_spec["name"],
                "objective": camp_spec["objective"],
                "daily_budget_major": camp_spec.get("daily_budget_major"),
                "status": status,
            },
            "adsets": [
                {
                    "name": aset["name"],
                    "optimization_goal": aset["optimization_goal"],
                    "ads_count": len(aset.get("ads", [])),
                    "status": str(aset.get("status", "PAUSED")).upper(),
                }
                for aset in adsets_spec
            ],
        }

        if dry_run:
            return preview

        self.safety.require_approval({"action": "meta_publish_campaign", "account_id": account_id, "campaign": camp_spec["name"]})

        probe = self.client.probe(account_id)
        currency = str(plan.get("currency") or probe.get("currency") or "USD")

        camp_res = self.client.create_campaign(
            account_id,
            name=str(camp_spec["name"]),
            objective=str(camp_spec["objective"]),
            daily_budget_major=camp_spec.get("daily_budget_major"),
            currency=currency,
            status=status,
            special_ad_categories=camp_spec.get("special_ad_categories"),
            bid_strategy=camp_spec.get("bid_strategy"),
            allow_active=allow_active,
        )
        campaign_id = str(camp_res["id"])
        created_adsets: list[dict[str, Any]] = []

        for aset in adsets_spec:
            adset_res = self.client.create_adset(
                account_id,
                campaign_id=campaign_id,
                name=str(aset["name"]),
                optimization_goal=str(aset["optimization_goal"]),
                targeting=dict(aset["targeting"]),
                billing_event=str(aset.get("billing_event", "IMPRESSIONS")),
                promoted_object=aset.get("promoted_object"),
                destination_type=aset.get("destination_type"),
                daily_budget_major=aset.get("daily_budget_major"),
                currency=currency,
                start_time=aset.get("start_time"),
                end_time=aset.get("end_time"),
                status=str(aset.get("status", "PAUSED")).upper(),
                allow_active=allow_active,
            )
            adset_id = str(adset_res["id"])
            created_ads: list[dict[str, Any]] = []

            for ad in aset.get("ads", []):
                story_spec = dict(ad["object_story_spec"])
                if ad.get("image_path"):
                    img = self.client.upload_ad_image(account_id, self._resolve_media_path(ad["image_path"]))
                    if "link_data" in story_spec and isinstance(story_spec["link_data"], dict):
                        story_spec["link_data"]["image_hash"] = img["hash"]
                    elif "photo_data" in story_spec and isinstance(story_spec["photo_data"], dict):
                        story_spec["photo_data"]["image_hash"] = img["hash"]
                    elif "video_data" in story_spec and isinstance(story_spec["video_data"], dict):
                        story_spec["video_data"]["image_hash"] = img["hash"]
                if ad.get("video_path"):
                    vid = self.client.upload_ad_video(account_id, self._resolve_media_path(ad["video_path"]), title=ad.get("name"))
                    if "video_data" in story_spec and isinstance(story_spec["video_data"], dict):
                        story_spec["video_data"]["video_id"] = vid["id"]

                creative = self.client.create_ad_creative(
                    account_id,
                    name=str(ad.get("creative_name") or f"{ad['name']}_Creative"),
                    object_story_spec=story_spec,
                    degrees_of_freedom_spec=ad.get("degrees_of_freedom_spec"),
                )
                creative_id = str(creative["id"])
                ad_res = self.client.create_ad(
                    account_id,
                    adset_id=adset_id,
                    name=str(ad["name"]),
                    creative_id=creative_id,
                    status=str(ad.get("status", "PAUSED")).upper(),
                    allow_active=allow_active,
                )
                created_ads.append({"ad_id": str(ad_res["id"]), "creative_id": creative_id, "name": ad["name"]})

            created_adsets.append({"adset_id": adset_id, "name": aset["name"], "ads": created_ads})

        return {
            "mode": "execute",
            "account_id": account_id,
            "currency": currency,
            "campaign_id": campaign_id,
            "status": status,
            "adsets": created_adsets,
        }

    def publish_organic_post(self, spec: dict[str, Any], *, dry_run: bool = False) -> dict[str, Any]:
        """Validate and optionally publish/schedule an organic Facebook or Instagram post."""
        account_id = self.client.normalize_account_id(str(spec["account_id"]))
        kind = str(spec["kind"]).lower().strip()
        caption = str(spec.get("caption", ""))
        sched_unix = self._parse_schedule_iso(spec.get("scheduled_at"))

        if kind in ("ig_image", "ig_reel", "ig_story"):
            media_url = self.safety.validate_url(str(spec["media"]))
            ig_user_id = str(spec["ig_user_id"])
            if dry_run:
                return {"mode": "dry_run", "kind": kind, "ig_user_id": ig_user_id, "media_url": media_url}
            self.safety.require_approval({"action": "meta_publish_ig", "kind": kind, "ig_user_id": ig_user_id})
            mtype = {"ig_image": "IMAGE", "ig_reel": "REELS", "ig_story": "STORIES"}[kind]
            return self.client.publish_ig_media(account_id, ig_user_id, media_url=media_url, caption=caption, media_type=mtype)

        if kind in ("fb_photo", "fb_video", "fb_story"):
            page_id = str(spec["page_id"])
            media_path = self._resolve_media_path(spec["media"])
            if dry_run:
                return {
                    "mode": "dry_run",
                    "kind": kind,
                    "page_id": page_id,
                    "media_path": str(media_path),
                    "scheduled_publish_time": sched_unix,
                }
            self.safety.require_approval({"action": "meta_publish_fb", "kind": kind, "page_id": page_id})
            if kind == "fb_photo":
                return self.client.publish_fb_photo(account_id, page_id, media_path, caption=caption, scheduled_publish_time=sched_unix)
            if kind == "fb_video":
                return self.client.publish_fb_video(
                    account_id,
                    page_id,
                    media_path,
                    description=caption,
                    title=spec.get("title"),
                    scheduled_publish_time=sched_unix,
                )
            return self.client.publish_fb_photo_story(account_id, page_id, media_path)

        raise ValueError(f"Unsupported organic post kind: {kind!r}")

    @staticmethod
    def _parse_hhmm(hhmm: str) -> int:
        parts = hhmm.strip().split(":")
        if len(parts) != 2:
            raise ValueError(f"Invalid HH:MM time format: {hhmm!r}")
        hour, minute = int(parts[0]), int(parts[1])
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError(f"Time out of range: {hhmm!r}")
        return (hour * 60) + minute

    def apply_schedule_rules(
        self,
        account_id: str,
        *,
        entity_ids: list[str],
        start_time: str,
        pause_time: str,
        entity_type: str = "CAMPAIGN",
        days: list[int] | None = None,
        rule_prefix: str = "AutoSchedule",
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Create paired UNPAUSE/PAUSE Meta Automated Rules for any entity list and schedule."""
        norm_id = self.client.normalize_account_id(account_id)
        etype = entity_type.upper().strip()
        if etype not in ("CAMPAIGN", "ADSET", "AD"):
            raise ValueError("entity_type must be CAMPAIGN, ADSET, or AD")
        clean_ids = [str(eid).strip() for eid in entity_ids if str(eid).strip()]
        if not clean_ids:
            raise ValueError("At least one entity_id is required.")

        active_days = sorted({int(d) for d in (days if days is not None else [0, 1, 2, 3, 4, 5, 6])})
        if any(d < 0 or d > 6 for d in active_days):
            raise ValueError("days must contain integers between 0 (Sun) and 6 (Sat).")

        start_min = self._parse_hhmm(start_time)
        pause_min = self._parse_hhmm(pause_time)

        filters = [
            {"field": "entity_type", "value": etype, "operator": "EQUAL"},
            {"field": "id", "value": clean_ids, "operator": "IN"},
        ]
        specs = [
            {
                "name": f"{rule_prefix}_Resume_{start_time.replace(':', '')}",
                "execution_spec": {"execution_type": "UNPAUSE"},
                "schedule_spec": {
                    "schedule_type": "CUSTOM",
                    "schedule": [{"days": active_days, "start_minute": start_min, "end_minute": min(start_min + 30, 1439)}],
                },
            },
            {
                "name": f"{rule_prefix}_Pause_{pause_time.replace(':', '')}",
                "execution_spec": {"execution_type": "PAUSE"},
                "schedule_spec": {
                    "schedule_type": "CUSTOM",
                    "schedule": [{"days": active_days, "start_minute": pause_min, "end_minute": min(pause_min + 30, 1439)}],
                },
            },
        ]

        if dry_run:
            return {
                "mode": "dry_run",
                "account_id": norm_id,
                "entity_type": etype,
                "entity_ids": clean_ids,
                "days": active_days,
                "rules": specs,
            }

        self.safety.require_approval({"action": "meta_create_schedule_rules", "account_id": norm_id, "entity_ids": clean_ids})
        created = [
            {
                "name": spec["name"],
                **self.client.create_ad_rule(
                    norm_id,
                    spec["name"],
                    evaluation_spec={"evaluation_type": "SCHEDULE", "filters": filters},
                    execution_spec=spec["execution_spec"],
                    schedule_spec=spec["schedule_spec"],
                ),
            }
            for spec in specs
        ]
        return {"mode": "execute", "account_id": norm_id, "rules": created}

    def publish_content_batch(
        self,
        batch: dict[str, Any],
        *,
        public_media_base_url: str | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Validate and publish/schedule a batch of mixed FB/IG organic items."""
        default_account = str(batch.get("account_id") or "")
        default_page = batch.get("page_id")
        default_ig = batch.get("ig_user_id")
        base_url = (public_media_base_url or batch.get("public_media_base_url") or "").strip().rstrip("/")
        items = list(batch.get("items", []))
        if not items:
            raise ValueError("Batch must contain at least one item.")

        resolved_specs: list[dict[str, Any]] = []
        for idx, raw in enumerate(items, start=1):
            item = dict(raw)
            item.setdefault("account_id", default_account)
            if default_page and not item.get("page_id"):
                item["page_id"] = default_page
            if default_ig and not item.get("ig_user_id"):
                item["ig_user_id"] = default_ig

            kind = str(item.get("kind", "")).lower().strip()
            media = str(item.get("media", "")).strip()
            if kind.startswith("ig_") and not media.startswith("https://"):
                if not base_url:
                    raise ValueError(
                        f"Item #{idx} ({kind}) requires an HTTPS URL or configured public_media_base_url."
                    )
                item["media"] = f"{base_url}/{media.lstrip('/')}"
            resolved_specs.append(item)

        if dry_run:
            results = [self.publish_organic_post(spec, dry_run=True) for spec in resolved_specs]
            return {"mode": "dry_run", "count": len(results), "items": results}

        self.safety.require_approval({"action": "meta_batch_publish", "account_id": default_account, "count": len(resolved_specs)})
        results = [self.publish_organic_post(spec, dry_run=False) for spec in resolved_specs]
        return {"mode": "execute", "count": len(results), "items": results}
