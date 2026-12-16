"""Unit tests for Google Ads Builder domain models, policy validator, and multi-entity CSV compiler."""

from __future__ import annotations

import csv
import io
from unittest.mock import patch

from agent_marketer.ai import AIEngine, AIResponse
from agent_marketer.modules.google_ads_builder import (
    AdGroupSpec,
    CalloutSpec,
    CampaignPlan,
    CampaignSpec,
    KeywordSpec,
    ResponsiveSearchAdSpec,
    SitelinkSpec,
    SnippetSpec,
    compile_editor_csv,
    generate_campaign_plan_with_ai,
    import_campaign_plan,
    parse_editor_csv_to_plan,
    refine_campaign_plan_with_ai,
    validate_campaign_plan,
)


def test_campaign_plan_validator_catches_google_ads_limits() -> None:
    bad_plan = CampaignPlan(
        title="Bad Plan",
        campaigns=[
            CampaignSpec(
                name="Test Search",
                status="Enabled",
                daily_budget=100,
                sitelinks=[SitelinkSpec(link_text="This sitelink text exceeds twenty five chars", final_url="https://alwkala.com")],
                callouts=[CalloutSpec(text="This callout text exceeds 25 chars limit")],
                ad_groups=[
                    AdGroupSpec(
                        name="AG1",
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["Short 1", "This headline is way too long exceeding thirty characters"],
                                descriptions=["Valid description one"],
                                final_url="ftp://invalid",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    issues = validate_campaign_plan(bad_plan)
    paths = {i.path for i in issues}
    assert any("status" in p for p in paths)
    assert any("sitelinks" in p for p in paths)
    assert any("callouts" in p for p in paths)
    assert any("headlines" in p for p in paths)
    assert any("descriptions" in p for p in paths)
    assert any("final_url" in p for p in paths)


def test_compile_editor_csv_outputs_all_entities() -> None:
    plan = CampaignPlan(
        title="Alnozom Search",
        campaigns=[
            CampaignSpec(
                name="Alnozom Folding Glass",
                campaign_type="Search",
                status="Paused",
                daily_budget=150.0,
                negative_keywords=[KeywordSpec(text="مجانا", match_type="Negative Exact")],
                sitelinks=[SitelinkSpec(link_text="معرض الأعمال", desc1="شاهد أحدث المشاريع", desc2="تركيب في كل المدن", final_url="https://alwkala.com/work")],
                callouts=[CalloutSpec(text="ضمان 5 سنوات")],
                snippets=[SnippetSpec(header="Services", values=["زجاج سيكوريت", "فولدنج جلاس", "واجهات"])],
                ad_groups=[
                    AdGroupSpec(
                        name="Folding Systems",
                        max_cpc=2.0,
                        keywords=[KeywordSpec(text="زجاج قابل للطي", match_type="Phrase")],
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["أنظمة زجاج فولدنج", "ضمان 5 سنوات", "اتصل الآن للمعاينة"],
                                descriptions=["أفضل أنظمة الزجاج القابل للطي للمساحات الحديثة.", "تواصل معنا لمعاينة مجانية وعرض سعر فوري."],
                                final_url="https://alwkala.com",
                                path1="glass",
                                path2="folding",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    assert validate_campaign_plan(plan) == []
    csv_text = compile_editor_csv(plan)
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    assert rows[0]["Campaign Status"] == "Paused"
    assert any(r["Criterion Type"] == "Negative Exact" and r["Keyword"] == "مجانا" for r in rows)
    assert any(r["Sitelink Text"] == "معرض الأعمال" for r in rows)
    assert any(r["Callout Text"] == "ضمان 5 سنوات" for r in rows)
    assert any(r["Structured Snippet Header"] == "Services" for r in rows)
    assert any(r["Ad Type"] == "Responsive search ad" and r["Headline 1"] == "أنظمة زجاج فولدنج" for r in rows)


def test_generate_campaign_plan_with_ai_facade() -> None:
    ai = AIEngine()
    fake_plan = CampaignPlan(
        title="AI Generated",
        campaigns=[
            CampaignSpec(
                name="AI Search",
                ad_groups=[
                    AdGroupSpec(
                        name="Core",
                        keywords=[KeywordSpec(text="شركة تسويق", match_type="Exact")],
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["عنوان أول", "عنوان ثاني", "عنوان ثالث"],
                                descriptions=["وصف أول احترافي متوافق مع جوجل.", "وصف ثاني احترافي متوافق مع جوجل."],
                                final_url="https://alwkala.com",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    with patch.object(ai, "generate_structured", return_value=(AIResponse(content="{}", provider="gemini", model="gemini-2.5-flash"), fake_plan)):
        resp, plan, issues = generate_campaign_plan_with_ai(ai, brief="شركة تسويق رقمي")
    assert resp.provider == "gemini"
    assert plan.campaigns[0].status == "Paused"
    assert issues == []


def test_policy_self_repair_and_pmax_csv() -> None:
    ai = AIEngine()
    bad_plan = CampaignPlan(
        title="Overlong",
        campaigns=[
            CampaignSpec(
                name="PMax Core",
                campaign_type="Performance Max",
                ad_groups=[
                    AdGroupSpec(
                        name="Asset Group 1",
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["Short", "Another", "This headline is definitely longer than thirty characters"],
                                descriptions=["Valid description one here.", "Valid description two here."],
                                final_url="https://alwkala.com",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    fixed_plan = CampaignPlan(
        title="Fixed PMax",
        campaigns=[
            CampaignSpec(
                name="PMax Core",
                campaign_type="Performance Max",
                ad_groups=[
                    AdGroupSpec(
                        name="Asset Group 1",
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["Short", "Another", "Third OK"],
                                descriptions=["Valid description one here.", "Valid description two here."],
                                final_url="https://alwkala.com",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    with patch.object(
        ai,
        "generate_structured",
        side_effect=[
            (AIResponse(content="{}", provider="gemini", model="gemini-2.5-flash"), bad_plan),
            (AIResponse(content="{}", provider="gemini", model="gemini-2.5-flash"), fixed_plan),
        ],
    ) as mock_gen:
        _, final_plan, issues = generate_campaign_plan_with_ai(ai, brief="PMax test")
    assert mock_gen.call_count == 2
    assert issues == []
    csv_out = compile_editor_csv(final_plan)
    assert "Asset Group 1" in csv_out
    assert "Long Headline" in csv_out


def test_parse_editor_csv_roundtrip_and_ai_refine() -> None:
    plan = CampaignPlan(
        title="Roundtrip",
        campaigns=[
            CampaignSpec(
                name="Glass Search",
                daily_budget=120.0,
                negative_keywords=[KeywordSpec(text="مجانا", match_type="Negative Exact")],
                sitelinks=[SitelinkSpec(link_text="تواصل معنا", final_url="https://alwkala.com/c")],
                callouts=[CalloutSpec(text="ضمان 5 سنوات")],
                ad_groups=[
                    AdGroupSpec(
                        name="AG1",
                        keywords=[KeywordSpec(text="زجاج سيكوريت", match_type="Phrase")],
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["زجاج سيكوريت", "تركيب فوري", "ضمان شامل"],
                                descriptions=["أفضل خدمات تركيب الزجاج.", "اتصل الآن للمعاينة."],
                                final_url="https://alwkala.com",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    compiled = compile_editor_csv(plan)
    parsed = parse_editor_csv_to_plan(compiled, title="Imported")
    assert parsed.campaigns[0].name == "Glass Search"
    assert parsed.campaigns[0].daily_budget == 120.0
    assert parsed.campaigns[0].ad_groups[0].keywords[0].text == "زجاج سيكوريت"
    assert parsed.campaigns[0].negative_keywords[0].text == "مجانا"
    assert parsed.campaigns[0].sitelinks[0].link_text == "تواصل معنا"
    assert parsed.campaigns[0].callouts[0].text == "ضمان 5 سنوات"

    ai = AIEngine()
    _, imp_plan, imp_issues = import_campaign_plan(ai, compiled)
    assert imp_plan.campaigns[0].name == "Glass Search"
    assert imp_issues == []

    refined_plan = parsed.model_copy(deep=True)
    refined_plan.campaigns[0].daily_budget = 250.0
    with patch.object(ai, "generate_structured", return_value=(AIResponse(content="{}", provider="gemini", model="gemini-2.5-flash"), refined_plan)):
        _, out_plan, _ = refine_campaign_plan_with_ai(ai, parsed, "ارفع الميزانية إلى 250")
    assert out_plan.campaigns[0].daily_budget == 250.0


