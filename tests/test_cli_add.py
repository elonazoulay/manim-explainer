import sys
from pathlib import Path
from manim_explainer.cli import main
import frontmatter


def run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


def test_add_from_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "test"], monkeypatch)

    content_file = tmp_path / "note.md"
    content_file.write_text("asyncio.gather runs coroutines concurrently")

    run_cli(["add", "test", "--source", "session", "--tags", "async,python", str(content_file)], monkeypatch)

    learnings = sorted((tmp_path / ".local" / "manim-explainer" / "test" / "learnings").glob("*.md"))
    assert len(learnings) == 1
    assert learnings[0].name.startswith("001-")

    post = frontmatter.load(str(learnings[0]))
    assert post["source"] == "session"
    assert post["tags"] == ["async", "python"]
    assert "asyncio.gather" in post.content


def test_add_from_stdin(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "test"], monkeypatch)

    import io
    monkeypatch.setattr(sys, "stdin", io.StringIO("Event loop basics\nThe event loop runs tasks."))

    run_cli(["add", "test"], monkeypatch)

    learnings = sorted((tmp_path / ".local" / "manim-explainer" / "test" / "learnings").glob("*.md"))
    assert len(learnings) == 1
    assert "event-loop-basics" in learnings[0].name


def test_add_auto_increments(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "test"], monkeypatch)

    for i in range(3):
        f = tmp_path / f"note{i}.md"
        f.write_text(f"Learning number {i}")
        run_cli(["add", "test", str(f)], monkeypatch)

    learnings = sorted((tmp_path / ".local" / "manim-explainer" / "test" / "learnings").glob("*.md"))
    assert len(learnings) == 3
    assert learnings[0].name.startswith("001-")
    assert learnings[1].name.startswith("002-")
    assert learnings[2].name.startswith("003-")
