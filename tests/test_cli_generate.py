import sys
import json
from pathlib import Path
from unittest.mock import patch, MagicMock
from manim_explainer.cli import main


def run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


FAKE_SCRIPT = """\
## Scene 1: Basics
[code: hello world]
This explains the basics.
"""

FAKE_MANIM = "from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass"


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_preview_generates_script(mock_deepseek, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    run_cli(["init", "test"], monkeypatch)
    note = tmp_path / "note.md"
    note.write_text("Hello world example")
    run_cli(["add", "test", str(note)], monkeypatch)
    mock_deepseek.return_value = FAKE_SCRIPT
    run_cli(["preview", "test"], monkeypatch)
    script_path = tmp_path / ".local" / "manim-explainer" / "test" / "scripts" / "script.md"
    assert script_path.exists()
    assert "## Scene 1" in script_path.read_text()


@patch("manim_explainer.pipeline.render.subprocess.run")
@patch("manim_explainer.pipeline.audio.KPipeline")
@patch("manim_explainer.pipeline.audio.sf")
@patch("manim_explainer.pipeline.composite.subprocess.run")
@patch("manim_explainer.pipeline.scenegen._call_deepseek")
@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_generate_full_pipeline(mock_script, mock_scene, mock_ffmpeg, mock_sf, mock_tts, mock_render, tmp_path, monkeypatch):
    import numpy as np
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    run_cli(["init", "test"], monkeypatch)
    note = tmp_path / "note.md"
    note.write_text("Hello world example")
    run_cli(["add", "test", str(note)], monkeypatch)
    mock_script.return_value = FAKE_SCRIPT
    mock_scene.return_value = FAKE_MANIM

    def fake_render(cmd, **kw):
        if cmd[0] == "manim":
            video_dir = tmp_path / ".local" / "manim-explainer" / "test" / "media" / "video"
            video_dir.mkdir(parents=True, exist_ok=True)
            (video_dir / "Scene01.mp4").touch()
        elif cmd[0] == "ffmpeg":
            # Find the output path (last argument)
            out = Path(cmd[-1])
            out.parent.mkdir(parents=True, exist_ok=True)
            out.touch()
        return MagicMock(returncode=0, stderr="")
    mock_render.side_effect = fake_render

    mock_pipeline = MagicMock()
    mock_tts.return_value = mock_pipeline
    mock_pipeline.return_value = [MagicMock(audios=[np.zeros(24000, dtype=np.float32)])]

    run_cli(["generate", "test"], monkeypatch)
    assert mock_script.called
    assert mock_scene.called
    assert mock_render.called


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_preview_skips_if_fresh(mock_deepseek, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    run_cli(["init", "test"], monkeypatch)
    note = tmp_path / "note.md"
    note.write_text("Hello world example")
    run_cli(["add", "test", str(note)], monkeypatch)
    script_dir = tmp_path / ".local" / "manim-explainer" / "test" / "scripts"
    script_dir.mkdir(parents=True, exist_ok=True)
    import time
    time.sleep(0.05)
    (script_dir / "script.md").write_text(FAKE_SCRIPT)
    run_cli(["preview", "test"], monkeypatch)
    mock_deepseek.assert_not_called()
