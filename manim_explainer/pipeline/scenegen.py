from __future__ import annotations

import re
from importlib import resources

from manim_explainer.models import ScriptSection
from manim_explainer.pipeline.scriptgen import _call_deepseek


def _load_templates() -> str:
    templates_dir = resources.files("manim_explainer") / "templates"
    parts = []
    for name in ["code_scene.py", "diagram_scene.py", "math_scene.py"]:
        path = templates_dir / name
        parts.append(f"# --- {name} ---\n{path.read_text()}")
    return "\n\n".join(parts)


_SYSTEM_PROMPT_TEMPLATE = """\
You are a Manim Community Edition code generator. Given a scene description with visual directives and narration, produce a single Python file containing one Scene subclass.

Rules:
- Use ONLY Manim Community Edition API (not ManimGL)
- Class name must be Scene{number:02d}
- Include `from manim import *` at the top
- Make animations match the visual directives
- Keep animations simple and clean
- Target roughly {duration_hint} seconds of animation

Here are working examples of Manim CE code for reference:

{templates}
"""


def _strip_fences(text: str) -> str:
    text = re.sub(r"^```python\s*\n", "", text)
    text = re.sub(r"^```\w*\s*\n", "", text)
    text = re.sub(r"\n```\s*$", "", text)
    return text.strip()


def generate_scene_code(
    section: ScriptSection,
    *,
    api_key: str,
    model: str,
    base_url: str = "https://api.deepseek.com",
    error_context: str = "",
) -> str:
    templates = _load_templates()
    word_count = len(section.narration.split())
    duration_hint = max(10, word_count // 2)  # rough: ~2 words/sec

    system_prompt = _SYSTEM_PROMPT_TEMPLATE.format(
        number=section.number,
        duration_hint=duration_hint,
        templates=templates,
    )

    user_prompt = f"Scene {section.number}: {section.title}\n\n{section.raw_content}"
    if error_context:
        user_prompt += f"\n\nPREVIOUS ATTEMPT FAILED with this error. Fix the code:\n{error_context}"

    result = _call_deepseek(
        api_key=api_key,
        model=model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        base_url=base_url,
    )
    return _strip_fences(result)
