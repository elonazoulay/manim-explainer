from unittest.mock import patch
from manim_explainer.models import ScriptSection
from manim_explainer.pipeline.scenegen import generate_scene_code


FAKE_MANIM_CODE = '''\
from manim import *

class Scene01(Scene):
    def construct(self):
        text = Text("Hello")
        self.play(Write(text))
        self.wait(1)
'''


def _make_section():
    return ScriptSection(
        number=1,
        title="Introduction",
        raw_content="[code: hello world example]\nThis is the introduction.",
    )


@patch("manim_explainer.pipeline.scenegen._call_deepseek")
def test_generate_scene_code(mock_call):
    mock_call.return_value = FAKE_MANIM_CODE
    result = generate_scene_code(_make_section(), api_key="test", model="deepseek-chat")
    assert "class Scene01" in result
    assert "from manim import" in result


@patch("manim_explainer.pipeline.scenegen._call_deepseek")
def test_generate_scene_strips_markdown_fences(mock_call):
    mock_call.return_value = f"```python\n{FAKE_MANIM_CODE}\n```"
    result = generate_scene_code(_make_section(), api_key="test", model="deepseek-chat")
    assert "```" not in result
    assert "from manim import" in result


@patch("manim_explainer.pipeline.scenegen._call_deepseek")
def test_prompt_includes_templates(mock_call):
    mock_call.return_value = FAKE_MANIM_CODE
    generate_scene_code(_make_section(), api_key="test", model="deepseek-chat")
    prompt = mock_call.call_args[1]["system_prompt"]
    assert "Manim Community Edition" in prompt
