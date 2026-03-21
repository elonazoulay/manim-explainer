from unittest.mock import patch, MagicMock
from pathlib import Path
from manim_explainer.pipeline.composite import composite_scene, concatenate_scenes


@patch("manim_explainer.pipeline.composite.subprocess.run")
def test_composite_scene(mock_run, tmp_path):
    video = tmp_path / "scene_01.mp4"
    audio = tmp_path / "scene_01.wav"
    output = tmp_path / "combined_01.mp4"
    video.touch()
    audio.touch()
    mock_run.return_value = MagicMock(returncode=0)
    result = composite_scene(video, audio, output)
    assert mock_run.called
    assert result == output
    cmd = mock_run.call_args[0][0]
    assert "ffmpeg" in cmd[0]


@patch("manim_explainer.pipeline.composite.subprocess.run")
def test_concatenate_scenes(mock_run, tmp_path):
    clips = [tmp_path / "a.mp4", tmp_path / "b.mp4"]
    for c in clips:
        c.touch()
    output = tmp_path / "final.mp4"
    mock_run.return_value = MagicMock(returncode=0)
    result = concatenate_scenes(clips, output)
    assert mock_run.called
    assert result == output
