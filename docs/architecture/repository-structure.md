# Repository Structure

<span class="status-badge status-implemented">IMPLEMENTED</span>

```text
Agent-Marketer/
├── mkdocs.yml                         # MkDocs Material bilingual site config
├── docs/                              # Bilingual EN/AR documentation source
├── config/vertical_preset.yaml        # Configurable countries & B2B categories
├── .agents/
│   ├── plugins/marketer/              # Plugin manifest, hooks & subagent roles
│   └── skills/                        # Domain skills (ads, seo, marketing, scout)
├── tools/                             # CLI pipeline, SEO audit, safety gate & doc-craft
├── web/                               # FastAPI local console
├── tests/test_core.py                 # Automated pytest suite
└── data/examples/                     # Synthetic fixtures (runtime data git-ignored)
```
