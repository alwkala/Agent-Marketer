# Monitoring & Verification Gates (DoD)

<span class="status-badge status-implemented">IMPLEMENTED</span>

Per `.agents/plugins/marketer/rules/02-verification-dod.md` and `.github/workflows/ci-security.yml`:
- Every code change runs `pytest -q tests/` and `python -m compileall -q web tools`.
- CI scans all tracked files on every push and PR for secrets, broken links, and unexpected public IPv4 addresses.
