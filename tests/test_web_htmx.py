"""Integration tests for modular FastAPI + HTMX dashboard, zero-waste rate-limit guard, reports security, and CSRF."""

from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient


def test_fastapi_and_htmx_ui_routes(monkeypatch) -> None:
    import importlib
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "test-key")
    import web.app as web_app
    importlib.reload(web_app)
    app = web_app.app

    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/static/vendor/htmx.min.js").status_code == 200
    assert client.get("/static/dashboard.css").status_code == 200
    assert client.get("/static/logos/meta.svg").status_code == 200
    assert client.get("/static/logos/google-ads-icon.svg").status_code == 200
    assert client.get("/static/logos/google-ads.svg").status_code == 200

    for path in (
        "/ui",
        "/ui/partials/overview",
        "/ui/partials/vault",
        "/ui/partials/campaigns",
        "/ui/partials/reports",
        "/ui/partials/prospects",
        "/ui/partials/seo",
        "/ui/partials/system",
    ):
        res = client.get(path)
        assert res.status_code == 200, f"Failed on {path}"
    assert "تعذر تحميل العملاء" not in client.get("/ui/partials/prospects").text

    status_res = client.get("/auth/meta/status")
    assert status_res.status_code == 200
    assert "accounts" in status_res.json()


def test_campaigns_zero_auto_fetch_and_csrf_guard(monkeypatch) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "test-key")
    from web.app import app
    from web.htmx.common import UI_CSRF_TOKEN

    client = TestClient(app)
    with patch("web.htmx.campaigns.MetaGraphClient.get_campaigns_with_insights") as mock_camps:
        res_idle = client.get("/ui/partials/campaigns")
        assert res_idle.status_code == 200
        mock_camps.assert_not_called()

        mock_camps.return_value = [{"id": "123", "name": "Test Camp", "effective_status": "PAUSED", "daily_budget": 250.0}]
        res_run = client.get("/ui/partials/campaigns?account_id=act_1&run=1")
        assert res_run.status_code == 200
        mock_camps.assert_called_once()

    bad_post = client.post(
        "/ui/actions/status",
        data={"account_id": "act_1", "entity_id": "123", "status": "PAUSED", "kind": "campaign"},
    )
    assert bad_post.status_code == 403

    with patch("web.htmx.campaigns.MetaGraphClient.set_entity_status", return_value={"success": True}), patch(
        "web.htmx.campaigns.MetaGraphClient.get_campaigns_with_insights",
        return_value=[{"id": "123", "name": "Test Camp", "effective_status": "PAUSED", "daily_budget": 250.0}],
    ):
        ok_post = client.post(
            "/ui/actions/status",
            headers={"X-CSRF-Token": UI_CSRF_TOKEN},
            data={"account_id": "act_1", "entity_id": "123", "status": "PAUSED", "kind": "campaign"},
        )
        assert ok_post.status_code == 200
        assert "Test Camp" in ok_post.text


def test_reports_path_traversal_blocked(monkeypatch) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    from web.app import app

    client = TestClient(app)
    assert client.get("/ui/reports/view?path=../../.env").status_code == 403
    assert client.get("/ui/reports/download?path=../../.env").status_code == 403


def test_htmx_ui_token_guard(monkeypatch) -> None:
    monkeypatch.setenv("AGENT_MARKETER_UI_TOKEN", "secret-ui-tok")
    from web.app import app

    client = TestClient(app)
    assert client.get("/ui").status_code == 401
    assert client.get("/ui", headers={"Authorization": "Bearer secret-ui-tok"}).status_code == 200
    assert client.get("/ui?token=secret-ui-tok").status_code == 200


def test_google_ads_htmx_routes_zero_auto_fetch_and_csv_csrf(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("META_VAULT_KEY", "a" * 43 + "=")
    from agent_marketer.integrations.meta_token_vault import TokenVault
    from fastapi import FastAPI
    from web.htmx.common import UI_CSRF_TOKEN
    from web.htmx_routes import create_htmx_router

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    client = TestClient(app)

    for path in (
        "/ui/partials/google/accounts",
        "/ui/partials/google/campaigns",
        "/ui/partials/google/keywords",
        "/ui/partials/google/csv",
    ):
        assert client.get(path).status_code == 200, f"Failed on {path}"

    # Connect route requires CSRF
    assert client.post("/ui/actions/google/connect", data={"customer_id": "344-566-7890"}).status_code == 403
    ok_conn = client.post(
        "/ui/actions/google/connect",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"customer_id": "344-566-7890", "client_slug": "Alnozom Google"},
    )
    assert ok_conn.status_code == 200
    assert "3445667890" in ok_conn.text

    # Zero auto-fetch when run != 1
    with patch("web.htmx.google_ads.GoogleAdsClient.get_campaigns") as mock_g_camps:
        assert client.get("/ui/partials/google/campaigns?customer_id=3445667890").status_code == 200
        mock_g_camps.assert_not_called()

        mock_g_camps.return_value = [{"id": "77", "name": "Search Lead", "status": "ENABLED", "channel": "SEARCH", "spend": 50.0, "clicks": 40, "ctr": 3.5, "conversions": 4}]
        run_res = client.get("/ui/partials/google/campaigns?customer_id=3445667890&run=1")
        assert run_res.status_code == 200
        assert "Search Lead" in run_res.text
        mock_g_camps.assert_called_once()

    with patch("web.htmx.google_ads.GoogleAdsClient.get_search_term_waste") as mock_waste:
        assert client.get("/ui/partials/google/keywords?customer_id=3445667890").status_code == 200
        mock_waste.assert_not_called()

    # Dual-Mode Google Ads CSV Studio (Easy Mode, Advanced Mode, Generate & Save CSRF, Export)
    assert client.get("/ui/partials/google/csv?mode=easy").status_code == 200
    assert client.get("/ui/partials/google/csv?mode=advanced&section=ads").status_code == 200
    assert client.post("/ui/actions/google/builder/generate", data={"brief": "test"}).status_code == 403
    assert client.post("/ui/actions/google/builder/save", data={"draft_id": "d1", "section": "campaigns"}).status_code == 403

    from agent_marketer.ai import AIResponse
    from agent_marketer.modules.google_ads_builder import AdGroupSpec, CampaignPlan, CampaignSpec, ResponsiveSearchAdSpec

    fake_plan = CampaignPlan(
        title="AI Studio Plan",
        campaigns=[
            CampaignSpec(
                name="Studio Camp",
                ad_groups=[
                    AdGroupSpec(
                        name="Studio AG",
                        ads=[
                            ResponsiveSearchAdSpec(
                                headlines=["عنوان أول", "عنوان ثاني", "عنوان ثالث"],
                                descriptions=["وصف أول صالح للنشر.", "وصف ثاني صالح للنشر."],
                                final_url="https://alwkala.com",
                            )
                        ],
                    )
                ],
            )
        ],
    )
    with patch("web.htmx.google_builder.generate_campaign_plan_with_ai", return_value=(AIResponse(content="{}", provider="gemini", model="gemini-2.5-flash"), fake_plan, [])):
        gen_res = client.post(
            "/ui/actions/google/builder/generate",
            headers={"X-CSRF-Token": UI_CSRF_TOKEN},
            data={"brief": "حملة بحث تسويق"},
        )
        assert gen_res.status_code == 200
        assert "AI Studio Plan" in gen_res.text

    save_res = client.post(
        "/ui/actions/google/builder/save",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"draft_id": "draft-default", "section": "campaigns", "camp_name": "Edited Camp", "daily_budget": "200", "status": "Paused"},
    )
    assert save_res.status_code == 200
    assert "Edited Camp" in save_res.text

    exp = client.get("/ui/export/google/builder-csv?draft_id=draft-default")
    assert exp.status_code == 200
    assert "Edited Camp" in exp.text
    assert "Headline 1" in exp.text

    # Multi-draft, add-entity, SERP Preview, CSV Preview, and AI Settings test
    new_d = client.post("/ui/actions/google/builder/new-draft", headers={"X-CSRF-Token": UI_CSRF_TOKEN})
    assert new_d.status_code == 200
    add_c = client.post(
        "/ui/actions/google/builder/add-entity",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"draft_id": "draft-default", "kind": "campaign", "camp_idx": "0"},
    )
    assert add_c.status_code == 200
    assert "Campaign 02" in add_c.text

    ads_sec = client.get("/ui/partials/google/csv?mode=advanced&draft_id=draft-default&section=ads")
    assert "SERP Preview" in ads_sec.text
    prev_sec = client.get("/ui/partials/google/csv?mode=advanced&draft_id=draft-default&section=preview")
    assert "Google Ads Editor CSV" in prev_sec.text

    # Import existing campaign mode + AI refine route
    assert client.get("/ui/partials/google/csv?mode=import").status_code == 200
    assert client.post("/ui/actions/google/builder/import", data={"raw_text": "x"}).status_code == 403
    imp_res = client.post(
        "/ui/actions/google/builder/import",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"title": "Imported Co", "raw_text": exp.text},
    )
    assert imp_res.status_code == 200
    assert "Edited Camp" in imp_res.text

    assert client.post("/ui/actions/google/builder/refine", data={"draft_id": "draft-default", "instruction": "x"}).status_code == 403
    with patch("web.htmx.google_builder.refine_campaign_plan_with_ai", return_value=(AIResponse(content="{}", provider="gemini", model="gemini-2.5-flash"), fake_plan, [])):
        ref_res = client.post(
            "/ui/actions/google/builder/refine",
            headers={"X-CSRF-Token": UI_CSRF_TOKEN},
            data={"draft_id": "draft-default", "instruction": "حسّن العناوين"},
        )
        assert ref_res.status_code == 200
        assert "تم تعديل المسودة" in ref_res.text

    rm_res = client.post(
        "/ui/actions/google/builder/remove-entity",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"draft_id": "draft-default", "kind": "campaign", "camp_idx": "1"},
    )
    assert rm_res.status_code == 200

    neg_exp = client.get("/ui/export/google/negative-keywords?customer_id=3445667890")
    assert neg_exp.status_code == 200
    assert "Criterion Type" in neg_exp.text

    # Meta accounts filter keeps google_ads out
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    assert any(r["account_id"] == "3445667890" for r in vault.list_status(platform="google_ads"))
    assert "3445667890" not in client.get("/ui/partials/vault").text


def test_settings_ui_csrf_and_no_secret_leak(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "b" * 43 + "=")
    from agent_marketer.integrations.meta_token_vault import TokenVault
    from fastapi import FastAPI
    from web.htmx.common import UI_CSRF_TOKEN
    from web.htmx_routes import create_htmx_router

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    client = TestClient(app)

    init_res = client.get("/ui/partials/system")
    assert init_res.status_code == 200
    assert "إعدادات النظام والقنوات" in init_res.text
    assert client.get("/ui/partials/system?tab=meta").status_code == 200
    assert client.get("/ui/partials/system?tab=runtime").status_code == 200
    doc_res = client.get("/ui/partials/system?tab=doctor")
    assert doc_res.status_code == 200
    assert "ready_for_core" in doc_res.text

    # CSRF guard on settings POST
    assert client.post("/ui/actions/settings/google", data={"GOOGLE_ADS_DEVELOPER_TOKEN": "dev_secret_9876"}).status_code == 403

    save_res = client.post(
        "/ui/actions/settings/google",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"GOOGLE_ADS_DEVELOPER_TOKEN": "dev_secret_9876", "GOOGLE_ADS_LOGIN_CUSTOMER_ID": "111-222-3333"},
    )
    assert save_res.status_code == 200
    assert "••••9876" in save_res.text
    assert "111-222-3333" in save_res.text
    assert "dev_secret_9876" not in save_res.text

    # Blank secret input on subsequent save preserves stored encrypted secret.
    save_res_2 = client.post(
        "/ui/actions/settings/google",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"GOOGLE_ADS_DEVELOPER_TOKEN": "", "GOOGLE_ADS_LOGIN_CUSTOMER_ID": "444-555-6666"},
    )
    assert save_res_2.status_code == 200
    assert "444-555-6666" in save_res_2.text
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    assert vault.get_setting("GOOGLE_ADS_DEVELOPER_TOKEN") == "dev_secret_9876"

    with patch("web.htmx.settings.GoogleAdsClient.test_connection", return_value={"ok": True, "count": 2}):
        test_res = client.post("/ui/actions/settings/google-test", headers={"X-CSRF-Token": UI_CSRF_TOKEN})
        assert test_res.status_code == 200
        assert "متصل بنجاح" in test_res.text

    rt_res = client.post(
        "/ui/actions/settings/runtime",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"GEMINI_API_KEY": "gem-xyz-5555"},
    )
    assert rt_res.status_code == 200
    assert "••••5555" in rt_res.text
    assert "gem-xyz-5555" not in rt_res.text


def test_google_oauth_flow_and_vault_persistence(monkeypatch, tmp_path) -> None:
    import json
    import urllib.parse
    from unittest.mock import MagicMock

    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "c" * 43 + "=")
    from agent_marketer.integrations.google_oauth_routes import create_google_oauth_router
    from agent_marketer.integrations.meta_token_vault import TokenVault
    from fastapi import FastAPI

    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.set_setting("GOOGLE_ADS_CLIENT_ID", "g-cid-1", category="google_ads", is_secret=False)
    vault.set_setting("GOOGLE_ADS_CLIENT_SECRET", "g-csec-1", category="google_ads", is_secret=True)

    app = FastAPI()
    app.include_router(create_google_oauth_router(vault=vault))
    client = TestClient(app)

    status = client.get("/auth/google/status")
    assert status.status_code == 200
    assert status.json()["has_client_id"] is True
    assert status.json()["has_refresh_token"] is False

    login_res = client.get("/auth/google/login", follow_redirects=False)
    assert login_res.status_code in (302, 307)
    loc = login_res.headers["location"]
    assert "accounts.google.com/o/oauth2/v2/auth" in loc
    state = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query)["state"][0]

    fake_resp = MagicMock()
    fake_resp.__enter__.return_value = fake_resp
    fake_resp.read.return_value = json.dumps(
        {"access_token": "ga-access-1", "refresh_token": "ga-refresh-1", "expires_in": 3600}
    ).encode("utf-8")

    with patch("urllib.request.urlopen", return_value=fake_resp):
        cb_res = client.get(f"/auth/google/callback?code=auth-code-1&state={state}")
    assert cb_res.status_code == 200
    assert "تم ربط Google Ads بنجاح" in cb_res.text
    assert vault.get_setting("GOOGLE_ADS_REFRESH_TOKEN") == "ga-refresh-1"
    assert vault.get_setting("GOOGLE_ADS_OAUTH_ACCESS_TOKEN") == "ga-access-1"


def test_google_oauth_bridge_state_sync_and_white_label(monkeypatch, tmp_path) -> None:
    import base64
    import json
    import urllib.parse

    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "d" * 43 + "=")
    from agent_marketer.integrations.google_oauth_routes import create_google_oauth_router
    from agent_marketer.integrations.meta_token_vault import TokenVault
    from fastapi import FastAPI
    from web.htmx.common import UI_CSRF_TOKEN
    from web.htmx_routes import create_htmx_router

    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.set_setting("GOOGLE_ADS_CLIENT_ID", "g-cid-2", category="google_ads", is_secret=False)
    vault.set_setting("GOOGLE_ADS_CLIENT_SECRET", "g-csec-2", category="google_ads", is_secret=True)
    vault.set_setting("OAUTH_BRIDGE_BASE_URL", "https://agency-x.com", category="runtime", is_secret=False)
    vault.set_setting("AGENCY_NAME", "Agency X", category="runtime", is_secret=False)

    app = FastAPI()
    app.include_router(create_google_oauth_router(vault=vault))
    app.include_router(create_htmx_router(tmp_path))
    client = TestClient(app)

    ui_html = client.get("/ui").text
    assert "<strong>Agency X</strong>" in ui_html

    login_res = client.get("/auth/google/login", follow_redirects=False)
    assert login_res.status_code in (302, 307)
    qs = urllib.parse.parse_qs(urllib.parse.urlparse(login_res.headers["location"]).query)
    assert qs["redirect_uri"][0] == "https://agency-x.com/auth/google/callback"
    padded = qs["state"][0] + "=" * (-len(qs["state"][0]) % 4)
    decoded_state = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    assert "cb" in decoded_state

    assert client.post("/ui/actions/google/sync").status_code == 403
    with patch("web.htmx.google_ads.GoogleAdsClient.sync_accessible_accounts", return_value=[{"account_id": "4576716294"}]):
        sync_res = client.post("/ui/actions/google/sync", headers={"X-CSRF-Token": UI_CSRF_TOKEN})
        assert sync_res.status_code == 200
        assert "تمت مزامنة 1" in sync_res.text


def test_enriched_metrics_sorting_and_col_presets(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "e" * 43 + "=")
    from fastapi import FastAPI
    from agent_marketer.integrations.meta_token_vault import TokenVault
    from web.htmx_routes import create_htmx_router

    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.store_token("act_1", "tok-1", provider_type="user_token", client_slug="Alpha Store", platform="meta")
    vault.store_token("act_2", "tok-2", provider_type="user_token", client_slug="Beta Clinic", platform="meta")
    vault.save_sweep_cache(
        "last_7d",
        [
            {"account_id": "act_1", "name": "Alpha Store", "spend": 100.0, "results": 5, "cost_per_result": 20.0, "cpc": 1.0, "cpm": 10.0, "ctr": 2.0, "frequency": 1.4},
            {"account_id": "act_2", "name": "Beta Clinic", "spend": 300.0, "results": 30, "cost_per_result": 10.0, "cpc": 0.5, "cpm": 8.0, "ctr": 3.1, "frequency": 1.8},
        ],
        platform="meta",
    )

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    client = TestClient(app)

    # Vault: sort by results desc (Beta Clinic first), search filter q=Alpha, and cols=cost
    res_vault = client.get("/ui/partials/vault?sort_by=results&sort_dir=desc&cols=perf")
    assert res_vault.status_code == 200
    assert res_vault.text.index("Beta Clinic") < res_vault.text.index("Alpha Store")
    assert "<th>النتائج</th>" in res_vault.text

    res_vault_q = client.get("/ui/partials/vault?q=Alpha&cols=cost")
    assert res_vault_q.status_code == 200
    assert "Alpha Store" in res_vault_q.text
    assert "Beta Clinic" not in res_vault_q.text
    assert "CPC" in res_vault_q.text

    # Meta campaigns: sorting + cols preset
    sample_camps = [
        {"id": "c1", "name": "Search A", "effective_status": "ACTIVE", "daily_budget": 100.0, "spend": 80.0, "results": 4, "cost_per_result": 20.0, "cpc": 0.8, "cpm": 12.0, "ctr": 1.9},
        {"id": "c2", "name": "Retarget B", "effective_status": "ACTIVE", "daily_budget": 150.0, "spend": 120.0, "results": 24, "cost_per_result": 5.0, "cpc": 0.4, "cpm": 9.0, "ctr": 3.4},
    ]
    with patch("web.htmx.campaigns.MetaGraphClient.get_campaigns_with_insights", return_value=sample_camps):
        res_camp = client.get("/ui/partials/campaigns?account_id=act_1&run=1&sort_by=results&sort_dir=asc&cols=cost")
        assert res_camp.status_code == 200
        assert res_camp.text.index("Search A") < res_camp.text.index("Retarget B")
        assert "تكلفة النتيجة" in res_camp.text

    # Google campaigns: sorting + cols preset
    sample_gcamps = [
        {"id": "g1", "name": "Brand Exact", "status": "ENABLED", "channel_type": "SEARCH", "spend": 200.0, "results": 40, "cost_per_result": 5.0, "cpc": 0.5, "cpm": 15.0, "ctr": 4.0},
        {"id": "g2", "name": "Generic Broad", "status": "ENABLED", "channel_type": "SEARCH", "spend": 150.0, "results": 5, "cost_per_result": 30.0, "cpc": 1.5, "cpm": 22.0, "ctr": 1.2},
    ]
    with patch("web.htmx.google_ads.GoogleAdsClient.get_campaigns", return_value=sample_gcamps):
        res_gcamp = client.get("/ui/partials/google/campaigns?customer_id=3445667890&run=1&sort_by=cost_per_result&sort_dir=asc&cols=perf")
        assert res_gcamp.status_code == 200
        assert res_gcamp.text.index("Brand Exact") < res_gcamp.text.index("Generic Broad")
        assert "النتائج" in res_gcamp.text


def test_clean_settings_tabs_branding_and_editor_links(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "g" * 43 + "=")
    from fastapi import FastAPI
    from agent_marketer.core.settings_registry import GOOGLE_ADS_EDITOR_URL
    from web.htmx.common import UI_CSRF_TOKEN
    from web.htmx_routes import create_htmx_router, render_dashboard_page

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    client = TestClient(app)

    for tab in ("general", "ai", "integrations", "google", "meta", "doctor", "runtime"):
        r = client.get(f"/ui/partials/system?tab={tab}")
        assert r.status_code == 200, f"Failed settings tab={tab}"

    # Google Ads Editor download link appears in Google settings, CSV Studio, and Google Accounts
    assert GOOGLE_ADS_EDITOR_URL in client.get("/ui/partials/system?tab=google").text
    assert GOOGLE_ADS_EDITOR_URL in client.get("/ui/partials/google/csv").text
    assert GOOGLE_ADS_EDITOR_URL in client.get("/ui/partials/google/accounts").text

    # Save General branding + theme and verify shell hydration
    gen_res = client.post(
        "/ui/actions/settings/general",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"APP_NAME": "Alwkala Studio", "AGENCY_NAME": "Alwkala Pro", "APP_ACCENT_COLOR": "#059669"},
    )
    assert gen_res.status_code == 200
    assert "الإعدادات العامة" in gen_res.text

    shell_html = render_dashboard_page(tmp_path)
    assert "Alwkala Studio" in shell_html
    assert "Alwkala Pro" in shell_html
    assert "#059669" in shell_html

    # Save Integrations key & verify masked without leaking raw secret
    int_res = client.post(
        "/ui/actions/settings/integrations",
        headers={"X-CSRF-Token": UI_CSRF_TOKEN},
        data={"TAVILY_API_KEY": "tvly-secret-4321"},
    )
    assert int_res.status_code == 200
    assert "••••4321" in int_res.text
    assert "tvly-secret-4321" not in int_res.text


def test_meta_telemetry_strip_abo_adsets_and_probe_fallback(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("AGENT_MARKETER_UI_TOKEN", raising=False)
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "h" * 43 + "=")
    from fastapi import FastAPI
    from agent_marketer.integrations.meta_token_vault import TokenVault
    from web.htmx_routes import create_htmx_router

    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.store_token("act_1693", "tok-1", provider_type="user_token", client_slug="PapaGendo_Fawry", platform="meta")
    vault.save_sweep_cache(
        "last_7d",
        [
            {
                "account_id": "act_1693",
                "name": "PapaGendo_Fawry",
                "currency": "EGP",
                "balance": 2113.4,
                "funding_display": "Available funds (2,113.40 EGP)",
                "account_status_label": "نشط",
                "account_status_tone": "ok",
                "spend": 777.7,
                "reach": 10092,
                "results": 75,
                "result_label": "محادثات رسائل",
                "cost_per_result": 10.37,
            }
        ],
        platform="meta",
    )

    app = FastAPI()
    app.include_router(create_htmx_router(tmp_path))
    client = TestClient(app)

    sample_camps = [
        {
            "id": "c_msg",
            "name": "PG_DonutCoffee_Messages",
            "effective_status": "PAUSED",
            "objective": "OUTCOME_ENGAGEMENT",
            "optimization_goal": "CONVERSATIONS",
            "budget_mode": "ABO",
            "adset_count": 1,
            "abo_daily_budget": 250.0,
            "daily_budget": None,
            "spend": 777.7,
            "reach": 10092,
            "results": 75,
            "result_label": "محادثات رسائل",
            "cost_per_result": 10.37,
            "cpc": 0.8,
            "cpm": 35.71,
            "ctr": 4.49,
            "frequency": 2.16,
        }
    ]

    # Fault-isolated probe: even if live probe raises, campaigns & cached telemetry still render!
    with patch("web.htmx.campaigns.MetaGraphClient.probe", side_effect=RuntimeError("probe timeout")), \
         patch("web.htmx.campaigns.MetaGraphClient.get_campaigns_with_insights", return_value=sample_camps):
        res = client.get("/ui/partials/campaigns?account_id=act_1693&run=1")
        assert res.status_code == 200
        assert "2,113.40 EGP" in res.text
        assert "777.7 EGP" in res.text
        assert "محادثات رسائل" in res.text
        assert "ABO" in res.text
        assert "10092" in res.text

    # Ad sets drill-down endpoint
    sample_adsets = [
        {
            "id": "s1",
            "name": "Damietta Messages",
            "effective_status": "ACTIVE",
            "optimization_goal": "CONVERSATIONS",
            "daily_budget": 250.0,
            "spend": 777.7,
            "reach": 10092,
            "results": 75,
            "result_label": "محادثات رسائل",
            "cost_per_result": 10.37,
            "cpc": 0.8,
            "ctr": 4.49,
            "frequency": 2.16,
        }
    ]
    with patch("web.htmx.campaigns.MetaGraphClient.get_adsets_with_insights", return_value=sample_adsets):
        adset_res = client.get("/ui/partials/adsets?account_id=act_1693&campaign_id=c_msg")
        assert adset_res.status_code == 200
        assert "Damietta Messages" in adset_res.text
        assert "CONVERSATIONS" in adset_res.text

    # Account probe telemetry card
    probe_payload = {
        "name": "PapaGendo_Fawry",
        "currency": "EGP",
        "account_status_label": "نشط",
        "account_status_tone": "ok",
        "disable_reason_label": "",
        "balance_major": 2113.4,
        "amount_spent_major": 1500.0,
        "spend_cap_major": 0.0,
        "remaining_cap": None,
        "funding_display": "Available funds (2,113.40 EGP)",
        "timezone_name": "Africa/Cairo",
    }
    with patch("web.htmx.accounts.MetaGraphClient.probe", return_value=probe_payload):
        p_res = client.get("/ui/partials/account-probe?account_id=act_1693")
        assert p_res.status_code == 200
        assert "2,113.40 EGP" in p_res.text
        assert "بلا سقف" in p_res.text
        assert "Africa/Cairo" in p_res.text







