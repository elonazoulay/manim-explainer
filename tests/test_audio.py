from unittest.mock import patch, MagicMock
from pathlib import Path
from manim_explainer.pipeline.audio import generate_audio


@patch("manim_explainer.pipeline.audio.KPipeline")
@patch("manim_explainer.pipeline.audio.sf")
def test_generate_audio(mock_sf, mock_pipeline_cls, tmp_path):
    import numpy as np

    mock_pipeline = MagicMock()
    mock_pipeline_cls.return_value = mock_pipeline
    mock_pipeline.return_value = [MagicMock(audios=[np.zeros(24000, dtype=np.float32)])]

    output = tmp_path / "scene_01.wav"
    result = generate_audio("Hello world", output, voice="af_heart")

    mock_pipeline_cls.assert_called_once_with(lang_code="a")
    assert mock_sf.write.called
    assert result == output


@patch("manim_explainer.pipeline.audio.KPipeline")
@patch("manim_explainer.pipeline.audio.sf")
def test_generate_audio_empty_text(mock_sf, mock_pipeline_cls, tmp_path):
    output = tmp_path / "scene_01.wav"
    result = generate_audio("", output, voice="af_heart")
    assert result is None
    assert not mock_pipeline_cls.called
