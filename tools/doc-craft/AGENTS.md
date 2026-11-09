# AGENTS.md — doc-craft Governance & Operating Contract

## 1. Operating Rules
- **Code Editor Role Only**: All work is restricted to code and file authoring/editing.
- **Strictly No Browser Preview**: Never attempt to preview or run browser sessions.
- **Strictly No Screenshots**: Visual verification is solely the responsibility of the human user.
- **Feedback Loop**: Conclude code deliverables cleanly and await user testing.

## 2. Core Architectural Invariants
1. **Zero Monoliths**: Keep Word generation (`src/doc_craft/word/`) and Slides generation (`src/doc_craft/slides/`) decoupled through shared design tokens (`src/doc_craft/theme/`).
2. **Deterministic Layouts**: All measurements must use explicit inches (`Inches`) or points (`Pt`), never arbitrary magic numbers.
3. **High-Contrast Aesthetics**: Default designs must adhere to corporate executive visual hierarchy (Executive Navy, Obsidian Dark, or Academic Crimson).
4. **SemVer & Roadmap Consistency**: Follow Semantic Versioning strictly. Implementation + Version + Changelog + Roadmap = One Change Set.
