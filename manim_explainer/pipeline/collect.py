from __future__ import annotations

from pathlib import Path
from datetime import date

import frontmatter as fm

from manim_explainer.models import Learning


def collect_learnings(learnings_dir: Path) -> list[Learning]:
    results = []
    for path in sorted(learnings_dir.glob("*.md")):
        post = fm.load(str(path))
        num_str = path.name.split("-", 1)[0]
        try:
            num = int(num_str)
        except ValueError:
            num = 0

        slug = path.stem.split("-", 1)[1] if "-" in path.stem else path.stem

        results.append(Learning(
            number=num,
            slug=slug,
            content=post.content,
            added=date.fromisoformat(post.get("added", date.today().isoformat())),
            source=post.get("source", "manual"),
            tags=post.get("tags", []),
        ))
    return results
