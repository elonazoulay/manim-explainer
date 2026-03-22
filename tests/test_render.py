from unittest.mock import patch, MagicMock
from pathlib import Path
from manim_explainer.pipeline.render import render_scene, render_still, find_scene_class_name, RenderResult, StillResult


def test_find_scene_class_name():
    code = "from manim import *\n\nclass Scene01(Scene):\n    def construct(self):\n        pass"
    assert find_scene_class_name(code) == "Scene01"


def test_find_scene_class_name_fallback():
    code = "from manim import *\n\nclass MyCustomScene(Scene):\n    pass"
    assert find_scene_class_name(code) == "MyCustomScene"


@patch("manim_explainer.pipeline.render.subprocess.run")
def test_render_scene_success(mock_run, tmp_path):
    scene_file = tmp_path / "scene_01.py"
    scene_file.write_text("from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass")
    output_dir = tmp_path / "video"
    output_dir.mkdir()
    mock_run.return_value = MagicMock(returncode=0, stderr="")
    expected_output = output_dir / "Scene01.mp4"
    expected_output.touch()
    rr = render_scene(scene_file, output_dir, quality="draft")
    assert rr.ok
    assert mock_run.called
    call_args = mock_run.call_args[0][0]
    assert "-ql" in call_args


@patch("manim_explainer.pipeline.render.subprocess.run")
def test_render_scene_failure(mock_run, tmp_path):
    scene_file = tmp_path / "scene_01.py"
    scene_file.write_text("from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass")
    output_dir = tmp_path / "video"
    output_dir.mkdir()
    mock_run.return_value = MagicMock(returncode=1, stderr="NameError: name 'foo' is not defined")
    rr = render_scene(scene_file, output_dir, quality="draft")
    assert not rr.ok
    assert "NameError" in rr.error


@patch("manim_explainer.pipeline.render.subprocess.run")
def test_render_scene_final_quality(mock_run, tmp_path):
    scene_file = tmp_path / "scene_01.py"
    scene_file.write_text("from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass")
    output_dir = tmp_path / "video"
    output_dir.mkdir()
    mock_run.return_value = MagicMock(returncode=0, stderr="")
    render_scene(scene_file, output_dir, quality="final")
    call_args = mock_run.call_args[0][0]
    assert "-qh" in call_args


@patch("manim_explainer.pipeline.render.subprocess.run")
def test_render_still_success(mock_run, tmp_path):
    scene_file = tmp_path / "scene_01.py"
    scene_file.write_text("from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass")
    output_dir = tmp_path / "images"
    output_dir.mkdir()
    mock_run.return_value = MagicMock(returncode=0, stderr="")
    png = output_dir / "Scene01.png"
    png.touch()
    sr = render_still(scene_file, output_dir)
    assert sr.ok
    assert "--save_last_frame" in mock_run.call_args[0][0]


@patch("manim_explainer.pipeline.render.subprocess.run")
def test_render_still_failure(mock_run, tmp_path):
    scene_file = tmp_path / "scene_01.py"
    scene_file.write_text("from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass")
    output_dir = tmp_path / "images"
    output_dir.mkdir()
    mock_run.return_value = MagicMock(returncode=1, stderr="SyntaxError")
    sr = render_still(scene_file, output_dir)
    assert not sr.ok
    assert "SyntaxError" in sr.error
