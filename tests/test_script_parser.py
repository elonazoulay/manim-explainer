from manim_explainer.pipeline.script_parser import parse_script


SAMPLE_SCRIPT = """\
## Scene 1: Introduction to Async
[code: asyncio.gather example]
Python's asyncio.gather lets you run multiple coroutines concurrently.
This is different from parallelism.

[highlight: the await keyword]
Notice how each coroutine must be awaited.

## Scene 2: Event Loop
[diagram: event loop with task queue]
Under the hood, the event loop maintains a queue of tasks.

[math: O(n) scheduling]
The scheduling overhead is linear.
"""


def test_parse_splits_scenes():
    sections = parse_script(SAMPLE_SCRIPT)
    assert len(sections) == 2
    assert sections[0].number == 1
    assert sections[0].title == "Introduction to Async"
    assert sections[1].number == 2
    assert sections[1].title == "Event Loop"


def test_parse_extracts_directives():
    sections = parse_script(SAMPLE_SCRIPT)
    assert len(sections[0].directives) == 2
    assert sections[0].directives[0].type == "code"
    assert sections[0].directives[1].type == "highlight"


def test_parse_extracts_narration():
    sections = parse_script(SAMPLE_SCRIPT)
    narr = sections[0].narration
    assert "asyncio.gather" in narr
    assert "[code:" not in narr


def test_parse_empty():
    assert parse_script("") == []


def test_parse_no_scene_headers():
    assert parse_script("Just some text without headers") == []
