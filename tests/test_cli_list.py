import sys
from manim_explainer.cli import main


def run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


def test_list_shows_topics(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "python/async"], monkeypatch)
    run_cli(["init", "math/linear-algebra"], monkeypatch)

    f1 = tmp_path / "note.md"
    f1.write_text("A learning")
    run_cli(["add", "python/async", str(f1)], monkeypatch)

    run_cli(["list"], monkeypatch)
    captured = capsys.readouterr()
    assert "python/async" in captured.out
    assert "math/linear-algebra" in captured.out
    assert "1" in captured.out  # learning count
