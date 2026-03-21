from __future__ import annotations

from openai import OpenAI

from manim_explainer.models import Learning

SYSTEM_PROMPT = """\
You are an educational content creator. Given a set of learning notes, create a structured narration script for an animated explainer video.

Output format — use this exact structure:

## Scene N: Title
[visual_type: description]
Narration text here. Write clear, conversational explanations.

Visual types: [code: ...], [diagram: ...], [math: ...], [highlight: ...]
Multiple visual directives per scene are allowed. Each directive applies to the narration that follows it.

Keep scenes focused — one main concept per scene. Use 2-5 scenes total depending on content volume.
"""


def _call_deepseek(*, api_key: str, model: str, system_prompt: str, user_prompt: str, base_url: str = "https://api.deepseek.com") -> str:
    import time
    client = OpenAI(api_key=api_key, base_url=base_url)
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response.choices[0].message.content or ""
        except Exception:
            if attempt == 0:
                time.sleep(2)
            else:
                raise


def generate_script(learnings: list[Learning], *, api_key: str, model: str, base_url: str = "https://api.deepseek.com") -> str:
    entries = []
    for l in learnings:
        entries.append(f"--- Learning {l.number}: {l.slug} ---\n{l.content}")
    user_prompt = "Create an explainer video script from these learning notes:\n\n" + "\n\n".join(entries)

    return _call_deepseek(
        api_key=api_key,
        model=model,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        base_url=base_url,
    )
