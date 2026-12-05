"""Programmatic discovery, progressive loading, and intent routing for .agents/skills."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from agent_marketer.core.context import WorkspaceContext
from agent_marketer.core.safety import SafetyViolationError

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
_TABLE_ROW_RE = re.compile(r"^\|\s*\*\*([^*]+)\*\*[^|]*\|\s*`([^`]+)`\s*\|\s*([^|]+)\|")

# Maps skill slugs to deterministic runtime actions exposed by MarketingRuntime.
SKILL_RUNTIME_CAPABILITIES: dict[str, dict[str, Any]] = {
    "tidyfactor-seo": {
        "safety_tier": "read_only",
        "runtime_actions": ["seo.audit_url", "seo.audit_html"],
    },
    "prospect-pipeline": {
        "safety_tier": "read_only",
        "runtime_actions": ["prospects.query", "prospects.export_csv"],
    },
    "prospect-list-builder": {
        "safety_tier": "external",
        "runtime_actions": ["prospects.query", "prospects.export_csv"],
    },
    "market-research": {
        "safety_tier": "external",
        "runtime_actions": ["reports.render_qahera_html"],
    },
    "google-ads-performance": {
        "safety_tier": "approval_gated",
        "runtime_actions": ["seo.audit_url", "reports.render_qahera_html", "safety.validate_command"],
    },
    "meta-ads-performance": {
        "safety_tier": "approval_gated",
        "runtime_actions": ["seo.audit_url", "reports.render_qahera_html", "safety.validate_command"],
    },
    "tidyfactor-marketing": {
        "safety_tier": "read_only",
        "runtime_actions": ["reports.render_qahera_html"],
    },
    "agency-ops": {
        "safety_tier": "approval_gated",
        "runtime_actions": ["seo.audit_url", "prospects.query", "reports.render_qahera_html"],
    },
}


@dataclass(slots=True)
class SkillDescriptor:
    slug: str
    name: str
    description: str
    safety_tier: str
    skill_path: Path
    commands: list[dict[str, str]] = field(default_factory=list)
    runtime_actions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "name": self.name,
            "description": self.description,
            "safety_tier": self.safety_tier,
            "commands": self.commands,
            "runtime_actions": self.runtime_actions,
        }


def _parse_skill_file(slug: str, skill_file: Path) -> SkillDescriptor:
    raw = skill_file.read_text(encoding="utf-8", errors="replace")
    meta: dict[str, Any] = {}
    body = raw
    match = _FRONTMATTER_RE.match(raw)
    if match:
        try:
            parsed = yaml.safe_load(match.group(1))
            if isinstance(parsed, dict):
                meta = parsed
        except yaml.YAMLError:
            meta = {}
        body = match.group(2)

    commands: list[dict[str, str]] = []
    for line in body.splitlines():
        row_match = _TABLE_ROW_RE.match(line.strip())
        if row_match:
            commands.append(
                {
                    "intent": row_match.group(1).strip(),
                    "command_file": row_match.group(2).strip(),
                    "loads": row_match.group(3).strip().strip("`"),
                }
            )

    defaults = SKILL_RUNTIME_CAPABILITIES.get(slug, {"safety_tier": "read_only", "runtime_actions": []})
    return SkillDescriptor(
        slug=slug,
        name=str(meta.get("name") or slug),
        description=str(meta.get("description") or "").strip(),
        safety_tier=str(meta.get("safety_tier") or defaults["safety_tier"]),
        skill_path=skill_file,
        commands=commands,
        runtime_actions=list(meta.get("runtime_actions") or defaults["runtime_actions"]),
    )


class SkillsRegistry:
    """Discovers and loads .agents/skills progressively with path traversal containment."""

    def __init__(self, context: WorkspaceContext) -> None:
        self.context = context

    def _skills_root(self) -> Path | None:
        return self.context.resolve_skills_dir()

    def list_skills(self) -> list[dict[str, Any]]:
        root = self._skills_root()
        if root is None or not root.is_dir():
            return []
        items: list[dict[str, Any]] = []
        for entry in sorted(root.iterdir()):
            skill_file = entry / "SKILL.md"
            if entry.is_dir() and skill_file.is_file():
                items.append(_parse_skill_file(entry.name, skill_file).to_dict())
        return items

    def get_skill(self, slug: str) -> dict[str, Any]:
        root = self._skills_root()
        if root is None:
            raise FileNotFoundError("No .agents/skills directory resolved in workspace.")
        skill_dir = (root / slug).resolve()
        if not skill_dir.is_relative_to(root.resolve()) or not (skill_dir / "SKILL.md").is_file():
            raise FileNotFoundError(f"Unknown or invalid skill: {slug!r}")
        desc = _parse_skill_file(slug, skill_dir / "SKILL.md")
        data = desc.to_dict()
        data["content"] = (skill_dir / "SKILL.md").read_text(encoding="utf-8", errors="replace")
        return data

    def load_reference(self, slug: str, rel_path: str) -> str:
        """Loads a bounded markdown reference inside a skill directory safely."""
        root = self._skills_root()
        if root is None:
            raise FileNotFoundError("No .agents/skills directory resolved in workspace.")
        skill_dir = (root / slug).resolve()
        if not skill_dir.is_relative_to(root.resolve()) or not skill_dir.is_dir():
            raise FileNotFoundError(f"Unknown skill: {slug!r}")
        target = (skill_dir / rel_path).resolve()
        if not target.is_relative_to(skill_dir):
            raise SafetyViolationError(f"Skill reference traversal blocked: {rel_path!r}")
        if not target.is_file():
            raise FileNotFoundError(f"Skill reference not found: {slug}/{rel_path}")
        return target.read_text(encoding="utf-8", errors="replace")

    def list_references(self, slug: str) -> list[str]:
        """List relative reference files inside a skill directory without reading their bodies."""
        root = self._skills_root()
        if root is None:
            raise FileNotFoundError("No .agents/skills directory resolved in workspace.")
        skill_dir = (root / slug).resolve()
        if not skill_dir.is_relative_to(root.resolve()) or not skill_dir.is_dir():
            raise FileNotFoundError(f"Unknown skill: {slug!r}")
        refs_dir = skill_dir / "references"
        if not refs_dir.is_dir():
            return []
        return sorted(
            p.relative_to(skill_dir).as_posix()
            for p in refs_dir.rglob("*.md")
            if p.is_file()
        )

    def get_context_pack(self, slug: str, *, include_content: bool = False) -> dict[str, Any]:
        """Return a progressive-disclosure metadata pack for a skill, deferring heavy bodies by default."""
        root = self._skills_root()
        if root is None:
            raise FileNotFoundError("No .agents/skills directory resolved in workspace.")
        skill_dir = (root / slug).resolve()
        skill_file = skill_dir / "SKILL.md"
        if not skill_dir.is_relative_to(root.resolve()) or not skill_file.is_file():
            raise FileNotFoundError(f"Unknown or invalid skill: {slug!r}")
        pack = _parse_skill_file(slug, skill_file).to_dict()
        pack["references"] = self.list_references(slug)
        if include_content:
            pack["content"] = skill_file.read_text(encoding="utf-8", errors="replace")
        return pack

    def resolve_intent(self, query: str) -> dict[str, Any]:
        """Matches a free-text intent against skill descriptions and dispatcher commands."""
        q_tokens = {tok for tok in re.split(r"[^a-z0-9\u0600-\u06ff]+", query.lower()) if len(tok) > 1}
        scored: list[tuple[int, dict[str, Any]]] = []
        for skill in self.list_skills():
            haystack = " ".join(
                [
                    skill["slug"],
                    skill["name"],
                    skill["description"],
                    " ".join(c["intent"] for c in skill["commands"]),
                ]
            ).lower()
            score = sum(2 if tok in skill["slug"] or tok in skill["name"] else 1 for tok in q_tokens if tok in haystack)
            if score > 0:
                scored.append((score, skill))
        scored.sort(key=lambda item: item[0], reverse=True)
        matches = [item[1] for item in scored[:3]]
        return {
            "query": query,
            "matches": matches,
            "recommended_actions": sorted({act for m in matches for act in m.get("runtime_actions", [])}),
        }
