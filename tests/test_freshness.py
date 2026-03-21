import time
from pathlib import Path
from manim_explainer.pipeline.freshness import is_fresh


def test_output_newer_than_inputs(tmp_path):
    inp = tmp_path / "input.md"
    inp.write_text("hello")
    time.sleep(0.05)
    out = tmp_path / "output.md"
    out.write_text("result")
    assert is_fresh(out, [inp]) is True


def test_output_older_than_inputs(tmp_path):
    out = tmp_path / "output.md"
    out.write_text("old result")
    time.sleep(0.05)
    inp = tmp_path / "input.md"
    inp.write_text("new input")
    assert is_fresh(out, [inp]) is False


def test_output_missing(tmp_path):
    inp = tmp_path / "input.md"
    inp.write_text("hello")
    out = tmp_path / "output.md"
    assert is_fresh(out, [inp]) is False


def test_no_inputs(tmp_path):
    out = tmp_path / "output.md"
    out.write_text("result")
    assert is_fresh(out, []) is False
