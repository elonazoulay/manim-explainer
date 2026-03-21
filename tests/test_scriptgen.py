from unittest.mock import MagicMock, patch
from manim_explainer.models import Learning
from manim_explainer.pipeline.scriptgen import generate_script


FAKE_RESPONSE = """\
## Scene 1: Async Basics
[code: asyncio example]
This explains async.

## Scene 2: Event Loop
[diagram: loop diagram]
The event loop manages tasks.
"""


def _make_learnings():
    return [
        Learning(number=1, slug="async", content="asyncio.gather runs concurrently"),
        Learning(number=2, slug="event-loop", content="The event loop runs tasks"),
    ]


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_generate_script_returns_text(mock_call):
    mock_call.return_value = FAKE_RESPONSE
    result = generate_script(_make_learnings(), api_key="test", model="deepseek-chat")
    assert "## Scene 1:" in result
    assert "## Scene 2:" in result
    mock_call.assert_called_once()


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_generate_script_includes_learnings_in_prompt(mock_call):
    mock_call.return_value = FAKE_RESPONSE
    generate_script(_make_learnings(), api_key="test", model="deepseek-chat")
    prompt = mock_call.call_args[1]["user_prompt"]
    assert "asyncio.gather" in prompt
    assert "event loop" in prompt
