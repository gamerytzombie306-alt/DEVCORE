"""Skill Discovery Engine — search, audit and install skills from remote sources.

Supports:
- agentskills.io (primary registry)
- GitHub repositories (raw file access)
- GitHub API (search, releases)
- Local filesystem (already implemented in loader.py)

Security: All remote content is treated as untrusted data. Skills are audited
before installation. Quarantine for suspicious patterns.
"""

from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

from .loader import SkillError, SkillManifest, load_skill
from .validator import SkillAudit, audit_skill
from ..security.secrets import redact
from ..util import new_id, utc_now, write_json

# --- Remote source definitions ---

@dataclass(frozen=True)
class SkillSource:
    name: str
    base_url: str
    kind: str  # "agentskills", "github_raw", "github_api", "local"
    search_path: str = ""
    skill_path_pattern: str = ""
    headers: dict[str, str] = field(default_factory=dict)


DEFAULT_SOURCES = (
    SkillSource(
        name="agentskills.io",
        base_url="https://agentskills.io",
        kind="agentskills",
        search_path="/api/skills/search",
        skill_path_pattern="/skills/{id}",
    ),
    SkillSource(
        name="github:opencode-skills",
        base_url="https://raw.githubusercontent.com/opencode-ai/skills/main",
        kind="github_raw",
        skill_path_pattern="/{path}/SKILL.md",
    ),
    SkillSource(
        name="github:anthropic-skills",
        base_url="https://raw.githubusercontent.com/anthropics/skills/main",
        kind="github_raw",
        skill_path_pattern="/{path}/SKILL.md",
    ),
    SkillSource(
        name="github:microsoft-skills",
        base_url="https://raw.githubusercontent.com/microsoft/skills/main",
        kind="github_raw",
        skill_path_pattern="/{path}/SKILL.md",
    ),
    SkillSource(
        name="github:obra-superpowers",
        base_url="https://raw.githubusercontent.com/obra/superpowers/main",
        kind="github_raw",
        skill_path_pattern="/{path}/SKILL.md",
    ),
)


# --- Discovery ---

@dataclass
class RemoteSkillRef:
    source: SkillSource
    identifier: str  # skill ID or path
    name: str = ""
    description: str = ""
    url: str = ""
    sha256: str = ""


class SkillDiscovery:
    """Discover skills from remote sources without downloading full content."""

    def __init__(
        self,
        sources: tuple[SkillSource, ...] = DEFAULT_SOURCES,
        timeout_s: float = 15.0,
        user_agent: str = "SIGMA-SkillDiscovery/0.1",
    ) -> None:
        self.sources = sources
        self.timeout_s = timeout_s
        self.user_agent = user_agent

    def _request(self, url: str, headers: dict[str, str] | None = None) -> str:
        h = {"User-Agent": self.user_agent}
        if headers:
            h.update(headers)
        req = urllib.request.Request(url, headers=h)
        with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
            return resp.read().decode("utf-8", errors="replace")

    def search(self, query: str, *, limit: int = 20) -> list[RemoteSkillRef]:
        """Search across all sources. Returns lightweight refs."""
        results: list[RemoteSkillRef] = []
        for source in self.sources:
            try:
                if source.kind == "agentskills":
                    results.extend(self._search_agentskills(source, query, limit))
                elif source.kind == "github_raw":
                    results.extend(self._search_github_raw(source, query, limit))
                # github_api would need token; skip for now
            except Exception as exc:  # pragma: no cover - network errors
                # Log but don't fail the whole search
                pass
        # Deduplicate by name
        seen = set()
        deduped = []
        for r in results:
            if r.name not in seen:
                seen.add(r.name)
                deduped.append(r)
        return deduped[:limit]

    def _search_agentskills(self, source: SkillSource, query: str, limit: int) -> list[RemoteSkillRef]:
        url = f"{source.base_url}{source.search_path}?q={urllib.parse.quote(query)}&limit={limit}"
        data = self._request(url)
        try:
            payload = json.loads(data)
            skills = payload.get("skills", [])
        except json.JSONDecodeError:
            return []
        refs = []
        for s in skills:
            skill_id = s.get("id") or s.get("slug")
            name = s.get("name") or skill_id
            desc = s.get("description") or ""
            refs.append(RemoteSkillRef(
                source=source,
                identifier=skill_id,
                name=name,
                description=desc,
                url=f"{source.base_url}/skills/{skill_id}",
            ))
        return refs

    def _search_github_raw(self, source: SkillSource, query: str, limit: int) -> list[RemoteSkillRef]:
        # For raw GitHub, we can't search without API. Return known paths from a manifest if available.
        # This is a fallback: try to fetch a skills index if the repo provides one.
        try:
            index_url = f"{source.base_url}/SKILLS_INDEX.json"
            data = self._request(index_url)
            index = json.loads(data)
            skills = index.get("skills", [])
        except Exception:
            return []
        refs = []
        for s in skills:
            if query.lower() in s.get("name", "").lower() or query.lower() in s.get("description", "").lower():
                path = s.get("path")
                refs.append(RemoteSkillRef(
                    source=source,
                    identifier=path,
                    name=s.get("name", path),
                    description=s.get("description", ""),
                    url=f"{source.base_url}/{path}/SKILL.md",
                ))
                if len(refs) >= limit:
                    break
        return refs

    def fetch_manifest(self, ref: RemoteSkillRef) -> SkillManifest | None:
        """Download and parse a single skill's SKILL.md."""
        try:
            if ref.source.kind in ("github_raw", "agentskills"):
                url = ref.url or f"{ref.source.base_url}{ref.source.skill_path_pattern.format(path=ref.identifier)}"
                text = self._request(url)
                # Validate size
                if len(text.encode("utf-8")) > 2 * 1024 * 1024:
                    raise SkillError("skill too large")
                # Parse directly from text
                from .loader import parse_frontmatter
                data, body, errors = parse_frontmatter(text)
                if errors:
                    raise SkillError("; ".join(errors))
                name = data.get("name")
                description = data.get("description")
                if not name or not description:
                    raise SkillError("missing name or description")
                return SkillManifest(
                    name=name.strip(),
                    description=description.strip(),
                    license=str(data.get("license") or ""),
                    compatibility=str(data.get("compatibility") or ""),
                    metadata=data.get("metadata") or {},
                    body=body,
                    path=None,
                    frontmatter=data,
                    sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                )
        except Exception as exc:
            raise SkillError(f"failed to fetch {ref.name}: {exc}") from exc
        return None


# --- Installation with Audit ---

@dataclass
class InstallResult:
    success: bool
    skill_name: str
    local_path: str | None = None
    audit: SkillAudit | None = None
    error: str = ""


class SkillInstaller:
    """Audit and install skills from remote refs or local paths."""

    def __init__(
        self,
        registry,  # SkillRegistry instance
        dest_dir: Path,
        *,
        force: bool = False,
        confirm_quarantine: bool = False,
    ) -> None:
        self.registry = registry
        self.dest_dir = Path(dest_dir).expanduser()
        self.force = force
        self.confirm_quarantine = confirm_quarantine

    def install_from_ref(self, ref: RemoteSkillRef) -> InstallResult:
        """Fetch, audit, and install a skill from a remote reference."""
        discovery = SkillDiscovery()
        try:
            manifest = discovery.fetch_manifest(ref)
            if manifest is None:
                return InstallResult(False, ref.name, error="manifest fetch failed")
        except SkillError as exc:
            return InstallResult(False, ref.name, error=str(exc))

        # Save to temporary location for audit
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / manifest.name
            skill_dir.mkdir()
            skill_file = skill_dir / "SKILL.md"
            # Reconstruct SKILL.md from manifest
            import yaml  # If available, else manual
            frontmatter = {
                "name": manifest.name,
                "description": manifest.description,
                "license": manifest.license,
                "compatibility": manifest.compatibility,
                "metadata": manifest.metadata,
            }
            # Simple YAML dump (no PyYAML dependency - manual)
            fm_lines = ["---"]
            for k, v in frontmatter.items():
                if isinstance(v, dict):
                    fm_lines.append(f"{k}:")
                    for kk, vv in v.items():
                        fm_lines.append(f"  {kk}: {json.dumps(vv)}")
                elif isinstance(v, list):
                    fm_lines.append(f"{k}: [{', '.join(json.dumps(x) for x in v)}]")
                else:
                    fm_lines.append(f"{k}: {json.dumps(v)}")
            fm_lines.append("---")
            fm_lines.append("")
            fm_lines.append(manifest.body)
            skill_file.write_text("\n".join(fm_lines), encoding="utf-8")

            # Audit
            audit = audit_skill(skill_file)

            # Install via registry (handles quarantine/force logic)
            try:
                record = self.registry.install(
                    audit,
                    dest_dir=self.dest_dir,
                    force=self.force,
                    confirm="install-quarantined" if self.confirm_quarantine else "",
                    source=ref.source.name,
                )
                return InstallResult(True, manifest.name, local_path=record["path"], audit=audit)
            except Exception as exc:
                return InstallResult(False, manifest.name, audit=audit, error=str(exc))

    def install_local(self, path: Path) -> InstallResult:
        """Audit and install a local skill directory."""
        try:
            audit = audit_skill(path)
            record = self.registry.install(
                audit,
                dest_dir=self.dest_dir,
                force=self.force,
                confirm="install-quarantined" if self.confirm_quarantine else "",
                source="local",
            )
            return InstallResult(True, audit.manifest.name, local_path=record["path"], audit=audit)
        except Exception as exc:
            return InstallResult(False, path.name, error=str(exc))


# --- Index Management ---

class SkillIndex:
    """Local cache of remote skill indexes for offline search."""

    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = Path(cache_dir).expanduser()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.cache_dir / "skill_index.json"

    def update(self, source: SkillSource, skills: list[dict]) -> None:
        """Update index for a source."""
        index = self.load()
        index[source.name] = {
            "updated_at": utc_now(),
            "source": source.name,
            "base_url": source.base_url,
            "skills": skills,
        }
        self.save(index)

    def load(self) -> dict:
        if self.index_file.exists():
            try:
                return json.loads(self.index_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
        return {}

    def save(self, index: dict) -> None:
        write_json(self.index_file, index)

    def search_local(self, query: str, limit: int = 20) -> list[RemoteSkillRef]:
        """Search cached indexes."""
        index = self.load()
        results: list[RemoteSkillRef] = []
        q = query.lower()
        for source_name, data in index.items():
            for s in data.get("skills", []):
                if q in s.get("name", "").lower() or q in s.get("description", "").lower():
                    # Find the source object
                    source = next((src for src in DEFAULT_SOURCES if src.name == source_name), None)
                    if source:
                        results.append(RemoteSkillRef(
                            source=source,
                            identifier=s.get("path") or s.get("id"),
                            name=s.get("name", ""),
                            description=s.get("description", ""),
                            url=s.get("url", ""),
                        ))
                        if len(results) >= limit:
                            return results
        return results


# --- CLI Integration Helpers ---

def format_skill_ref(ref: RemoteSkillRef) -> str:
    desc = getattr(ref, "description", "") or ""
    return f"{ref.name:<40} [{ref.source.name}] {desc[:80]}"


def format_install_result(result: InstallResult) -> str:
    if result.success:
        status = "OK"
        if result.audit and result.audit.status != "approved":
            status += f" (audit: {result.audit.status})"
        return f"✓ {result.skill_name} -> {result.local_path} [{status}]"
    else:
        return f"✗ {result.skill_name}: {result.error}"