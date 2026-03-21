"""Integration test: init → add → preview with mocked DeepSeek."""
import sys
from unittest.mock import patch
from manim_explainer.cli import main
from manim_explainer.pipeline.script_parser import parse_script


FAKE_SCRIPT = """\
## Scene 1: Getting Started
[code: hello world example]
This is a basic introduction to the topic.

## Scene 2: Going Deeper
[diagram: architecture overview]
Now let's look at how the pieces fit together.
"""


def run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_full_preview_flow(mock_deepseek, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    mock_deepseek.return_value = FAKE_SCRIPT

    # Init
    run_cli(["init", "demo/basics"], monkeypatch)
    base = tmp_path / ".local" / "manim-explainer" / "demo" / "basics"
    assert base.exists()

    # Add learnings
    for i, text in enumerate(["Hello world in Python", "Variables and types", "Functions and scope"]):
        f = tmp_path / f"note_{i}.md"
        f.write_text(text)
        run_cli(["add", "demo/basics", str(f)], monkeypatch)

    learnings = sorted((base / "learnings").glob("*.md"))
    assert len(learnings) == 3

    # List
    run_cli(["list"], monkeypatch)

    # Preview
    run_cli(["preview", "demo/basics"], monkeypatch)
    script = (base / "scripts" / "script.md").read_text()
    sections = parse_script(script)
    assert len(sections) == 2
    assert sections[0].title == "Getting Started"
    assert len(sections[0].directives) == 1
    assert sections[0].directives[0].type == "code"
