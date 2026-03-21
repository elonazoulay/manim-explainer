from __future__ import annotations

import re

from manim_explainer.models import ScriptSection

_SCENE_HEADER_RE = re.compile(r"^##\s+Scene\s+(\d+):\s*(.+)$", re.MULTILINE)


def parse_script(text: str) -> list[ScriptSection]:
    headers = list(_SCENE_HEADER_RE.finditer(text))
    if not headers:
        return []

    sections = []
    for i, match in enumerate(headers):
        number = int(match.group(1))
        title = match.group(2).strip()
        start = match.end()
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        raw_content = text[start:end].strip()
        sections.append(ScriptSection(number=number, title=title, raw_content=raw_content))

    return sections
