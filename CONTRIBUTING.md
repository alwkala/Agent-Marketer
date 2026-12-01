# Contributing to Agent-Marketer

Thank you for contributing to `Agent-Marketer`.

## Quick Local Setup

```bash
git clone https://github.com/alwkala/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
# Linux/macOS: source .venv/bin/activate | Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

## Contribution Rules

1. **Branch Naming:** Use `feature/<topic>`, `fix/<topic>`, `docs/<topic>`, or `chore/<topic>`.
2. **No Sensitive Data or Client Outputs:**
   - Never commit `.env`, API tokens, `?token=` MCP links, `client_secret*.json`, or real client data under `data/`.
   - Use only synthetic sample fixtures under `data/examples/` for tests and demos.
3. **Relative Paths & Reporting Standards:**
   - Keep all links inside Markdown files relative to the repository root (never `file:///` links).
   - Follow [`GEMINI.md`](GEMINI.md) and synchronize `VERSION`, [`CHANGELOG.md`](CHANGELOG.md), [`ROADMAP.md`](ROADMAP.md), and [`status.md`](status.md) for meaningful releases.
4. **Verification:** Ensure CI security and Python checks pass before opening a Pull Request.

## Licensing

By submitting a contribution, you agree that your contributions will be licensed under the repository's dual-license terms ([`LICENSE`](LICENSE) `AGPL-3.0` and [`COMMERCIAL_LICENSE.md`](COMMERCIAL_LICENSE.md)).
