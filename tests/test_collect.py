from pathlib import Path
from datetime import date
import frontmatter as fm

from manim_explainer.pipeline.collect import collect_learnings


def _write_learning(learnings_dir: Path, num: int, content: str, source: str = "manual"):
    post = fm.Post(content, added=date.today().isoformat(), source=source, tags=[])
    (learnings_dir / f"{num:03d}-test.md").write_text(fm.dumps(post))


def test_collect_reads_sorted(tmp_path):
    ld = tmp_path / "learnings"
    ld.mkdir()
    _write_learning(ld, 3, "Third")
    _write_learning(ld, 1, "First")
    _write_learning(ld, 2, "Second")

    learnings = collect_learnings(ld)
    assert len(learnings) == 3
    assert learnings[0].content == "First"
    assert learnings[1].content == "Second"
    assert learnings[2].content == "Third"


def test_collect_empty_dir(tmp_path):
    ld = tmp_path / "learnings"
    ld.mkdir()
    assert collect_learnings(ld) == []


def test_collect_parses_frontmatter(tmp_path):
    ld = tmp_path / "learnings"
    ld.mkdir()
    _write_learning(ld, 1, "Some content", source="session")
    learnings = collect_learnings(ld)
    assert learnings[0].source == "session"
