"""Unified Google Ads Editor CSV Studio: Create (AI), Import Existing (CSV/AI), & Advanced Editor."""

from __future__ import annotations

import csv
import io
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, Header, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, StreamingResponse

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.settings_registry import GOOGLE_ADS_EDITOR_URL
from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.meta_token_vault import TokenVault
from agent_marketer.modules.google_ads_builder import (
    AdGroupSpec,
    CalloutSpec,
    CampaignPlan,
    CampaignSpec,
    KeywordSpec,
    ResponsiveSearchAdSpec,
    SitelinkSpec,
    SnippetSpec,
    ValidationIssue,
    compile_editor_csv,
    generate_campaign_plan_with_ai,
    import_campaign_plan,
    refine_campaign_plan_with_ai,
    remove_ad_group_from_campaign,
    remove_campaign_from_plan,
    starter_plan,
    validate_campaign_plan,
)
from agent_marketer.runtime import MarketingRuntime
from web.htmx.common import ICON_ALERT, ICON_CHART, ICON_DOC, ICON_WALLET, bdi, esc, kpi_card, platform_logo, require_csrf

QUICK_TEMPLATES: tuple[tuple[str, str, str, str], ...] = (
    ("خدمات محلية Search", "Search", "ar", "حملة بحث لخدمات تركيب وصيانة زجاج سيكوريت وفولدنج جلاس للفلل والمحلات مع ضمان 5 سنوات وميزانية 150 يومياً."),
    ("تجارة إلكترونية PMax", "Performance Max", "ar", "حملة Performance Max لمتجر إلكتروني لبيع منتجات العناية والهدايا مع شحن سريع والدفع عند الاستلام."),
    ("B2B Lead Gen", "Search", "en", "B2B lead generation Search campaign for enterprise cloud accounting and ERP consulting targeting finance directors."),
    ("SaaS", "Search", "en", "SaaS Search campaign for an AI-powered marketing analytics platform offering a 14-day free trial."),
)

VALID_MODES = ("easy", "import", "advanced")


def _load_plan(vault: TokenVault, draft_id: str) -> tuple[str, CampaignPlan]:
    if draft_id:
        row = vault.get_draft(draft_id)
        if row:
            return row["draft_id"], CampaignPlan.model_validate_json(row["plan_json"])
    drafts = vault.list_drafts(limit=1)
    if drafts:
        row = vault.get_draft(drafts[0]["draft_id"])
        if row:
            return row["draft_id"], CampaignPlan.model_validate_json(row["plan_json"])
    return "draft-default", starter_plan()


def _issues_html(issues: list[ValidationIssue]) -> str:
    if not issues:
        return "<span class='qhr-badge qhr-ok'>مطابق تماماً لقواعد Google Ads Editor</span>"
    items = "".join(
        f"<li><span class='qhr-badge {'qhr-warn' if i.severity == 'error' else 'qhr-muted'}'>{esc(i.severity)}</span> "
        f"<strong>{bdi(i.path)}</strong>: {esc(i.message)}</li>"
        for i in issues[:10]
    )
    return f"<ul style='margin:6px 0 0;padding-inline-start:18px;font-size:12px;line-height:1.7;'>{items}</ul>"


def _char_badge(text: str, limit: int) -> str:
    n = len(text.strip())
    if n > limit:
        cls = "qhr-warn"
    elif n >= int(limit * 0.85):
        cls = "qhr-char-amber"
    else:
        cls = "qhr-ok"
    return f"<span class='qhr-badge {cls}'>{bdi(f'{n}/{limit}')}</span>"


def _serp_preview_html(camp: CampaignSpec, ad: ResponsiveSearchAdSpec) -> str:
    h_line = " | ".join(h for h in ad.headlines[:3] if h.strip()) or "عنوان الإعلان الرئيسي"
    d_line = " ".join(d for d in ad.descriptions[:2] if d.strip()) or "وصف الإعلان يظهر هنا مع تفاصيل العرض."
    path_str = "/".join(p for p in (ad.path1.strip(), ad.path2.strip()) if p)
    display_url = f"{ad.final_url.rstrip('/')}/{path_str}" if path_str else ad.final_url
    sl_html = " · ".join(f"<span style='color:#1d4ed8;'>{esc(s.link_text)}</span>" for s in camp.sitelinks[:4] if s.link_text.strip())
    co_html = " · ".join(esc(c.text) for c in camp.callouts[:4] if c.text.strip())
    return (
        "<div class='qhr-serp-card'>"
        "<div class='qhr-toolbar' style='margin:0 0 6px;'><strong>معاينة إعلان البحث (<bdi dir='ltr'>SERP Preview</bdi>)</strong>"
        "<span class='qhr-badge qhr-muted'>مباشر</span></div>"
        f"<div id='serp-url' class='qhr-serp-url'>{bdi(display_url)}</div>"
        f"<div id='serp-title' class='qhr-serp-title'>{esc(h_line)}</div>"
        f"<div id='serp-desc' style='font-size:13px;line-height:1.6;'>{esc(d_line)}</div>"
        + (f"<div style='font-size:12px;margin-block-start:4px;color:var(--qhr-muted);'>{co_html}</div>" if co_html else "")
        + (f"<div style='font-size:12px;margin-block-start:4px;'>{sl_html}</div>" if sl_html else "")
        + "</div>"
    )


def _csv_preview_table(plan: CampaignPlan) -> str:
    raw = compile_editor_csv(plan)
    rows = list(csv.DictReader(io.StringIO(raw)))
    cols = ["Campaign", "Campaign Status", "Campaign Type", "Ad Group", "Asset Group", "Keyword", "Criterion Type", "Ad Type", "Headline 1", "Sitelink Text", "Callout Text"]
    ths = "".join(f"<th>{esc(c)}</th>" for c in cols)
    trs = "".join(
        "<tr>" + "".join(f"<td>{bdi(r.get(c, ''))}</td>" for c in cols) + "</tr>"
        for r in rows[:25]
    ) or "<tr><td colspan='11'>لا توجد صفوف</td></tr>"
    return (
        "<div class='qhr-card'>"
        f"<div class='qhr-toolbar'><strong>معاينة صفوف <bdi dir='ltr'>Google Ads Editor CSV ({len(rows)})</bdi></strong>"
        "<button type='button' class='qhr-btn qhr-btn-secondary' onclick=\"copyBuilderCsv(this)\">نسخ CSV</button></div>"
        f"<textarea id='builder-csv-raw' style='display:none;'>{esc(raw)}</textarea>"
        f"<div class='qhr-table-wrap'><table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>"
        "</div>"
    )


def _draft_bar_html(vault: TokenVault, active_id: str, active_mode: str) -> str:
    drafts = vault.list_drafts(limit=25)
    opts = "".join(
        f"<option value='{esc(d['draft_id'])}' {'selected' if d['draft_id'] == active_id else ''}>{esc(d['title'])} ({bdi(d['draft_id'])})</option>"
        for d in drafts
    ) or f"<option value='{esc(active_id)}'>مسودة حالية</option>"
    return (
        "<div class='qhr-card qhr-toolbar' style='margin-block-end:12px;'>"
        "<form hx-get='/ui/partials/google/csv' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-actions'>"
        f"<input type='hidden' name='mode' value='{esc(active_mode)}'>"
        f"<select class='qhr-select' name='draft_id' onchange='this.form.requestSubmit()'>{opts}</select>"
        "<button class='qhr-btn qhr-btn-secondary' type='submit'>فتح</button>"
        "</form>"
        "<div class='qhr-actions'>"
        "<button class='qhr-btn qhr-btn-secondary' type='button' hx-post='/ui/actions/google/builder/new-draft' hx-target='#workspace' hx-indicator='#global-spin'>مسودة جديدة</button>"
        f"<button class='qhr-btn qhr-btn-secondary' type='button' hx-post='/ui/actions/google/builder/duplicate-draft' hx-vals='{{\"draft_id\":\"{esc(active_id)}\"}}' hx-target='#workspace' hx-indicator='#global-spin'>نسخ المسودة</button>"
        f"<button class='qhr-btn qhr-btn-warn' type='button' hx-post='/ui/actions/google/builder/delete-draft' hx-vals='{{\"draft_id\":\"{esc(active_id)}\"}}' hx-target='#workspace' hx-confirm='تأكيد حذف المسودة؟' hx-indicator='#global-spin'>حذف</button>"
        "</div></div>"
    )


def _render_easy_mode(draft_id: str, plan: CampaignPlan, issues: list[ValidationIssue]) -> str:
    camp0 = plan.campaigns[0] if plan.campaigns else None
    summary = ""
    if camp0:
        ag_count = sum(len(c.ad_groups) for c in plan.campaigns)
        kw_count = sum(len(ag.keywords) for c in plan.campaigns for ag in c.ad_groups)
        ad_count = sum(len(ag.ads) for c in plan.campaigns for ag in c.ad_groups)
        ext_count = sum(len(c.sitelinks) + len(c.callouts) + len(c.snippets) for c in plan.campaigns)
        kpis = (
            kpi_card("الحملات", len(plan.campaigns), ICON_WALLET)
            + kpi_card("المجموعات", ag_count, ICON_CHART)
            + kpi_card("الكلمات", kw_count, ICON_DOC)
            + kpi_card("الإعلانات والإضافات", ad_count + ext_count, ICON_ALERT)
        )
        summary = (
            f"<div class='qhr-kpi-grid'>{kpis}</div>"
            "<div class='qhr-card'>"
            f"<div class='qhr-toolbar'><strong>ملخص المسودة: {esc(plan.title)}</strong>"
            "<div class='qhr-actions'>"
            f"<button class='qhr-btn qhr-btn-secondary' type='button' hx-get='/ui/partials/google/csv?mode=advanced&draft_id={esc(draft_id)}' hx-target='#workspace' hx-indicator='#global-spin'>تعديل في المحرر المتقدم</button>"
            f"<button class='qhr-btn qhr-btn-secondary' type='button' hx-get='/ui/partials/google/csv?mode=advanced&draft_id={esc(draft_id)}&section=preview' hx-target='#workspace' hx-indicator='#global-spin'>معاينة CSV</button>"
            f"<a class='qhr-btn' href='/ui/export/google/builder-csv?draft_id={esc(draft_id)}'>تحميل Editor CSV</a>"
            "</div></div>"
            f"{_issues_html(issues)}</div>"
        )

    tpl_btns = "".join(
        f"<button type='button' class='qhr-btn qhr-btn-secondary' style='font-size:12px;' "
        f"onclick=\"applyBuilderTpl('{esc(ctype)}','{esc(lang)}','{esc(text)}')\">{esc(lbl)}</button>"
        for lbl, ctype, lang, text in QUICK_TEMPLATES
    )

    return (
        "<div class='qhr-card' style='margin-block-end:14px;'>"
        "<div class='qhr-toolbar'><strong>إنشاء حملة جديدة بالـ AI (<bdi dir='ltr'>Easy Create</bdi>)</strong>"
        "<span class='qhr-badge qhr-plat-google'>حالة Paused افتراضياً</span></div>"
        f"<div class='qhr-actions' style='margin-block-end:10px;'><span style='font-size:12px;color:var(--qhr-muted);'>قوالب سريعة:</span>{tpl_btns}</div>"
        "<form id='easy-builder-form' hx-post='/ui/actions/google/builder/generate' hx-target='#workspace' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;'>"
        "<textarea id='easy-brief' class='qhr-input' name='brief' rows='3' placeholder='اكتب وصف النشاط أو الخدمة أو أهداف الحملة بحرية...' required style='inline-size:100%;'></textarea>"
        "<div class='qhr-settings-grid'>"
        "<input class='qhr-input' type='url' name='final_url' value='https://alwkala.com' placeholder='الرابط المستهدف (Final URL)'>"
        "<input class='qhr-input' type='text' name='location' value='Egypt' placeholder='الاستهداف الجغرافي'>"
        "<select id='easy-ctype' class='qhr-select' name='campaign_type'><option value='Search'>Search (RSA)</option><option value='Performance Max'>Performance Max</option><option value='Display'>Display</option><option value='Demand Gen'>Demand Gen</option><option value='Shopping'>Shopping</option><option value='Video'>Video</option></select>"
        "<select id='easy-lang' class='qhr-select' name='language'><option value='ar'>العربية (ar)</option><option value='en'>English (en)</option><option value='ar;en'>ثنائي (ar;en)</option></select>"
        "<select class='qhr-select' name='provider'><option value='auto'>المزود: تلقائي (Auto)</option><option value='gemini'>Gemini</option><option value='openai'>OpenAI</option><option value='llama_cpp'>llama.cpp (محلي)</option></select>"
        "<label class='qhr-actions' style='font-size:13px;cursor:pointer;'><input type='checkbox' name='analyze_landing' value='1'> <span>تحليل صفحة الهبوط (SEO)</span></label>"
        "</div>"
        "<div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>توليد الحملة بالذكاء الاصطناعي</button></div>"
        "</form></div>"
        f"{summary}"
        "<script>"
        "function applyBuilderTpl(ct,lang,txt){var b=document.getElementById('easy-brief');if(b)b.value=txt;var c=document.getElementById('easy-ctype');if(c)c.value=ct;var l=document.getElementById('easy-lang');if(l)l.value=lang;}"
        "</script>"
    )


def _render_import_mode() -> str:
    return (
        "<div class='qhr-card'>"
        "<div class='qhr-toolbar'><strong>استيراد وتعديل حملة قائمة (<bdi dir='ltr'>CSV / Text</bdi>)</strong>"
        "<span class='qhr-badge qhr-ok'>تحويل حتمي أو عبر AI</span></div>"
        "<p style='font-size:13px;color:var(--qhr-muted);margin-block:0 12px;'>"
        "ارفع ملف <bdi dir='ltr'>Google Ads Editor CSV</bdi> حالي، أو الصق جدول حملة قائمة من Google Ads / Excel بأي أعمدة، ليتم تحويلها إلى مسودة قابلة للتعديل والتطوير بالذكاء الاصطناعي."
        "</p>"
        "<form hx-post='/ui/actions/google/builder/import' hx-target='#workspace' hx-encoding='multipart/form-data' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;'>"
        "<div class='qhr-settings-grid'>"
        "<input class='qhr-input' type='text' name='title' value='حملة مستوردة' placeholder='عنوان المسودة'>"
        "<input class='qhr-input' type='file' name='csv_file' accept='.csv,.tsv,text/csv,text/plain'>"
        "<select class='qhr-select' name='provider'><option value='auto'>المحوّل: تلقائي (Editor CSV ثم AI)</option><option value='gemini'>Gemini</option><option value='openai'>OpenAI</option><option value='llama_cpp'>llama.cpp</option></select>"
        "</div>"
        "<textarea class='qhr-input' name='raw_text' rows='7' dir='ltr' placeholder='الصق هنا محتوى CSV أو بيانات الحملة الحالية...' style='inline-size:100%;font-family:monospace;font-size:12px;'></textarea>"
        "<div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>استيراد وفتح في المحرر</button></div>"
        "</form></div>"
    )


def _render_advanced_mode(
    draft_id: str,
    plan: CampaignPlan,
    section: str,
    camp_idx: int,
    ag_idx: int,
    issues: list[ValidationIssue],
) -> str:
    if not plan.campaigns:
        plan.campaigns.append(CampaignSpec(name="Search Campaign 01"))
    safe_ci = max(0, min(camp_idx, len(plan.campaigns) - 1))
    camp = plan.campaigns[safe_ci]
    if not camp.ad_groups:
        camp.ad_groups.append(AdGroupSpec(name="Ad Group 01"))
    safe_ai = max(0, min(ag_idx, len(camp.ad_groups) - 1))
    ag = camp.ad_groups[safe_ai]
    ad = ag.ads[0] if ag.ads else ResponsiveSearchAdSpec()

    camp_opts = "".join(f"<option value='{i}' {'selected' if i == safe_ci else ''}>{esc(c.name)}</option>" for i, c in enumerate(plan.campaigns))
    ag_opts = "".join(f"<option value='{i}' {'selected' if i == safe_ai else ''}>{esc(g.name)}</option>" for i, g in enumerate(camp.ad_groups))

    ai_refine_bar = (
        "<form hx-post='/ui/actions/google/builder/refine' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-card qhr-actions' style='margin-block-end:12px;'>"
        f"<input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='camp_idx' value='{safe_ci}'><input type='hidden' name='ag_idx' value='{safe_ai}'><input type='hidden' name='section' value='{esc(section)}'>"
        "<input class='qhr-input' type='text' name='instruction' placeholder='اطلب تعديلاً بالذكاء الاصطناعي على هذه المسودة (مثلاً: أضف مجموعة للتركيبات التجارية وحسّن العناوين)...' required style='flex:1;min-inline-size:240px;'>"
        "<button class='qhr-btn' type='submit' hx-disabled-elt='this'>تعديل بالـ AI</button>"
        "</form>"
    )

    ctx_bar = (
        "<div class='qhr-card qhr-toolbar' style='margin-block-end:12px;'>"
        "<form hx-get='/ui/partials/google/csv' hx-target='#workspace' hx-indicator='#global-spin' class='qhr-actions'>"
        f"<input type='hidden' name='mode' value='advanced'><input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='section' value='{esc(section)}'>"
        f"<label style='font-size:12px;'>الحملة:</label><select class='qhr-select' name='camp_idx' onchange='this.form.requestSubmit()'>{camp_opts}</select>"
        f"<label style='font-size:12px;'>المجموعة:</label><select class='qhr-select' name='ag_idx' onchange='this.form.requestSubmit()'>{ag_opts}</select>"
        "</form>"
        "<div class='qhr-actions'>"
        f"<button type='button' class='qhr-btn qhr-btn-secondary' hx-post='/ui/actions/google/builder/add-entity' hx-vals='{{\"draft_id\":\"{esc(draft_id)}\",\"kind\":\"campaign\",\"camp_idx\":{safe_ci}}}' hx-target='#workspace' hx-indicator='#global-spin'>+ حملة</button>"
        f"<button type='button' class='qhr-btn qhr-btn-secondary' hx-post='/ui/actions/google/builder/add-entity' hx-vals='{{\"draft_id\":\"{esc(draft_id)}\",\"kind\":\"ad_group\",\"camp_idx\":{safe_ci}}}' hx-target='#workspace' hx-indicator='#global-spin'>+ مجموعة</button>"
        f"<button type='button' class='qhr-btn qhr-btn-warn' hx-post='/ui/actions/google/builder/remove-entity' hx-vals='{{\"draft_id\":\"{esc(draft_id)}\",\"kind\":\"ad_group\",\"camp_idx\":{safe_ci},\"ag_idx\":{safe_ai}}}' hx-target='#workspace' hx-confirm='تأكيد حذف المجموعة؟' hx-indicator='#global-spin'>- مجموعة</button>"
        f"<button type='button' class='qhr-btn qhr-btn-warn' hx-post='/ui/actions/google/builder/remove-entity' hx-vals='{{\"draft_id\":\"{esc(draft_id)}\",\"kind\":\"campaign\",\"camp_idx\":{safe_ci}}}' hx-target='#workspace' hx-confirm='تأكيد حذف الحملة؟' hx-indicator='#global-spin'>- حملة</button>"
        "</div></div>"
    )

    sec_tabs = (
        "<div class='qhr-subtabs'>"
        + "".join(
            f"<button type='button' class='qhr-subtab {'active' if section == sid else ''}' "
            f"hx-get='/ui/partials/google/csv?mode=advanced&draft_id={esc(draft_id)}&camp_idx={safe_ci}&ag_idx={safe_ai}&section={sid}' hx-target='#workspace' hx-indicator='#global-spin'>{lbl}</button>"
            for sid, lbl in (
                ("campaigns", "الحملات والميزانية"),
                ("keywords", "المجموعات والكلمات"),
                ("ads", "إعلانات RSA"),
                ("assets", "الإضافات"),
                ("preview", "معاينة CSV"),
                ("json", "JSON خام"),
            )
        )
        + "</div>"
    )

    if section == "keywords":
        pos_lines = "\n".join(f"{k.text} | {k.match_type}" for k in ag.keywords)
        neg_lines = "\n".join(f"{k.text} | {k.match_type}" for k in camp.negative_keywords)
        body = (
            "<form hx-post='/ui/actions/google/builder/save' hx-target='#workspace' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;'>"
            f"<input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='section' value='keywords'><input type='hidden' name='camp_idx' value='{safe_ci}'><input type='hidden' name='ag_idx' value='{safe_ai}'>"
            "<div class='qhr-settings-grid'>"
            f"<div><label style='font-size:12px;font-weight:700;'>اسم المجموعة الإعلانية</label><input class='qhr-input' name='ag_name' value='{esc(ag.name)}' style='inline-size:100%;'></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>Max CPC</label><input class='qhr-input' type='number' step='0.1' name='ag_max_cpc' value='{esc(ag.max_cpc or 1.0)}' style='inline-size:100%;'></div>"
            "</div>"
            "<div class='qhr-settings-grid'>"
            f"<div><label style='font-size:12px;font-weight:700;'>الكلمات المفتاحية (كلمة | نوع المطابقة)</label><textarea class='qhr-input' name='keywords_text' rows='6' style='inline-size:100%;'>{esc(pos_lines)}</textarea></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>الكلمات السلبية (كلمة | Negative Exact/Phrase)</label><textarea class='qhr-input' name='negatives_text' rows='6' style='inline-size:100%;'>{esc(neg_lines)}</textarea></div>"
            "</div>"
            "<div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ التعديلات</button></div></form>"
        )
    elif section == "ads":
        h_badges = "".join(_char_badge(h, 30) for h in ad.headlines[:6])
        d_badges = "".join(_char_badge(d, 90) for d in ad.descriptions[:4])
        body = (
            f"{_serp_preview_html(camp, ad)}"
            "<form hx-post='/ui/actions/google/builder/save' hx-target='#workspace' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;margin-block-start:12px;'>"
            f"<input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='section' value='ads'><input type='hidden' name='camp_idx' value='{safe_ci}'><input type='hidden' name='ag_idx' value='{safe_ai}'>"
            "<div class='qhr-settings-grid'>"
            f"<div><label style='font-size:12px;font-weight:700;'>Final URL</label><input id='rsa-url' class='qhr-input' type='url' name='final_url' value='{esc(ad.final_url)}' oninput='updateSerpPreview()' style='inline-size:100%;'></div>"
            f"<div class='qhr-actions'><input id='rsa-p1' class='qhr-input' name='path1' value='{esc(ad.path1)}' placeholder='Path 1 (≤15)' oninput='updateSerpPreview()' style='flex:1;'><input id='rsa-p2' class='qhr-input' name='path2' value='{esc(ad.path2)}' placeholder='Path 2 (≤15)' oninput='updateSerpPreview()' style='flex:1;'></div>"
            "</div>"
            f"<div><div class='qhr-toolbar' style='margin:0 0 4px;'><label style='font-size:12px;font-weight:700;'>العناوين (سطر لكل عنوان — حد 30 حرفاً)</label><div id='h-live-badges' class='qhr-actions'>{h_badges}</div></div>"
            f"<textarea id='rsa-headlines' class='qhr-input' name='headlines_text' rows='5' oninput=\"updateLineBadges(this,'h-live-badges',30);updateSerpPreview()\" style='inline-size:100%;'>{esc(chr(10).join(ad.headlines))}</textarea></div>"
            f"<div><div class='qhr-toolbar' style='margin:0 0 4px;'><label style='font-size:12px;font-weight:700;'>الأوصاف (سطر لكل وصف — حد 90 حرفاً)</label><div id='d-live-badges' class='qhr-actions'>{d_badges}</div></div>"
            f"<textarea id='rsa-descs' class='qhr-input' name='descriptions_text' rows='4' oninput=\"updateLineBadges(this,'d-live-badges',90);updateSerpPreview()\" style='inline-size:100%;'>{esc(chr(10).join(ad.descriptions))}</textarea></div>"
            "<div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ وفحص الأحرف</button></div></form>"
        )
    elif section == "assets":
        sl_lines = "\n".join(f"{s.link_text} | {s.desc1} | {s.desc2} | {s.final_url}" for s in camp.sitelinks)
        co_lines = "\n".join(c.text for c in camp.callouts)
        sn0 = camp.snippets[0] if camp.snippets else SnippetSpec()
        body = (
            "<form hx-post='/ui/actions/google/builder/save' hx-target='#workspace' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;'>"
            f"<input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='section' value='assets'><input type='hidden' name='camp_idx' value='{safe_ci}'><input type='hidden' name='ag_idx' value='{safe_ai}'>"
            f"<div><label style='font-size:12px;font-weight:700;'>Sitelinks (النص ≤25 | وصف1 ≤35 | وصف2 ≤35 | الرابط)</label><textarea class='qhr-input' name='sitelinks_text' rows='4' style='inline-size:100%;'>{esc(sl_lines)}</textarea></div>"
            "<div class='qhr-settings-grid'>"
            f"<div><label style='font-size:12px;font-weight:700;'>Callouts (سطر لكل عنصر ≤25)</label><textarea class='qhr-input' name='callouts_text' rows='4' style='inline-size:100%;'>{esc(co_lines)}</textarea></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>Structured Snippet ({esc(sn0.header)}) — قيم مفصولة بفاصلة</label>"
            f"<input class='qhr-input' name='snippet_header' value='{esc(sn0.header)}' style='inline-size:100%;margin-block-end:6px;'>"
            f"<textarea class='qhr-input' name='snippet_values' rows='2' style='inline-size:100%;'>{esc(', '.join(sn0.values))}</textarea></div>"
            "</div><div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ الإضافات</button></div></form>"
        )
    elif section == "preview":
        body = _csv_preview_table(plan)
    elif section == "json":
        body = (
            "<form hx-post='/ui/actions/google/builder/save' hx-target='#workspace' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;'>"
            f"<input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='section' value='json'><input type='hidden' name='camp_idx' value='{safe_ci}'><input type='hidden' name='ag_idx' value='{safe_ai}'>"
            f"<textarea class='qhr-input' name='plan_json' rows='14' dir='ltr' style='inline-size:100%;font-family:monospace;font-size:12px;'>{esc(plan.model_dump_json(indent=2))}</textarea>"
            "<div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ JSON</button></div></form>"
        )
    else:
        body = (
            "<form hx-post='/ui/actions/google/builder/save' hx-target='#workspace' hx-indicator='#global-spin' style='display:flex;flex-direction:column;gap:10px;'>"
            f"<input type='hidden' name='draft_id' value='{esc(draft_id)}'><input type='hidden' name='section' value='campaigns'><input type='hidden' name='camp_idx' value='{safe_ci}'><input type='hidden' name='ag_idx' value='{safe_ai}'>"
            "<div class='qhr-settings-grid'>"
            f"<div><label style='font-size:12px;font-weight:700;'>اسم الحملة</label><input class='qhr-input' name='camp_name' value='{esc(camp.name)}' style='inline-size:100%;'></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>نوع الحملة</label><select class='qhr-select' name='campaign_type' style='inline-size:100%;'>"
            + "".join(f"<option value='{t}' {'selected' if camp.campaign_type == t else ''}>{t}</option>" for t in ("Search", "Performance Max", "Display", "Demand Gen", "Video", "Shopping"))
            + "</select></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>الميزانية اليومية</label><input class='qhr-input' type='number' step='1' min='1' name='daily_budget' value='{esc(camp.daily_budget)}' style='inline-size:100%;'></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>استراتيجية المزايدة</label><select class='qhr-select' name='bid_strategy' style='inline-size:100%;'>"
            + "".join(f"<option value='{b}' {'selected' if camp.bid_strategy == b else ''}>{b}</option>" for b in ("Maximize Conversions", "Maximize Clicks", "Manual CPC", "Target CPA", "Target ROAS"))
            + "</select></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>الحالة (الافتراضي Paused)</label><select class='qhr-select' name='status' style='inline-size:100%;'><option value='Paused' {'selected' if camp.status == 'Paused' else ''}>Paused</option><option value='Enabled' {'selected' if camp.status == 'Enabled' else ''}>Enabled</option></select></div>"
            f"<div><label style='font-size:12px;font-weight:700;'>الموقع واللغات</label><div class='qhr-actions'><input class='qhr-input' name='locations' value='{esc(camp.locations)}' style='flex:1;'><input class='qhr-input' name='languages' value='{esc(camp.languages)}' style='inline-size:90px;'></div></div>"
            "</div><div><button class='qhr-btn' type='submit' hx-disabled-elt='this'>حفظ الإعدادات</button></div></form>"
        )

    return (
        f"{ai_refine_bar}{ctx_bar}{sec_tabs}"
        f"<div class='qhr-card' style='margin-block-end:12px;'>{body}</div>"
        f"<div class='qhr-card'><strong>حالة التحقق من القواعد</strong>{_issues_html(issues)}</div>"
        "<script>"
        "function updateLineBadges(ta,targetId,limit){var box=document.getElementById(targetId);if(!box)return;var lines=ta.value.split(/\\r?\\n/).filter(function(x){return x.trim().length>0;}).slice(0,6);box.innerHTML=lines.map(function(l){var n=l.trim().length;var cls=n>limit?'qhr-warn':(n>=Math.floor(limit*0.85)?'qhr-char-amber':'qhr-ok');return \"<span class='qhr-badge \"+cls+\"'><bdi dir='ltr'>\"+n+\"/\"+limit+\"</bdi></span>\";}).join('');}"
        "function updateSerpPreview(){var h=document.getElementById('rsa-headlines'),d=document.getElementById('rsa-descs'),u=document.getElementById('rsa-url'),p1=document.getElementById('rsa-p1'),p2=document.getElementById('rsa-p2');if(h&&document.getElementById('serp-title')){var hl=h.value.split(/\\r?\\n/).map(function(x){return x.trim();}).filter(Boolean).slice(0,3).join(' | ');document.getElementById('serp-title').textContent=hl||'عنوان الإعلان الرئيسي';}if(d&&document.getElementById('serp-desc')){var dl=d.value.split(/\\r?\\n/).map(function(x){return x.trim();}).filter(Boolean).slice(0,2).join(' ');document.getElementById('serp-desc').textContent=dl||'وصف الإعلان';}if(u&&document.getElementById('serp-url')){var ps=[p1?p1.value.trim():'',p2?p2.value.trim():''].filter(Boolean).join('/');var base=u.value.replace(/\\/+$/,'');document.getElementById('serp-url').textContent=ps?base+'/'+ps:base;}}"
        "function copyBuilderCsv(btn){var t=document.getElementById('builder-csv-raw');if(!t)return;navigator.clipboard.writeText(t.value).then(function(){btn.textContent='تم النسخ';setTimeout(function(){btn.textContent='نسخ CSV';},1500);});}"
        "</script>"
    )


def render_google_builder_partial(
    workspace: Path,
    *,
    mode: str = "easy",
    draft_id: str = "",
    section: str = "campaigns",
    camp_idx: int = 0,
    ag_idx: int = 0,
    notice: str = "",
    error: str = "",
) -> str:
    load_repo_env()
    vault = TokenVault(db_path=workspace / "meta_tokens.db")
    active_id, plan = _load_plan(vault, draft_id)
    issues = validate_campaign_plan(plan)
    active_mode = mode if mode in VALID_MODES else "easy"

    mode_pills = (
        "<div class='qhr-actions'>"
        f"<button type='button' class='qhr-btn {'qhr-btn-secondary' if active_mode != 'easy' else ''}' hx-get='/ui/partials/google/csv?mode=easy&draft_id={esc(active_id)}' hx-target='#workspace' hx-indicator='#global-spin'>إنشاء بالـ AI</button>"
        f"<button type='button' class='qhr-btn {'qhr-btn-secondary' if active_mode != 'import' else ''}' hx-get='/ui/partials/google/csv?mode=import&draft_id={esc(active_id)}' hx-target='#workspace' hx-indicator='#global-spin'>استيراد حملة قائمة</button>"
        f"<button type='button' class='qhr-btn {'qhr-btn-secondary' if active_mode != 'advanced' else ''}' hx-get='/ui/partials/google/csv?mode=advanced&draft_id={esc(active_id)}' hx-target='#workspace' hx-indicator='#global-spin'>المحرر المتقدم</button>"
        f"<a class='qhr-btn qhr-btn-secondary' href='/ui/export/google/builder-csv?draft_id={esc(active_id)}'>تصدير CSV</a>"
        f"<a class='qhr-btn qhr-btn-secondary' href='{esc(GOOGLE_ADS_EDITOR_URL)}' target='_blank' rel='noopener noreferrer'>تحميل Ads Editor ↗</a>"
        "</div>"
    )

    alerts = ""
    if notice:
        alerts += f"<div class='qhr-card' style='margin-block-end:12px;'><span class='qhr-badge qhr-ok'>{esc(notice)}</span></div>"
    if error:
        alerts += f"<div class='qhr-card' style='margin-block-end:12px;'><span class='qhr-badge qhr-warn'>{esc(error)}</span></div>"

    if active_mode == "import":
        inner = _render_import_mode()
    elif active_mode == "advanced":
        inner = _render_advanced_mode(active_id, plan, section, camp_idx, ag_idx, issues)
    else:
        inner = _render_easy_mode(active_id, plan, issues)

    return (
        f"<div class='qhr-hero'><div class='qhr-hero-title'><span class='qhr-hero-logo'>{platform_logo('google_ads', 22)}</span>"
        "<div><h1>استوديو حملات <bdi dir='ltr'>Google Ads</bdi></h1>"
        "<p>إنشاء حملة جديدة أو تعديل حملة قائمة · تصدير <bdi dir='ltr'>Editor CSV</bdi></p></div></div>"
        f"{mode_pills}</div>"
        f"{alerts}"
        f"{_draft_bar_html(vault, active_id, active_mode)}"
        f"{inner}"
    )


def register_google_builder_routes(router: APIRouter, workspace: Path) -> None:
    @router.get("/partials/google/csv", response_class=HTMLResponse)
    def partial_google_builder(
        mode: str = Query(default="easy"),
        draft_id: str = Query(default=""),
        section: str = Query(default="campaigns"),
        camp_idx: int = Query(default=0, ge=0),
        ag_idx: int = Query(default=0, ge=0),
    ) -> HTMLResponse:
        return HTMLResponse(
            render_google_builder_partial(workspace, mode=mode, draft_id=draft_id, section=section, camp_idx=camp_idx, ag_idx=ag_idx)
        )

    @router.post("/actions/google/builder/new-draft", response_class=HTMLResponse)
    def action_builder_new_draft(x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        new_id = f"draft-{uuid.uuid4().hex[:8]}"
        plan = starter_plan()
        vault.save_draft(new_id, plan.title, plan.model_dump_json())
        return HTMLResponse(render_google_builder_partial(workspace, mode="advanced", draft_id=new_id, notice="تم إنشاء مسودة جديدة."))

    @router.post("/actions/google/builder/duplicate-draft", response_class=HTMLResponse)
    def action_builder_duplicate_draft(draft_id: str = Form(...), x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        _, plan = _load_plan(vault, draft_id)
        new_id = f"draft-{uuid.uuid4().hex[:8]}"
        plan.title = f"{plan.title} (نسخة)"
        vault.save_draft(new_id, plan.title, plan.model_dump_json())
        return HTMLResponse(render_google_builder_partial(workspace, mode="advanced", draft_id=new_id, notice="تم نسخ المسودة."))

    @router.post("/actions/google/builder/delete-draft", response_class=HTMLResponse)
    def action_builder_delete_draft(draft_id: str = Form(...), x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        vault.delete_draft(draft_id)
        return HTMLResponse(render_google_builder_partial(workspace, mode="easy", notice="تم حذف المسودة."))

    @router.post("/actions/google/builder/add-entity", response_class=HTMLResponse)
    def action_builder_add_entity(
        draft_id: str = Form(...),
        kind: str = Form("campaign"),
        camp_idx: int = Form(0),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        _, plan = _load_plan(vault, draft_id)
        if kind == "ad_group" and plan.campaigns:
            safe_ci = max(0, min(camp_idx, len(plan.campaigns) - 1))
            plan.campaigns[safe_ci].ad_groups.append(AdGroupSpec(name=f"Ad Group {len(plan.campaigns[safe_ci].ad_groups) + 1:02d}"))
            new_ai = len(plan.campaigns[safe_ci].ad_groups) - 1
            vault.save_draft(draft_id, plan.title, plan.model_dump_json())
            return HTMLResponse(render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, camp_idx=safe_ci, ag_idx=new_ai, notice="تمت إضافة مجموعة إعلانية."))
        plan.campaigns.append(CampaignSpec(name=f"Campaign {len(plan.campaigns) + 1:02d}", ad_groups=[AdGroupSpec(name="Ad Group 01")]))
        new_ci = len(plan.campaigns) - 1
        vault.save_draft(draft_id, plan.title, plan.model_dump_json())
        return HTMLResponse(render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, camp_idx=new_ci, notice="تمت إضافة حملة جديدة."))

    @router.post("/actions/google/builder/remove-entity", response_class=HTMLResponse)
    def action_builder_remove_entity(
        draft_id: str = Form(...),
        kind: str = Form("campaign"),
        camp_idx: int = Form(0),
        ag_idx: int = Form(0),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        _, plan = _load_plan(vault, draft_id)
        if kind == "ad_group":
            new_ai = remove_ad_group_from_campaign(plan, camp_idx, ag_idx)
            vault.save_draft(draft_id, plan.title, plan.model_dump_json())
            return HTMLResponse(render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, camp_idx=camp_idx, ag_idx=new_ai, notice="تم تحديث المجموعات."))
        new_ci = remove_campaign_from_plan(plan, camp_idx)
        vault.save_draft(draft_id, plan.title, plan.model_dump_json())
        return HTMLResponse(render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, camp_idx=new_ci, notice="تم تحديث الحملات."))

    @router.post("/actions/google/builder/generate", response_class=HTMLResponse)
    def action_builder_generate(
        brief: str = Form(...),
        final_url: str = Form("https://alwkala.com"),
        location: str = Form("Egypt"),
        campaign_type: str = Form("Search"),
        language: str = Form("ar"),
        provider: str = Form("auto"),
        analyze_landing: str = Form(""),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        try:
            rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
            resp, plan, _ = generate_campaign_plan_with_ai(
                rt.ai,
                brief=brief,
                final_url=final_url,
                language=language,
                campaign_type=campaign_type,
                location=location,
                provider=provider,
                analyze_landing_page=(analyze_landing == "1"),
            )
            draft_id = f"draft-{uuid.uuid4().hex[:8]}"
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            vault.save_draft(draft_id, plan.title, plan.model_dump_json())
            return HTMLResponse(
                render_google_builder_partial(
                    workspace,
                    mode="easy",
                    draft_id=draft_id,
                    notice=f"تم توليد الحملة بنجاح عبر {resp.provider} ({resp.model}).",
                )
            )
        except Exception as exc:
            return HTMLResponse(render_google_builder_partial(workspace, mode="easy", error=str(exc)))

    @router.post("/actions/google/builder/import", response_class=HTMLResponse)
    async def action_builder_import(
        title: str = Form("حملة مستوردة"),
        raw_text: str = Form(""),
        provider: str = Form("auto"),
        csv_file: UploadFile | None = File(default=None),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        content = raw_text.strip()
        if csv_file is not None and csv_file.filename:
            raw_bytes = await csv_file.read()
            if raw_bytes.strip():
                content = raw_bytes.decode("utf-8", errors="ignore")
        try:
            rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
            resp, plan, _ = import_campaign_plan(rt.ai, content, title=title.strip() or "حملة مستوردة", provider=provider)
            draft_id = f"draft-{uuid.uuid4().hex[:8]}"
            vault = TokenVault(db_path=workspace / "meta_tokens.db")
            vault.save_draft(draft_id, plan.title, plan.model_dump_json())
            via = f"عبر {resp.provider}" if resp else "مباشرةً (Editor CSV)"
            return HTMLResponse(
                render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, notice=f"تم استيراد الحملة {via} وفتحها للتعديل.")
            )
        except Exception as exc:
            return HTMLResponse(render_google_builder_partial(workspace, mode="import", error=str(exc)))

    @router.post("/actions/google/builder/refine", response_class=HTMLResponse)
    def action_builder_refine(
        draft_id: str = Form(...),
        instruction: str = Form(...),
        camp_idx: int = Form(0),
        ag_idx: int = Form(0),
        section: str = Form("campaigns"),
        x_csrf_token: str | None = Header(default=None),
    ) -> HTMLResponse:
        require_csrf(x_csrf_token)
        load_repo_env()
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        _, plan = _load_plan(vault, draft_id)
        try:
            rt = MarketingRuntime(WorkspaceContext(workspace_dir=workspace, mode="read_only"))
            resp, updated, _ = refine_campaign_plan_with_ai(rt.ai, plan, instruction)
            vault.save_draft(draft_id, updated.title, updated.model_dump_json())
            return HTMLResponse(
                render_google_builder_partial(
                    workspace,
                    mode="advanced",
                    draft_id=draft_id,
                    camp_idx=camp_idx,
                    ag_idx=ag_idx,
                    section=section,
                    notice=f"تم تعديل المسودة عبر {resp.provider}.",
                )
            )
        except Exception as exc:
            return HTMLResponse(
                render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, camp_idx=camp_idx, ag_idx=ag_idx, section=section, error=str(exc))
            )

    @router.post("/actions/google/builder/save", response_class=HTMLResponse)
    async def action_builder_save(request: Request, x_csrf_token: str | None = Header(default=None)) -> HTMLResponse:
        require_csrf(x_csrf_token)
        form = dict(await request.form())
        draft_id = str(form.get("draft_id") or "draft-default")
        section = str(form.get("section") or "campaigns")
        camp_idx = int(form.get("camp_idx") or 0)
        ag_idx = int(form.get("ag_idx") or 0)
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        _, plan = _load_plan(vault, draft_id)

        try:
            if section == "json":
                plan = CampaignPlan.model_validate_json(str(form.get("plan_json") or "{}"))
            else:
                if not plan.campaigns:
                    plan.campaigns.append(CampaignSpec(name="Search Campaign 01"))
                safe_ci = max(0, min(camp_idx, len(plan.campaigns) - 1))
                camp = plan.campaigns[safe_ci]
                if not camp.ad_groups:
                    camp.ad_groups.append(AdGroupSpec(name="Ad Group 01"))
                safe_ai = max(0, min(ag_idx, len(camp.ad_groups) - 1))
                ag = camp.ad_groups[safe_ai]
                if not ag.ads:
                    ag.ads.append(ResponsiveSearchAdSpec())
                ad = ag.ads[0]

                if section == "campaigns":
                    camp.name = str(form.get("camp_name") or camp.name).strip()
                    camp.campaign_type = str(form.get("campaign_type") or camp.campaign_type)  # type: ignore[assignment]
                    camp.daily_budget = float(form.get("daily_budget") or camp.daily_budget)
                    camp.bid_strategy = str(form.get("bid_strategy") or camp.bid_strategy)  # type: ignore[assignment]
                    camp.status = str(form.get("status") or "Paused")
                    camp.locations = str(form.get("locations") or camp.locations).strip()
                    camp.languages = str(form.get("languages") or camp.languages).strip()
                elif section == "keywords":
                    ag.name = str(form.get("ag_name") or ag.name).strip()
                    ag.max_cpc = float(form.get("ag_max_cpc") or ag.max_cpc or 1.0)
                    ag.keywords = []
                    for line in str(form.get("keywords_text") or "").splitlines():
                        if not line.strip():
                            continue
                        parts = [p.strip() for p in line.split("|", 1)]
                        mt = parts[1] if len(parts) > 1 and parts[1] in ("Exact", "Phrase", "Broad") else "Phrase"
                        ag.keywords.append(KeywordSpec(text=parts[0], match_type=mt))  # type: ignore[arg-type]
                    camp.negative_keywords = []
                    for line in str(form.get("negatives_text") or "").splitlines():
                        if not line.strip():
                            continue
                        parts = [p.strip() for p in line.split("|", 1)]
                        mt = parts[1] if len(parts) > 1 and parts[1].startswith("Negative") else "Negative Exact"
                        camp.negative_keywords.append(KeywordSpec(text=parts[0], match_type=mt))  # type: ignore[arg-type]
                elif section == "ads":
                    ad.final_url = str(form.get("final_url") or ad.final_url).strip()
                    ad.path1 = str(form.get("path1") or "").strip()
                    ad.path2 = str(form.get("path2") or "").strip()
                    ad.headlines = [h.strip() for h in str(form.get("headlines_text") or "").splitlines() if h.strip()]
                    ad.descriptions = [d.strip() for d in str(form.get("descriptions_text") or "").splitlines() if d.strip()]
                elif section == "assets":
                    camp.sitelinks = []
                    for line in str(form.get("sitelinks_text") or "").splitlines():
                        if not line.strip():
                            continue
                        parts = [p.strip() for p in line.split("|")]
                        camp.sitelinks.append(
                            SitelinkSpec(
                                link_text=parts[0],
                                desc1=parts[1] if len(parts) > 1 else "",
                                desc2=parts[2] if len(parts) > 2 else "",
                                final_url=parts[3] if len(parts) > 3 else ad.final_url,
                            )
                        )
                    camp.callouts = [CalloutSpec(text=c.strip()) for c in str(form.get("callouts_text") or "").splitlines() if c.strip()]
                    vals = [v.strip() for v in str(form.get("snippet_values") or "").split(",") if v.strip()]
                    camp.snippets = [SnippetSpec(header=str(form.get("snippet_header") or "Services").strip(), values=vals)] if vals else []

            vault.save_draft(draft_id, plan.title, plan.model_dump_json())
            return HTMLResponse(
                render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, section=section, camp_idx=camp_idx, ag_idx=ag_idx, notice="تم حفظ المسودة.")
            )
        except Exception as exc:
            return HTMLResponse(
                render_google_builder_partial(workspace, mode="advanced", draft_id=draft_id, section=section, camp_idx=camp_idx, ag_idx=ag_idx, error=str(exc))
            )

    @router.get("/export/google/builder-csv")
    def export_builder_csv(draft_id: str = Query(default="")) -> StreamingResponse:
        vault = TokenVault(db_path=workspace / "meta_tokens.db")
        active_id, plan = _load_plan(vault, draft_id)
        csv_data = compile_editor_csv(plan)
        stream = io.BytesIO(csv_data.encode("utf-8-sig"))
        return StreamingResponse(
            iter([stream.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=google-ads-editor-{active_id}.csv"},
        )
