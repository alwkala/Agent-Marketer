# Testing, Linting & CI Verification

<span class="status-badge status-implemented">IMPLEMENTED</span>

## Automated Test Suites (`pytest -q tests/`)

1. **`tests/test_core.py`:** Verifies `web/app.py` SQLite initialization & FastAPI endpoints, `tools/merge_prospects_master.py`, `tools/export_crm.py`, `tools/google_ads/` templates, and `tools/seo_landing_audit.py`.
2. **`tests/test_safety_gate.py`:** Verifies destructive command blocking, inline secret blocking, and SSRF protection.
3. **`tests/test_runtime.py`:** Verifies `MarketingRuntime` workspace isolation, `SkillsRegistry` progressive disclosure (`list_references`, `get_context_pack`), `AuditLogger` secret redaction, `safe_sync_workspace`, `HTTP Sidecar` endpoints, `MCP` dispatcher validation, `doctor`/`onboard`, and structured CLI JSON error envelopes.

## Linting & CI/CD Gates (`.github/workflows/ci-security.yml` & `docs.yml`)

- **Linting:** `ruff check src tests` and `python -m compileall -q src tests web tools`.
- **Hygiene & Governance:** Scans tracked files for secrets, broken relative Markdown links, `file:///` links, unexpected public IPv4 literals, JSON/YAML validity, and `VERSION` synchronization across root governance files.
- **Strict Documentation:** Runs `python -m mkdocs build --strict` in both `ci-security.yml` and `docs.yml`.
