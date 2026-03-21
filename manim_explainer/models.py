from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any


@dataclass
class Learning:
    number: int
    slug: str
    content: str
    added: date = field(default_factory=date.today)
    source: str = "manual"
    tags: list[str] = field(default_factory=list)


@dataclass
class Manifest:
    name: str
    description: str
    created: str = field(default_factory=lambda: date.today().isoformat())
    voice: str = "af_heart"
    quality: str = "draft"
    model: str = ""
    sections: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "created": self.created,
            "voice": self.voice,
            "quality": self.quality,
            "model": self.model,
            "sections": self.sections,
        }


_DIRECTIVE_RE = re.compile(r"^\[(\w+):\s*(.+)\]$")


@dataclass
class VisualDirective:
    type: str
    description: str


@dataclass
class ScriptSection:
    number: int
    title: str
    raw_content: str

    @property
    def directives(self) -> list[VisualDirective]:
        result = []
        for line in self.raw_content.splitlines():
            m = _DIRECTIVE_RE.match(line.strip())
            if m:
                result.append(VisualDirective(type=m.group(1), description=m.group(2)))
        return result

    @property
    def narration(self) -> str:
        lines = []
        for line in self.raw_content.splitlines():
            if not _DIRECTIVE_RE.match(line.strip()):
                lines.append(line)
        return "\n".join(lines).strip()
