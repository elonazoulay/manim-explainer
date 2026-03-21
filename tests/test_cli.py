import json
from pathlib import Path
from manim_explainer.cli import main
import sys


def run_cli(args: list[str], monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


def test_init_creates_structure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "python/async"], monkeypatch)

    topic = tmp_path / ".local" / "manim-explainer" / "python" / "async"
    assert topic.exists()
    assert (topic / "manifest.json").exists()
    assert (topic / "learnings").is_dir()
    assert (topic / "scripts").is_dir()
    assert (topic / "scenes").is_dir()
    assert (topic / "media" / "audio").is_dir()
    assert (topic / "media" / "video").is_dir()
    assert (topic / "media" / "final").is_dir()

    manifest = json.loads((topic / "manifest.json").read_text())
    assert manifest["name"] == "async"
    assert manifest["quality"] == "draft"


def test_init_already_exists(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "test-topic"], monkeypatch)
    run_cli(["init", "test-topic"], monkeypatch)
    captured = capsys.readouterr()
    assert "already exists" in captured.out.lower() or "already" in captured.out.lower()
