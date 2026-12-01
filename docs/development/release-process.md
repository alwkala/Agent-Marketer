# Release Process & Optional GitHub Wiki Sync

<span class="status-badge status-implemented">IMPLEMENTED</span>
<span class="status-badge status-manual">MANUAL WORKFLOW (Optional Wiki Sync)</span>

## Versioned Releases
For functional/code releases, update `VERSION`, `CHANGELOG.md`, `ROADMAP.md`, and `status.md` together using strict SemVer (`MAJOR.MINOR.PATCH`). Documentation-only additions update `CHANGELOG.md` and `status.md` without incrementing `VERSION`.

## Optional GitHub Wiki Synchronization
GitHub Pages (`.github/workflows/docs.yml`) automatically deploys `docs/` cleanly. If you also want to mirror documentation into the **GitHub Wiki** (`https://github.com/alwkala/Agent-Marketer.wiki.git`), run this explicit manual workflow locally (never automated blindly):

```bash
# 1. Initialize Wiki once in GitHub UI (Wiki tab -> Create the first page)
git clone https://github.com/alwkala/Agent-Marketer.wiki.git ../Agent-Marketer.wiki
# 2. Copy or generate desired Markdown pages (e.g., Home.md from docs/index.md)
cp docs/index.md ../Agent-Marketer.wiki/Home.md
# 3. Review diff and push manually
cd ../Agent-Marketer.wiki && git status && git commit -am "docs: sync wiki" && git push
```
