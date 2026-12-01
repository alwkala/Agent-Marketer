# Rule 02: Verification Gate & Definition of Done (DoD)

No agent may mark an audit, campaign build, pipeline run, or code edit complete without running and reporting the matching verification check (`exit code 0`):

| Action Type | Mandatory Verification Gate | Command / Check |
| :--- | :--- | :--- |
| **Landing Page / SEO Preflight** | HTML metadata, canonical & JSON-LD syntax check | `python tools/seo_landing_audit.py --url/--file ...` |
| **Google Ads Editor CSV Export** | Character-cap & bid-policy validator | Verify Headlines `<= 30`, Descriptions `<= 90`, `PAUSED`, `EU political ads = No` |
| **Code / WebUI / Pipeline Edit** | Unit & hygiene test suite | `pytest -q tests/` and `python -m compileall -q web tools` |
| **MCP Write (`google-ads-mcp` / `pipeboard`)** | Two-step Propose -> Confirm checksum / explicit approval | `validate_only=True` diff or `PAUSED` draft confirmation |
| **Git Staging / Push** | Secret, broken link & IP hygiene verification | `git check-ignore` on local artifacts + CI checks |
