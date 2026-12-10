"""Agent Skills discovery and SKILL.md parsing.

Supports the Agent Skills layout used by OpenCode, Claude Code and DEVCORE:
a directory containing ``SKILL.md`` with YAML frontmatter (name, description,
license, compatibility, metadata) followed by Markdown instructions.

Only the small, well-defined YAML subset used by skill manifests is parsed -
no PyYAML dependency, no arbitrary YAML tags.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MAX_SKILL_BYTES = 2 * 1024 * 1024


class SkillError(ValueError):
    pass


@dataclass
class SkillManifest:
    name: str
    description: str
    license: str = ""
    compatibility: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)
    body: str = ""
    path: Path | None = None
    frontmatter: dict[str, Any] = field(default_factory=dict)
    sha256: str = ""

    @property
    def directory(self) -> Path | None:
        return self.path.parent if self.path else None

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "license": self.license,
            "compatibility": self.compatibility,
            "metadata": self.metadata,
            "path": str(self.path) if self.path else None,
            "sha256": self.sha256,
            "body_chars": len(self.body),
        }


def _parse_scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    if lowered in {"null", "~"}:
        return None
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        return [_parse_scalar(part) for part in inner.split(",")] if inner else []
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str, list[str]]:
    """Parse ``---`` frontmatter. Returns (data, body, errors)."""
    errors: list[str] = []
    if not text.startswith("---"):
        return {}, text, ["SKILL.md must start with a '---' frontmatter block"]
    lines = text.splitlines(keepends=True)
    end_index = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end_index = index
            break
    if end_index is None:
        return {}, text, ["unterminated frontmatter block (missing closing '---')"]
    raw = "".join(lines[1:end_index])
    body = "".join(lines[end_index + 1 :]).lstrip("\n")
    data: dict[str, Any] = {}
    current_key: str | None = None
    current_indent = 0

    for number, line in enumerate(raw.splitlines(), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line[: len(line) - len(line.lstrip())]:
            errors.append(f"line {number}: tabs are not allowed for indentation")
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()
        if stripped.startswith("- "):
            if current_key is None:
                errors.append(f"line {number}: list item without a parent key")
                continue
            parent = data.get(current_key)
            if not isinstance(parent, list):
                if parent in ("", None):
                    data[current_key] = []
                else:
                    errors.append(f"line {number}: list item under non-list key {current_key!r}")
                    continue
            data[current_key].append(_parse_scalar(stripped[2:]))
            continue
        if ":" not in stripped:
            errors.append(f"line {number}: expected 'key: value'")
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        if not key:
            errors.append(f"line {number}: empty key")
            continue
        if indent == 0:
            current_key = key
            current_indent = indent
            if key in data:
                errors.append(f"line {number}: duplicate key {key!r}")
            data[key] = _parse_scalar(value)
        else:
            if current_key is None:
                errors.append(f"line {number}: nested value without a parent key")
                continue
            parent = data.get(current_key)
            if not isinstance(parent, dict):
                if parent in ("", None):
                    parent = {}
                    data[current_key] = parent
                else:
                    errors.append(f"line {number}: nested key under scalar {current_key!r}")
                    continue
            if key in parent:
                errors.append(f"line {number}: duplicate nested key {key!r}")
            parent[key] = _parse_scalar(value)
    return data, body, errors


def load_skill(path: str | Path) -> SkillManifest:
    target = Path(path)
    if target.is_dir():
        target = target / "SKILL.md"
    if not target.is_file():
        raise SkillError(f"SKILL.md not found: {target}")
    size = target.stat().st_size
    if size > MAX_SKILL_BYTES:
        raise SkillError(f"skill file too large ({size} bytes): {target}")
    text = target.read_text(encoding="utf-8")
    data, body, errors = parse_frontmatter(text)
    if errors:
        raise SkillError("; ".join(errors))
    name = data.get("name")
    description = data.get("description")
    if not isinstance(name, str) or not name.strip():
        raise SkillError(f"{target}: frontmatter 'name' is required")
    if not isinstance(description, str) or not description.strip():
        raise SkillError(f"{target}: frontmatter 'description' is required")
    metadata = data.get("metadata") or {}
    if not isinstance(metadata, dict):
        raise SkillError(f"{target}: 'metadata' must be a mapping")
    return SkillManifest(
        name=name.strip(),
        description=description.strip(),
        license=str(data.get("license") or ""),
        compatibility=str(data.get("compatibility") or ""),
        metadata=metadata,
        body=body,
        path=target.resolve(),
        frontmatter=data,
        sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
    )


def discover(root: str | Path, *, max_skills: int = 2000) -> list[Path]:
    """Find SKILL.md files under ``root``, skipping hidden and vendor dirs."""
    base = Path(root)
    if not base.exists():
        raise SkillError(f"skill root does not exist: {base}")
    skip = {".git", ".sigma", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
    found: list[Path] = []
    for candidate in sorted(base.rglob("SKILL.md")):
        if any(part in skip for part in candidate.parts):
            continue
        found.append(candidate)
        if len(found) >= max_skills:
            break
    return found


def load_all(root: str | Path) -> tuple[list[SkillManifest], list[dict[str, str]]]:
    skills: list[SkillManifest] = []
    failures: list[dict[str, str]] = []
    for path in discover(root):
        try:
            skills.append(load_skill(path))
        except SkillError as exc:
            failures.append({"path": str(path), "error": str(exc)})
    return skills, failures
