from pathlib import Path
from manim_explainer.pipeline.slides import build_slides, needs_manim_render
from manim_explainer.models import ScriptSection


def _section(num: int, title: str, content: str) -> ScriptSection:
    return ScriptSection(number=num, title=title, raw_content=content)


def test_needs_manim_render_diagram():
    s = _section(1, "Arch", "[diagram: system overview]\nExplaining the system.")
    assert needs_manim_render(s) is True


def test_needs_manim_render_code():
    s = _section(1, "Code", "[code: hello world]\nExplaining the code.")
    assert needs_manim_render(s) is False


def test_needs_manim_render_math():
    s = _section(1, "Math", "[math: Fourier transform]\nExplaining math.")
    assert needs_manim_render(s) is False


def test_needs_manim_render_no_directives():
    s = _section(1, "Intro", "Just narration, no directives.")
    assert needs_manim_render(s) is False


def test_needs_manim_render_animation():
    s = _section(1, "Anim", "[animation: bouncing ball]\nWatch it bounce.")
    assert needs_manim_render(s) is True


def test_build_slides_creates_index(tmp_path):
    sections = [
        _section(1, "Introduction", "[code: hello world]\nThis is intro narration."),
        _section(2, "Deep Dive", "[diagram: system arch]\nThis is deep dive narration."),
    ]
    slides_dir = tmp_path / "slides"
    index = build_slides(
        sections,
        images={},
        audio_files={},
        scene_codes={1: "from manim import *\nclass S(Scene): pass"},
        output_dir=slides_dir,
        topic_name="My Topic",
    )
    assert index.exists()
    content = index.read_text()
    assert "My Topic" in content
    assert "Introduction" in content
    assert "Deep Dive" in content
    assert "from manim import *" in content
    assert "This is intro narration." in content


def test_build_slides_embeds_audio(tmp_path):
    audio_file = tmp_path / "audio" / "scene_01.wav"
    audio_file.parent.mkdir()
    audio_file.touch()
    sections = [_section(1, "Basics", "[code: ex]\nNarration here.")]
    slides_dir = tmp_path / "slides"
    index = build_slides(
        sections,
        images={},
        audio_files={1: audio_file},
        scene_codes={},
        output_dir=slides_dir,
        topic_name="Test",
    )
    content = index.read_text()
    assert "<audio" in content
    assert "scene_01.wav" in content


def test_build_slides_links_video(tmp_path):
    video = tmp_path / "final" / "test.mp4"
    video.parent.mkdir()
    video.touch()
    sections = [_section(1, "Intro", "[code: ex]\nNarration.")]
    slides_dir = tmp_path / "slides"
    index = build_slides(
        sections,
        images={},
        audio_files={},
        scene_codes={},
        output_dir=slides_dir,
        topic_name="Test",
        video_path=video,
    )
    content = index.read_text()
    assert "Watch full video" in content
    assert "test.mp4" in content


def test_build_slides_no_image_placeholder_for_code(tmp_path):
    """Code sections should not show a 'No visual rendered' placeholder."""
    sections = [_section(1, "Code Section", "[code: example]\nJust code.")]
    slides_dir = tmp_path / "slides"
    index = build_slides(
        sections,
        images={},
        audio_files={},
        scene_codes={},
        output_dir=slides_dir,
        topic_name="Test",
    )
    content = index.read_text()
    assert "No visual rendered" not in content
    assert "Visual not rendered" not in content


def test_build_slides_shows_placeholder_for_failed_diagram(tmp_path):
    """Diagram sections with no rendered image should show placeholder."""
    sections = [_section(1, "Diagram", "[diagram: arch overview]\nNarration.")]
    slides_dir = tmp_path / "slides"
    index = build_slides(
        sections,
        images={},  # no image rendered
        audio_files={},
        scene_codes={},
        output_dir=slides_dir,
        topic_name="Test",
    )
    content = index.read_text()
    assert "Visual not rendered" in content
