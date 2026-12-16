"""Google Ads Editor CSV Domain Models, Deterministic Policy Validator, CSV Compiler, and AI Generator."""

from __future__ import annotations

import csv
import io
from typing import Any, Literal

from pydantic import BaseModel, Field

from agent_marketer.ai import AIEngine, AIResponse, ToolSpec

CampaignType = Literal["Search", "Performance Max", "Display", "Demand Gen", "Video", "Shopping"]
BidStrategy = Literal["Maximize Conversions", "Maximize Clicks", "Manual CPC", "Target CPA", "Target ROAS"]
MatchType = Literal["Exact", "Phrase", "Broad", "Negative Exact", "Negative Phrase", "Negative Broad"]


class KeywordSpec(BaseModel):
    text: str
    match_type: MatchType = "Phrase"
    max_cpc: float | None = None


class ResponsiveSearchAdSpec(BaseModel):
    headlines: list[str] = Field(default_factory=list)
    descriptions: list[str] = Field(default_factory=list)
    final_url: str = "https://example.com"
    path1: str = ""
    path2: str = ""
    status: str = "Paused"


class AdGroupSpec(BaseModel):
    name: str
    max_cpc: float | None = 1.0
    keywords: list[KeywordSpec] = Field(default_factory=list)
    ads: list[ResponsiveSearchAdSpec] = Field(default_factory=list)


class SitelinkSpec(BaseModel):
    link_text: str
    desc1: str = ""
    desc2: str = ""
    final_url: str = "https://example.com"


class CalloutSpec(BaseModel):
    text: str


class SnippetSpec(BaseModel):
    header: str = "Services"
    values: list[str] = Field(default_factory=list)


class CampaignSpec(BaseModel):
    name: str
    campaign_type: CampaignType = "Search"
    status: str = "Paused"
    daily_budget: float = 50.0
    bid_strategy: BidStrategy = "Maximize Conversions"
    networks: str = "Google search"
    locations: str = "Egypt"
    languages: str = "ar;en"
    ad_groups: list[AdGroupSpec] = Field(default_factory=list)
    negative_keywords: list[KeywordSpec] = Field(default_factory=list)
    sitelinks: list[SitelinkSpec] = Field(default_factory=list)
    callouts: list[CalloutSpec] = Field(default_factory=list)
    snippets: list[SnippetSpec] = Field(default_factory=list)


class CampaignPlan(BaseModel):
    title: str = "Google Ads Campaign Plan"
    campaigns: list[CampaignSpec] = Field(default_factory=list)


class ValidationIssue(BaseModel):
    severity: Literal["error", "warning"]
    path: str
    message: str
    limit: int | None = None
    actual: int | None = None


def validate_campaign_plan(plan: CampaignPlan) -> list[ValidationIssue]:
    """Deterministically validate a CampaignPlan against Google Ads Editor rules."""
    issues: list[ValidationIssue] = []
    if not plan.campaigns:
        issues.append(ValidationIssue(severity="error", path="campaigns", message="يجب أن تحتوي الخطة على حملة واحدة على الأقل."))
        return issues

    for ci, camp in enumerate(plan.campaigns):
        c_path = f"campaigns[{ci}] ({camp.name})"
        if not camp.name.strip():
            issues.append(ValidationIssue(severity="error", path=c_path, message="اسم الحملة مطلوب."))
        if camp.daily_budget <= 0:
            issues.append(ValidationIssue(severity="error", path=f"{c_path}.daily_budget", message="الميزانية اليومية يجب أن تكون أكبر من 0."))
        if camp.status != "Paused":
            issues.append(ValidationIssue(severity="warning", path=f"{c_path}.status", message="يُفضّل إبقاء الحالة Paused عند التصدير الأولي."))

        for si, sl in enumerate(camp.sitelinks):
            if len(sl.link_text.strip()) > 25:
                issues.append(ValidationIssue(severity="error", path=f"{c_path}.sitelinks[{si}].link_text", message="نص Sitelink يتجاوز 25 حرفاً.", limit=25, actual=len(sl.link_text.strip())))
            if len(sl.desc1.strip()) > 35:
                issues.append(ValidationIssue(severity="error", path=f"{c_path}.sitelinks[{si}].desc1", message="وصف Sitelink 1 يتجاوز 35 حرفاً.", limit=35, actual=len(sl.desc1.strip())))
            if len(sl.desc2.strip()) > 35:
                issues.append(ValidationIssue(severity="error", path=f"{c_path}.sitelinks[{si}].desc2", message="وصف Sitelink 2 يتجاوز 35 حرفاً.", limit=35, actual=len(sl.desc2.strip())))

        for coi, co in enumerate(camp.callouts):
            if len(co.text.strip()) > 25:
                issues.append(ValidationIssue(severity="error", path=f"{c_path}.callouts[{coi}]", message="نص Callout يتجاوز 25 حرفاً.", limit=25, actual=len(co.text.strip())))

        for sni, sn in enumerate(camp.snippets):
            if len(sn.values) < 3:
                issues.append(ValidationIssue(severity="warning", path=f"{c_path}.snippets[{sni}]", message="يُفضّل وجود 3 قيم على الأقل في Structured Snippet."))
            for vi, val in enumerate(sn.values):
                if len(val.strip()) > 25:
                    issues.append(ValidationIssue(severity="error", path=f"{c_path}.snippets[{sni}].values[{vi}]", message="قيمة Snippet تتجاوز 25 حرفاً.", limit=25, actual=len(val.strip())))

        for gi, ag in enumerate(camp.ad_groups):
            ag_path = f"{c_path}.ad_groups[{gi}] ({ag.name})"
            for ai, ad in enumerate(ag.ads):
                ad_path = f"{ag_path}.ads[{ai}]"
                if len(ad.headlines) < 3:
                    issues.append(ValidationIssue(severity="error", path=f"{ad_path}.headlines", message="إعلان RSA يتطلب 3 عناوين على الأقل.", limit=3, actual=len(ad.headlines)))
                if len(ad.headlines) > 15:
                    issues.append(ValidationIssue(severity="error", path=f"{ad_path}.headlines", message="إعلان RSA يسمح بحد أقصى 15 عنواناً.", limit=15, actual=len(ad.headlines)))
                for hi, h in enumerate(ad.headlines):
                    if len(h.strip()) > 30:
                        issues.append(ValidationIssue(severity="error", path=f"{ad_path}.headlines[{hi}]", message=f"العنوان '{h[:18]}...' يتجاوز 30 حرفاً.", limit=30, actual=len(h.strip())))
                if len(ad.descriptions) < 2:
                    issues.append(ValidationIssue(severity="error", path=f"{ad_path}.descriptions", message="إعلان RSA يتطلب وصفين على الأقل.", limit=2, actual=len(ad.descriptions)))
                if len(ad.descriptions) > 4:
                    issues.append(ValidationIssue(severity="error", path=f"{ad_path}.descriptions", message="إعلان RSA يسمح بحد أقصى 4 أوصاف.", limit=4, actual=len(ad.descriptions)))
                for di, d in enumerate(ad.descriptions):
                    if len(d.strip()) > 90:
                        issues.append(ValidationIssue(severity="error", path=f"{ad_path}.descriptions[{di}]", message=f"الوصف '{d[:18]}...' يتجاوز 90 حرفاً.", limit=90, actual=len(d.strip())))
                if len(ad.path1.strip()) > 15 or len(ad.path2.strip()) > 15:
                    issues.append(ValidationIssue(severity="error", path=f"{ad_path}.paths", message="Path 1/2 يجب ألا يتجاوز 15 حرفاً.", limit=15))
                if not ad.final_url.strip().startswith(("http://", "https://")):
                    issues.append(ValidationIssue(severity="error", path=f"{ad_path}.final_url", message="Final URL يجب أن يبدأ بـ http:// أو https://."))

    return issues


EDITOR_CSV_HEADERS: list[str] = (
    [
        "Campaign",
        "Campaign Status",
        "Campaign Type",
        "Budget",
        "Bid Strategy Type",
        "Networks",
        "Languages",
        "Location",
        "Ad Group",
        "Asset Group",
        "Business Name",
        "Max CPC",
        "Keyword",
        "Criterion Type",
        "Ad Type",
        "Long Headline",
    ]
    + [f"Headline {i}" for i in range(1, 16)]
    + [f"Description {i}" for i in range(1, 5)]
    + [
        "Path 1",
        "Path 2",
        "Final URL",
        "Sitelink Text",
        "Description Line 1",
        "Description Line 2",
        "Callout Text",
        "Structured Snippet Header",
        "Structured Snippet Values",
        "Status",
    ]
)


def compile_editor_csv(plan: CampaignPlan) -> str:
    """Compile a CampaignPlan into a multi-entity Google Ads Editor CSV (UTF-8 BOM)."""
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=EDITOR_CSV_HEADERS, extrasaction="ignore")
    writer.writeheader()

    for camp in plan.campaigns:
        status = camp.status or "Paused"
        writer.writerow(
            {
                "Campaign": camp.name,
                "Campaign Status": status,
                "Campaign Type": camp.campaign_type,
                "Budget": camp.daily_budget,
                "Bid Strategy Type": camp.bid_strategy,
                "Networks": camp.networks,
                "Languages": camp.languages,
                "Location": camp.locations,
            }
        )

        for nkw in camp.negative_keywords:
            crit = nkw.match_type if nkw.match_type.startswith("Negative") else f"Negative {nkw.match_type}"
            writer.writerow({"Campaign": camp.name, "Keyword": nkw.text, "Criterion Type": crit})

        for sl in camp.sitelinks:
            writer.writerow(
                {
                    "Campaign": camp.name,
                    "Sitelink Text": sl.link_text[:25],
                    "Description Line 1": sl.desc1[:35],
                    "Description Line 2": sl.desc2[:35],
                    "Final URL": sl.final_url,
                    "Status": "Enabled",
                }
            )

        for co in camp.callouts:
            writer.writerow({"Campaign": camp.name, "Callout Text": co.text[:25], "Status": "Enabled"})

        for sn in camp.snippets:
            writer.writerow(
                {
                    "Campaign": camp.name,
                    "Structured Snippet Header": sn.header,
                    "Structured Snippet Values": ";".join(v[:25] for v in sn.values if v.strip()),
                    "Status": "Enabled",
                }
            )

        for ag in camp.ad_groups:
            if camp.campaign_type == "Performance Max":
                ad0 = ag.ads[0] if ag.ads else ResponsiveSearchAdSpec()
                pmax_row: dict[str, Any] = {
                    "Campaign": camp.name,
                    "Asset Group": ag.name,
                    "Business Name": camp.name[:25],
                    "Final URL": ad0.final_url,
                    "Long Headline": (ad0.descriptions[0][:90] if ad0.descriptions else camp.name[:90]),
                    "Status": ag.ads[0].status if ag.ads else "Paused",
                }
                for idx, h in enumerate(ad0.headlines[:5], start=1):
                    pmax_row[f"Headline {idx}"] = h[:30]
                for idx, d in enumerate(ad0.descriptions[:4], start=1):
                    pmax_row[f"Description {idx}"] = d[:90]
                writer.writerow(pmax_row)
                continue

            writer.writerow({"Campaign": camp.name, "Ad Group": ag.name, "Max CPC": ag.max_cpc or "", "Status": "Enabled"})
            for kw in ag.keywords:
                writer.writerow(
                    {
                        "Campaign": camp.name,
                        "Ad Group": ag.name,
                        "Keyword": kw.text,
                        "Criterion Type": kw.match_type,
                        "Max CPC": kw.max_cpc if kw.max_cpc is not None else "",
                        "Status": "Enabled",
                    }
                )
            ad_type_label = "Responsive display ad" if camp.campaign_type in ("Display", "Demand Gen") else "Responsive search ad"
            for ad in ag.ads:
                row: dict[str, Any] = {
                    "Campaign": camp.name,
                    "Ad Group": ag.name,
                    "Ad Type": ad_type_label,
                    "Path 1": ad.path1[:15],
                    "Path 2": ad.path2[:15],
                    "Final URL": ad.final_url,
                    "Status": ad.status or "Paused",
                }
                for idx, h in enumerate(ad.headlines[:15], start=1):
                    row[f"Headline {idx}"] = h[:30]
                for idx, d in enumerate(ad.descriptions[:4], start=1):
                    row[f"Description {idx}"] = d[:90]
                writer.writerow(row)

    return stream.getvalue()


def register_builder_tools(ai: AIEngine) -> None:
    """Register Google Ads validation tool into the system-wide ToolRegistry."""
    if ai.tools.get("validate_google_ads_plan") is not None:
        return

    def _validate_tool(args: dict[str, Any]) -> dict[str, Any]:
        plan = CampaignPlan.model_validate(args)
        issues = [i.model_dump() for i in validate_campaign_plan(plan)]
        return {"valid": not any(i["severity"] == "error" for i in issues), "issues": issues}

    ai.tools.register(
        ToolSpec(
            name="validate_google_ads_plan",
            description="Validate a Google Ads CampaignPlan JSON against character limits (30/90/25/15) and RSA minimums.",
            parameters_schema={"type": "object", "properties": {"title": {"type": "string"}, "campaigns": {"type": "array"}}},
            handler=_validate_tool,
        )
    )


BUILDER_SYSTEM_PROMPT = """You are a senior Google Ads Architect.
Convert the user's free-form brief into a strictly valid JSON object matching this schema:
{
  "title": "string",
  "campaigns": [
    {
      "name": "string",
      "campaign_type": "Search|Performance Max|Display|Demand Gen|Video|Shopping",
      "status": "Paused",
      "daily_budget": 50.0,
      "bid_strategy": "Maximize Conversions|Maximize Clicks|Manual CPC|Target CPA|Target ROAS",
      "networks": "Google search",
      "locations": "string",
      "languages": "ar;en",
      "negative_keywords": [{"text": "free", "match_type": "Negative Exact"}],
      "sitelinks": [{"link_text": "<=25 chars", "desc1": "<=35 chars", "desc2": "<=35 chars", "final_url": "https://..."}],
      "callouts": [{"text": "<=25 chars"}],
      "snippets": [{"header": "Services", "values": ["item1 <=25", "item2 <=25", "item3 <=25"]}],
      "ad_groups": [
        {
          "name": "string",
          "max_cpc": 1.5,
          "keywords": [{"text": "keyword", "match_type": "Exact|Phrase|Broad"}],
          "ads": [
            {
              "headlines": ["3 to 15 headlines, EACH STRICTLY <= 30 characters"],
              "descriptions": ["2 to 4 descriptions, EACH STRICTLY <= 90 characters"],
              "final_url": "https://...",
              "path1": "<=15 chars",
              "path2": "<=15 chars",
              "status": "Paused"
            }
          ]
        }
      ]
    }
  ]
}
CRITICAL RULES:
- Every RSA headline MUST be <= 30 characters.
- Every RSA description MUST be <= 90 characters.
- Every Sitelink link_text and Callout text MUST be <= 25 characters.
- Campaign status MUST be "Paused".
- Include at least 3-6 headlines, 2-3 descriptions, relevant keywords, negative_keywords, sitelinks, callouts, and snippets.
- Return ONLY valid JSON."""


def starter_plan() -> CampaignPlan:
    """Create a valid default CampaignPlan starter draft."""
    return CampaignPlan(
        title="مسودة حملة جديدة",
        campaigns=[
            CampaignSpec(
                name="Search Campaign 01",
                campaign_type="Search",
                status="Paused",
                daily_budget=100.0,
                bid_strategy="Maximize Conversions",
                locations="Egypt",
                languages="ar;en",
                negative_keywords=[KeywordSpec(text="مجانا", match_type="Negative Exact")],
                sitelinks=[SitelinkSpec(link_text="تواصل معنا", desc1="احصل على عرض سعر", desc2="رد فوري من الفريق", final_url="https://alwkala.com/contact")],
                callouts=[CalloutSpec(text="ضمان جودة"), CalloutSpec(text="تنفيذ سريع")],
                snippets=[SnippetSpec(header="Services", values=["استشارات", "تصميم", "تنفيذ"])],
                ad_groups=[
                    AdGroupSpec(
                        name="Core Services",
                        max_cpc=1.5,
                        keywords=[KeywordSpec(text="خدمات تسويق رقمي", match_type="Phrase")],
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["حلول تسويق احترافية", "نمو مضمون لعملك", "تواصل مع الوكالة"],
                                descriptions=["نساعدك في مضاعفة مبيعاتك عبر حملات إعلانية مدروسة.", "تواصل معنا اليوم للحصول على خطة مجانية."],
                                final_url="https://alwkala.com",
                                path1="services",
                                path2="ads",
                                status="Paused",
                            )
                        ],
                    )
                ],
            )
        ],
    )


def generate_campaign_plan_with_ai(
    ai: AIEngine,
    *,
    brief: str,
    final_url: str = "https://alwkala.com",
    language: str = "ar",
    campaign_type: str = "Search",
    location: str = "Egypt",
    provider: str = "auto",
    analyze_landing_page: bool = False,
) -> tuple[AIResponse, CampaignPlan, list[ValidationIssue]]:
    """Generate, policy-validate, and auto-repair a CampaignPlan from a free-form brief."""
    register_builder_tools(ai)
    seo_context = ""
    if analyze_landing_page and final_url.strip().startswith(("http://", "https://")):
        seo_tool = ai.tools.get("seo_audit_url")
        if seo_tool is not None:
            try:
                seo_data = seo_tool.handler({"url": final_url.strip()})
                if isinstance(seo_data, dict):
                    seo_context = (
                        f"\nLanding Page Context: title={seo_data.get('title', '')}, "
                        f"description={seo_data.get('description', '')}"
                    )
            except Exception:
                seo_context = ""

    user_prompt = (
        f"Brief: {brief.strip()}\n"
        f"Final URL: {final_url.strip() or 'https://example.com'}\n"
        f"Target Language: {language}\n"
        f"Campaign Type: {campaign_type}\n"
        f"Target Location: {location}"
        f"{seo_context}\n"
        "Generate a complete, ready-to-import Google Ads campaign structure in JSON."
    )
    resp, plan = ai.generate_structured(
        system_prompt=BUILDER_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_model=CampaignPlan,
        provider=provider,
        task="google_ads_csv_builder",
    )
    issues = validate_campaign_plan(plan)
    errors = [i for i in issues if i.severity == "error"]
    if errors:
        err_text = "\n".join(f"- {e.path}: {e.message} (actual={e.actual}, limit={e.limit})" for e in errors)
        repair_prompt = (
            f"Fix the following Google Ads policy violations in this CampaignPlan JSON and return ONLY valid JSON:\n"
            f"{err_text}\n\nCurrent JSON:\n{plan.model_dump_json()}"
        )
        try:
            resp, plan = ai.generate_structured(
                system_prompt=BUILDER_SYSTEM_PROMPT,
                user_prompt=repair_prompt,
                response_model=CampaignPlan,
                provider=provider,
                task="google_ads_policy_repair",
            )
            issues = validate_campaign_plan(plan)
        except Exception:
            pass
    return resp, plan, issues


class NegativeKeywordSuggestions(BaseModel):
    keywords: list[KeywordSpec] = Field(default_factory=list)
    summary: str = ""


def suggest_negative_keywords_with_ai(
    ai: AIEngine,
    waste_rows: list[dict[str, Any]],
    *,
    provider: str = "auto",
) -> tuple[AIResponse, NegativeKeywordSuggestions]:
    """Analyze wasted search terms and recommend grouped Negative Exact/Phrase keywords."""
    sample = "\n".join(
        f"- term='{r.get('search_term', '')}', clicks={r.get('clicks', 0)}, spend={r.get('spend', 0)}"
        for r in waste_rows[:40]
    )
    sys_prompt = (
        "You are a Google Ads waste-reduction expert. Given zero-conversion search terms, "
        "return ONLY JSON: {\"summary\": \"short Arabic summary\", \"keywords\": [{\"text\": \"...\", \"match_type\": \"Negative Exact|Negative Phrase\"}]}."
    )
    return ai.generate_structured(
        system_prompt=sys_prompt,
        user_prompt=f"Analyze these zero-conversion search terms:\n{sample}",
        response_model=NegativeKeywordSuggestions,
        provider=provider,
        task="google_ads_negative_advisor",
    )


def _repair_policy_if_needed(
    ai: AIEngine,
    resp: AIResponse,
    plan: CampaignPlan,
    *,
    provider: str = "auto",
) -> tuple[AIResponse, CampaignPlan, list[ValidationIssue]]:
    """Run one bounded AI self-repair turn when deterministic Google Ads policy errors exist."""
    issues = validate_campaign_plan(plan)
    errors = [i for i in issues if i.severity == "error"]
    if errors:
        err_text = "\n".join(f"- {e.path}: {e.message} (actual={e.actual}, limit={e.limit})" for e in errors)
        repair_prompt = (
            "Fix the following Google Ads policy violations in this CampaignPlan JSON and return ONLY valid JSON:\n"
            f"{err_text}\n\nCurrent JSON:\n{plan.model_dump_json()}"
        )
        try:
            resp, plan = ai.generate_structured(
                system_prompt=BUILDER_SYSTEM_PROMPT,
                user_prompt=repair_prompt,
                response_model=CampaignPlan,
                provider=provider,
                task="google_ads_policy_repair",
            )
            issues = validate_campaign_plan(plan)
        except Exception:
            pass
    return resp, plan, issues


def parse_editor_csv_to_plan(csv_text: str, *, title: str = "حملة مستوردة") -> CampaignPlan:
    """Parse an official multi-entity Google Ads Editor CSV into a structured CampaignPlan."""
    cleaned = csv_text.lstrip("\ufeff").strip()
    if not cleaned:
        raise ValueError("ملف CSV فارغ.")
    reader = csv.DictReader(io.StringIO(cleaned))
    if not reader.fieldnames or "Campaign" not in reader.fieldnames:
        raise ValueError("الأعمدة غير مطابقة لصيغة Google Ads Editor (عمود Campaign غير موجود).")

    camp_map: dict[str, CampaignSpec] = {}
    ag_map: dict[tuple[str, str], AdGroupSpec] = {}

    def _get_camp(name: str) -> CampaignSpec:
        if name not in camp_map:
            camp_map[name] = CampaignSpec(name=name)
        return camp_map[name]

    def _get_ag(c_name: str, ag_name: str) -> AdGroupSpec:
        key = (c_name, ag_name)
        if key not in ag_map:
            ag = AdGroupSpec(name=ag_name)
            ag_map[key] = ag
            _get_camp(c_name).ad_groups.append(ag)
        return ag_map[key]

    for row in reader:
        c_name = str(row.get("Campaign") or "").strip()
        if not c_name or c_name.startswith("Total"):
            continue
        camp = _get_camp(c_name)
        ag_name = str(row.get("Ad Group") or row.get("Asset Group") or "").strip()

        # Campaign-level row
        if row.get("Budget") or row.get("Campaign Type") or row.get("Bid Strategy Type"):
            if row.get("Campaign Status"):
                camp.status = str(row["Campaign Status"]).strip() or "Paused"
            if row.get("Campaign Type") in ("Search", "Performance Max", "Display", "Demand Gen", "Video", "Shopping"):
                camp.campaign_type = str(row["Campaign Type"])  # type: ignore[assignment]
            if row.get("Budget"):
                try:
                    camp.daily_budget = float(str(row["Budget"]).replace(",", "").strip())
                except ValueError:
                    pass
            if row.get("Bid Strategy Type") in ("Maximize Conversions", "Maximize Clicks", "Manual CPC", "Target CPA", "Target ROAS"):
                camp.bid_strategy = str(row["Bid Strategy Type"])  # type: ignore[assignment]
            if row.get("Networks"):
                camp.networks = str(row["Networks"]).strip()
            if row.get("Languages"):
                camp.languages = str(row["Languages"]).strip()
            if row.get("Location"):
                camp.locations = str(row["Location"]).strip()

        # Extensions (Campaign level)
        if row.get("Sitelink Text"):
            camp.sitelinks.append(
                SitelinkSpec(
                    link_text=str(row["Sitelink Text"]).strip(),
                    desc1=str(row.get("Description Line 1") or "").strip(),
                    desc2=str(row.get("Description Line 2") or "").strip(),
                    final_url=str(row.get("Final URL") or "https://example.com").strip(),
                )
            )
            continue
        if row.get("Callout Text"):
            camp.callouts.append(CalloutSpec(text=str(row["Callout Text"]).strip()))
            continue
        if row.get("Structured Snippet Header"):
            vals = [v.strip() for v in str(row.get("Structured Snippet Values") or "").split(";") if v.strip()]
            camp.snippets.append(SnippetSpec(header=str(row["Structured Snippet Header"]).strip(), values=vals))
            continue

        # Keywords & Negative Keywords
        kw_text = str(row.get("Keyword") or "").strip()
        crit = str(row.get("Criterion Type") or "Phrase").strip()
        if kw_text:
            if crit.startswith("Negative") or not ag_name:
                mt = crit if crit in ("Negative Exact", "Negative Phrase", "Negative Broad") else "Negative Exact"
                camp.negative_keywords.append(KeywordSpec(text=kw_text, match_type=mt))  # type: ignore[arg-type]
            else:
                mt = crit if crit in ("Exact", "Phrase", "Broad") else "Phrase"
                cpc = None
                if row.get("Max CPC"):
                    try:
                        cpc = float(str(row["Max CPC"]).strip())
                    except ValueError:
                        cpc = None
                _get_ag(c_name, ag_name).keywords.append(KeywordSpec(text=kw_text, match_type=mt, max_cpc=cpc))  # type: ignore[arg-type]
            continue

        # Ad / Asset Group
        if ag_name:
            ag = _get_ag(c_name, ag_name)
            if row.get("Max CPC") and not row.get("Ad Type"):
                try:
                    ag.max_cpc = float(str(row["Max CPC"]).strip())
                except ValueError:
                    pass
            headlines = [str(row.get(f"Headline {i}") or "").strip() for i in range(1, 16) if str(row.get(f"Headline {i}") or "").strip()]
            descriptions = [str(row.get(f"Description {i}") or "").strip() for i in range(1, 5) if str(row.get(f"Description {i}") or "").strip()]
            if row.get("Ad Type") or row.get("Asset Group") or headlines or descriptions:
                ag.ads.append(
                    ResponsiveSearchAdSpec(
                        headlines=headlines,
                        descriptions=descriptions,
                        final_url=str(row.get("Final URL") or "https://example.com").strip(),
                        path1=str(row.get("Path 1") or "").strip(),
                        path2=str(row.get("Path 2") or "").strip(),
                        status=str(row.get("Status") or "Paused").strip() or "Paused",
                    )
                )

    if not camp_map:
        raise ValueError("لم يتم العثور على حملات صالحة داخل الملف.")
    return CampaignPlan(title=title, campaigns=list(camp_map.values()))


def import_campaign_plan(
    ai: AIEngine,
    raw_text: str,
    *,
    title: str = "حملة مستوردة",
    provider: str = "auto",
) -> tuple[AIResponse | None, CampaignPlan, list[ValidationIssue]]:
    """Import an existing campaign from Editor CSV deterministically, or arbitrary CSV/text via AI Engine."""
    cleaned = raw_text.lstrip("\ufeff").strip()
    if not cleaned:
        raise ValueError("الرجاء إرفاق ملف CSV أو لصق بيانات الحملة القائمة.")

    first_line = cleaned.splitlines()[0]
    if "Campaign" in first_line and any(col in first_line for col in ("Ad Type", "Criterion Type", "Headline 1", "Asset Group")):
        plan = parse_editor_csv_to_plan(cleaned, title=title)
        return None, plan, validate_campaign_plan(plan)

    register_builder_tools(ai)
    resp, plan = ai.generate_structured(
        system_prompt=BUILDER_SYSTEM_PROMPT,
        user_prompt=(
            f"Title: {title}\n"
            "Convert this existing Google Ads campaign export/table/text into a complete structured CampaignPlan JSON. "
            "Preserve existing campaign names, keywords, budgets, and URLs, and fill missing RSA/extensions strictly within Google Ads limits:\n\n"
            f"{cleaned[:12000]}"
        ),
        response_model=CampaignPlan,
        provider=provider,
        task="google_ads_import_normalizer",
    )
    return _repair_policy_if_needed(ai, resp, plan, provider=provider)


def refine_campaign_plan_with_ai(
    ai: AIEngine,
    plan: CampaignPlan,
    instruction: str,
    *,
    provider: str = "auto",
) -> tuple[AIResponse, CampaignPlan, list[ValidationIssue]]:
    """Modify or optimize an existing CampaignPlan using a natural-language instruction."""
    if not instruction.strip():
        raise ValueError("اكتب التعديل المطلوب تنفيذه على الحملة.")
    register_builder_tools(ai)
    resp, updated = ai.generate_structured(
        system_prompt=BUILDER_SYSTEM_PROMPT,
        user_prompt=(
            f"Modification instruction: {instruction.strip()}\n\n"
            "Update the existing CampaignPlan JSON below according to the instruction while keeping valid structure and Google Ads character limits:\n"
            f"{plan.model_dump_json()}"
        ),
        response_model=CampaignPlan,
        provider=provider,
        task="google_ads_ai_refine",
    )
    return _repair_policy_if_needed(ai, resp, updated, provider=provider)


def remove_campaign_from_plan(plan: CampaignPlan, camp_idx: int) -> int:
    """Remove campaign at index while keeping at least one campaign in the plan."""
    if len(plan.campaigns) > 1 and 0 <= camp_idx < len(plan.campaigns):
        plan.campaigns.pop(camp_idx)
    return max(0, min(camp_idx, len(plan.campaigns) - 1))


def remove_ad_group_from_campaign(plan: CampaignPlan, camp_idx: int, ag_idx: int) -> int:
    """Remove ad group at index while keeping at least one ad group in the campaign."""
    if 0 <= camp_idx < len(plan.campaigns):
        ags = plan.campaigns[camp_idx].ad_groups
        if len(ags) > 1 and 0 <= ag_idx < len(ags):
            ags.pop(ag_idx)
        return max(0, min(ag_idx, len(ags) - 1))
    return 0
