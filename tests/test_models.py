import json
from datetime import date
from manim_explainer.models import Learning, Manifest, ScriptSection, VisualDirective


def test_learning_creation():
    l = Learning(
        number=1,
        slug="async-gather",
        content="asyncio.gather runs coroutines concurrently",
        added=date(2026, 3, 21),
        source="session",
        tags=["async", "python"],
    )
    assert l.number == 1
    assert l.slug == "async-gather"
    assert l.source == "session"
    assert l.tags == ["async", "python"]


def test_learning_defaults():
    l = Learning(number=1, slug="test", content="hello")
    assert l.source == "manual"
    assert l.tags == []
    assert l.added == date.today()


def test_manifest_creation():
    m = Manifest(name="Python Async", description="How asyncio works")
    assert m.voice == "af_heart"
    assert m.quality == "draft"
    assert m.sections == []


def test_manifest_to_json():
    m = Manifest(name="Test", description="A test topic", created="2026-03-21")
    data = m.to_dict()
    assert data["name"] == "Test"
    assert json.dumps(data)  # must be serializable


def test_script_section_parse_directives():
    section = ScriptSection(
        number=1,
        title="Intro",
        raw_content="[code: example]\nThis explains the code.\n\n[math: E=mc^2]\nEnergy equals...",
    )
    assert len(section.directives) == 2
    assert section.directives[0] == VisualDirective(type="code", description="example")
    assert section.directives[1] == VisualDirective(type="math", description="E=mc^2")
    assert "This explains the code." in section.narration
    assert "Energy equals..." in section.narration


def test_script_section_narration_excludes_directives():
    section = ScriptSection(
        number=1,
        title="Test",
        raw_content="[diagram: boxes]\nSome narration here.",
    )
    assert "[diagram:" not in section.narration
    assert "Some narration here." in section.narration
