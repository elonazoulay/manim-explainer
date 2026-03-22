# Manim Explainer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a CLI tool that accumulates learnings as markdown files and generates narrated Manim explainer videos using DeepSeek for content generation and Kokoro for TTS.

**Architecture:** Flat-file knowledge base with hierarchical directory structure. A multi-stage pipeline (collect → script → scenes → render → audio → composite) with mtime-based caching. Each stage is a pure function operating on files.

**Tech Stack:** Python 3.14, Manim Community Edition, Kokoro TTS, OpenAI SDK (for DeepSeek), python-frontmatter, ffmpeg, pytest.

**Spec:** `docs/superpowers/specs/2026-03-21-manim-explainer-design.md`

---

### Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `manim_explainer/__init__.py`
- Create: `manim_explainer/__main__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "manim-explainer"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "manim",
    "kokoro>=0.9",
    "openai>=1.0",
    "python-frontmatter",
    "soundfile",
]

[project.scripts]
explainer = "manim_explainer.cli:main"

[project.optional-dependencies]
dev = ["pytest"]
```

- [ ] **Step 2: Create package init and __main__**

`manim_explainer/__init__.py`: empty file.

`manim_explainer/__main__.py`:
```python
from manim_explainer.cli import main

main()
```

- [ ] **Step 3: Create test init**

`tests/__init__.py`: empty file.

- [ ] **Step 4: Create venv and install**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Verify: `explainer --help` runs (will fail until CLI exists — that's fine, just confirm the package installs).

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml manim_explainer/__init__.py manim_explainer/__main__.py tests/__init__.py
git commit -m "feat: project scaffolding with pyproject.toml and package structure"
```

---

### Task 2: Models

**Files:**
- Create: `manim_explainer/models.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write tests for dataclasses**

`tests/test_models.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_models.py -v
```
Expected: FAIL — modules not found.

- [ ] **Step 3: Implement models**

`manim_explainer/models.py`:
```python
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any


@dataclass
class Learning:
    number: int
    slug: str
    content: str
    added: date = field(default_factory=date.today)
    source: str = "manual"
    tags: list[str] = field(default_factory=list)


@dataclass
class Manifest:
    name: str
    description: str
    created: str = field(default_factory=lambda: date.today().isoformat())
    voice: str = "af_heart"
    quality: str = "draft"
    model: str = ""
    sections: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "created": self.created,
            "voice": self.voice,
            "quality": self.quality,
            "model": self.model,
            "sections": self.sections,
        }


_DIRECTIVE_RE = re.compile(r"^\[(\w+):\s*(.+)\]$")


@dataclass
class VisualDirective:
    type: str
    description: str


@dataclass
class ScriptSection:
    number: int
    title: str
    raw_content: str

    @property
    def directives(self) -> list[VisualDirective]:
        result = []
        for line in self.raw_content.splitlines():
            m = _DIRECTIVE_RE.match(line.strip())
            if m:
                result.append(VisualDirective(type=m.group(1), description=m.group(2)))
        return result

    @property
    def narration(self) -> str:
        lines = []
        for line in self.raw_content.splitlines():
            if not _DIRECTIVE_RE.match(line.strip()):
                lines.append(line)
        return "\n".join(lines).strip()
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_models.py -v
```
Expected: all PASS.

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/models.py tests/test_models.py
git commit -m "feat: add data models — Learning, Manifest, ScriptSection"
```

---

### Task 3: Config

**Files:**
- Create: `manim_explainer/config.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Write tests**

`tests/test_config.py`:
```python
import os
from pathlib import Path
from manim_explainer.config import Config


def test_base_dir_default(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cfg = Config()
    assert cfg.base_dir == tmp_path / ".local" / "manim-explainer"


def test_topic_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cfg = Config()
    assert cfg.topic_dir("python/async") == cfg.base_dir / "python" / "async"


def test_deepseek_api_key(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    cfg = Config()
    assert cfg.deepseek_api_key == "test-key"


def test_deepseek_model_default(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_MODEL", raising=False)
    cfg = Config()
    assert cfg.deepseek_model == "deepseek-chat"


def test_deepseek_model_override(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-reasoner")
    cfg = Config()
    assert cfg.deepseek_model == "deepseek-reasoner"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_config.py -v
```

- [ ] **Step 3: Implement config**

`manim_explainer/config.py`:
```python
from __future__ import annotations

import os
from pathlib import Path


class Config:
    def __init__(self) -> None:
        self.base_dir = Path.cwd() / ".local" / "manim-explainer"
        self.deepseek_api_key = os.environ.get("DEEPSEEK_API_KEY", "")
        self.deepseek_model = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
        self.deepseek_base_url = "https://api.deepseek.com"

    def topic_dir(self, topic_path: str) -> Path:
        return self.base_dir / topic_path
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_config.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/config.py tests/test_config.py
git commit -m "feat: add Config class for paths and env vars"
```

---

### Task 4: CLI Skeleton with `init` Command

**Files:**
- Create: `manim_explainer/cli.py`
- Create: `tests/test_cli.py`

- [ ] **Step 1: Write tests for init command**

`tests/test_cli.py`:
```python
import json
from pathlib import Path
from manim_explainer.cli import main
import sys


def run_cli(args: list[str], monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


def test_init_creates_structure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "python/async"], monkeypatch)

    topic = tmp_path / ".local" / "manim-explainer" / "python" / "async"
    assert topic.exists()
    assert (topic / "manifest.json").exists()
    assert (topic / "learnings").is_dir()
    assert (topic / "scripts").is_dir()
    assert (topic / "scenes").is_dir()
    assert (topic / "media" / "audio").is_dir()
    assert (topic / "media" / "video").is_dir()
    assert (topic / "media" / "final").is_dir()

    manifest = json.loads((topic / "manifest.json").read_text())
    assert manifest["name"] == "async"
    assert manifest["quality"] == "draft"


def test_init_already_exists(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    run_cli(["init", "test-topic"], monkeypatch)
    run_cli(["init", "test-topic"], monkeypatch)
    captured = capsys.readouterr()
    assert "already exists" in captured.out.lower() or "already" in captured.out.lower()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_cli.py -v
```

- [ ] **Step 3: Implement CLI with init command**

`manim_explainer/cli.py`:
```python
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from manim_explainer.config import Config
from manim_explainer.models import Manifest


def cmd_init(args: argparse.Namespace, cfg: Config) -> None:
    topic_dir = cfg.topic_dir(args.topic)
    manifest_path = topic_dir / "manifest.json"

    if manifest_path.exists():
        print(f"Topic already exists: {topic_dir}")
        return

    for subdir in [
        "learnings",
        "scripts",
        "scenes",
        "media/audio",
        "media/video",
        "media/final",
    ]:
        (topic_dir / subdir).mkdir(parents=True, exist_ok=True)

    name = Path(args.topic).name
    manifest = Manifest(name=name, description="")
    manifest_path.write_text(json.dumps(manifest.to_dict(), indent=2) + "\n")
    print(f"Initialized topic: {args.topic}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="explainer", description="Manim Explainer")
    sub = parser.add_subparsers(dest="command")

    p_init = sub.add_parser("init", help="Initialize a new topic")
    p_init.add_argument("topic", help="Topic path (e.g. python/async)")

    args = parser.parse_args()
    cfg = Config()

    if args.command == "init":
        cmd_init(args, cfg)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_cli.py -v
```

- [ ] **Step 5: Verify CLI entry point works**

```bash
explainer init test-topic && ls -la .local/manim-explainer/test-topic/
rm -rf .local
```

- [ ] **Step 6: Commit**

```bash
git add manim_explainer/cli.py tests/test_cli.py
git commit -m "feat: CLI skeleton with init command"
```

---

### Task 5: `add` Command

**Files:**
- Modify: `manim_explainer/cli.py`
- Create: `tests/test_cli_add.py`

- [ ] **Step 1: Write tests for add command**

`tests/test_cli_add.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_cli_add.py -v
```

- [ ] **Step 3: Implement add command**

Add to `manim_explainer/cli.py` — a `cmd_add` function and wire it into the argparse subparsers:

```python
import re
import sys
from datetime import date
import frontmatter as fm


def _slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    return text[:50].strip("-")


def _next_number(learnings_dir: Path) -> int:
    existing = sorted(learnings_dir.glob("*.md"))
    if not existing:
        return 1
    last = existing[-1].name
    try:
        return int(last.split("-", 1)[0]) + 1
    except ValueError:
        return len(existing) + 1


def cmd_add(args: argparse.Namespace, cfg: Config) -> None:
    topic_dir = cfg.topic_dir(args.topic)
    learnings_dir = topic_dir / "learnings"

    if not (topic_dir / "manifest.json").exists():
        print(f"Topic not found: {args.topic}. Run 'explainer init {args.topic}' first.")
        return

    if args.file:
        content = Path(args.file).read_text()
    else:
        content = sys.stdin.read()

    first_line = content.split("\n", 1)[0].strip()
    slug = _slugify(first_line) or "untitled"
    num = _next_number(learnings_dir)
    filename = f"{num:03d}-{slug}.md"

    tags = [t.strip() for t in args.tags.split(",")] if args.tags else []

    post = fm.Post(content, **{
        "added": date.today().isoformat(),
        "source": args.source,
        "tags": tags,
    })

    (learnings_dir / filename).write_text(fm.dumps(post))
    print(f"Added: {filename}")
```

Wire into `main()`:
```python
p_add = sub.add_parser("add", help="Add a learning entry")
p_add.add_argument("topic", help="Topic path")
p_add.add_argument("file", nargs="?", default=None, help="File to read content from")
p_add.add_argument("--source", default="manual", choices=["session", "file", "url", "manual"])
p_add.add_argument("--tags", default="", help="Comma-separated tags")
```

And in the command dispatch:
```python
elif args.command == "add":
    cmd_add(args, cfg)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_cli_add.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/cli.py tests/test_cli_add.py
git commit -m "feat: add command for adding learning entries"
```

---

### Task 6: `list` Command

**Files:**
- Modify: `manim_explainer/cli.py`
- Create: `tests/test_cli_list.py`

- [ ] **Step 1: Write tests**

`tests/test_cli_list.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_cli_list.py -v
```

- [ ] **Step 3: Implement list command**

Add `cmd_list` to `manim_explainer/cli.py`:

```python
def cmd_list(args: argparse.Namespace, cfg: Config) -> None:
    base = cfg.base_dir
    if not base.exists():
        print("No topics found. Run 'explainer init <topic>' to get started.")
        return

    topics = []
    for manifest_path in sorted(base.rglob("manifest.json")):
        topic_dir = manifest_path.parent
        rel = topic_dir.relative_to(base)
        learnings_dir = topic_dir / "learnings"
        count = len(list(learnings_dir.glob("*.md"))) if learnings_dir.exists() else 0
        topics.append((str(rel), count))

    if not topics:
        print("No topics found.")
        return

    for path, count in topics:
        print(f"  {path}  ({count} learnings)")
```

Wire: add `list` subparser (no required args, optional `topic` for filtering) and dispatch.

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_cli_list.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/cli.py tests/test_cli_list.py
git commit -m "feat: list command showing topics and learning counts"
```

---

### Task 7: Pipeline — Collect

**Files:**
- Create: `manim_explainer/pipeline/__init__.py`
- Create: `manim_explainer/pipeline/collect.py`
- Create: `tests/test_collect.py`

- [ ] **Step 1: Write tests**

`tests/test_collect.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_collect.py -v
```

- [ ] **Step 3: Implement collect**

`manim_explainer/pipeline/__init__.py`: empty file.

`manim_explainer/pipeline/collect.py`:
```python
from __future__ import annotations

from pathlib import Path
from datetime import date

import frontmatter as fm

from manim_explainer.models import Learning


def collect_learnings(learnings_dir: Path) -> list[Learning]:
    results = []
    for path in sorted(learnings_dir.glob("*.md")):
        post = fm.load(str(path))
        num_str = path.name.split("-", 1)[0]
        try:
            num = int(num_str)
        except ValueError:
            num = 0

        slug = path.stem.split("-", 1)[1] if "-" in path.stem else path.stem

        results.append(Learning(
            number=num,
            slug=slug,
            content=post.content,
            added=date.fromisoformat(post.get("added", date.today().isoformat())),
            source=post.get("source", "manual"),
            tags=post.get("tags", []),
        ))
    return results
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_collect.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/__init__.py manim_explainer/pipeline/collect.py tests/test_collect.py
git commit -m "feat: collect pipeline stage — reads and parses learning entries"
```

---

### Task 8: Script Parser

**Files:**
- Create: `manim_explainer/pipeline/script_parser.py`
- Create: `tests/test_script_parser.py`

- [ ] **Step 1: Write tests**

`tests/test_script_parser.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_script_parser.py -v
```

- [ ] **Step 3: Implement parser**

`manim_explainer/pipeline/script_parser.py`:
```python
from __future__ import annotations

import re

from manim_explainer.models import ScriptSection

_SCENE_HEADER_RE = re.compile(r"^##\s+Scene\s+(\d+):\s*(.+)$", re.MULTILINE)


def parse_script(text: str) -> list[ScriptSection]:
    headers = list(_SCENE_HEADER_RE.finditer(text))
    if not headers:
        return []

    sections = []
    for i, match in enumerate(headers):
        number = int(match.group(1))
        title = match.group(2).strip()
        start = match.end()
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        raw_content = text[start:end].strip()
        sections.append(ScriptSection(number=number, title=title, raw_content=raw_content))

    return sections
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_script_parser.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/script_parser.py tests/test_script_parser.py
git commit -m "feat: script parser — splits structured markdown into ScriptSections"
```

---

### Task 9: Pipeline — Script Generation (DeepSeek)

**Files:**
- Create: `manim_explainer/pipeline/scriptgen.py`
- Create: `tests/test_scriptgen.py`

- [ ] **Step 1: Write tests (mocked DeepSeek calls)**

`tests/test_scriptgen.py`:
```python
from unittest.mock import MagicMock, patch
from manim_explainer.models import Learning
from manim_explainer.pipeline.scriptgen import generate_script


FAKE_RESPONSE = """\
## Scene 1: Async Basics
[code: asyncio example]
This explains async.

## Scene 2: Event Loop
[diagram: loop diagram]
The event loop manages tasks.
"""


def _make_learnings():
    return [
        Learning(number=1, slug="async", content="asyncio.gather runs concurrently"),
        Learning(number=2, slug="event-loop", content="The event loop runs tasks"),
    ]


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_generate_script_returns_text(mock_call):
    mock_call.return_value = FAKE_RESPONSE
    result = generate_script(_make_learnings(), api_key="test", model="deepseek-chat")
    assert "## Scene 1:" in result
    assert "## Scene 2:" in result
    mock_call.assert_called_once()


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_generate_script_includes_learnings_in_prompt(mock_call):
    mock_call.return_value = FAKE_RESPONSE
    generate_script(_make_learnings(), api_key="test", model="deepseek-chat")
    prompt = mock_call.call_args[1]["user_prompt"]
    assert "asyncio.gather" in prompt
    assert "event loop" in prompt
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_scriptgen.py -v
```

- [ ] **Step 3: Implement scriptgen**

`manim_explainer/pipeline/scriptgen.py`:
```python
from __future__ import annotations

from openai import OpenAI

from manim_explainer.models import Learning

SYSTEM_PROMPT = """\
You are an educational content creator. Given a set of learning notes, create a structured narration script for an animated explainer video.

Output format — use this exact structure:

## Scene N: Title
[visual_type: description]
Narration text here. Write clear, conversational explanations.

Visual types: [code: ...], [diagram: ...], [math: ...], [highlight: ...]
Multiple visual directives per scene are allowed. Each directive applies to the narration that follows it.

Keep scenes focused — one main concept per scene. Use 2-5 scenes total depending on content volume.
"""


def _call_deepseek(*, api_key: str, model: str, system_prompt: str, user_prompt: str, base_url: str = "https://api.deepseek.com") -> str:
    import time
    client = OpenAI(api_key=api_key, base_url=base_url)
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return response.choices[0].message.content or ""
        except Exception:
            if attempt == 0:
                time.sleep(2)
            else:
                raise


def generate_script(learnings: list[Learning], *, api_key: str, model: str, base_url: str = "https://api.deepseek.com") -> str:
    entries = []
    for l in learnings:
        entries.append(f"--- Learning {l.number}: {l.slug} ---\n{l.content}")
    user_prompt = "Create an explainer video script from these learning notes:\n\n" + "\n\n".join(entries)

    return _call_deepseek(
        api_key=api_key,
        model=model,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        base_url=base_url,
    )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_scriptgen.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/scriptgen.py tests/test_scriptgen.py
git commit -m "feat: script generation via DeepSeek API"
```

---

### Task 10: Manim Templates

**Files:**
- Create: `manim_explainer/templates/code_scene.py`
- Create: `manim_explainer/templates/diagram_scene.py`
- Create: `manim_explainer/templates/math_scene.py`

These are reference examples bundled with the tool, read at prompt-time and sent to DeepSeek so it produces working Manim CE code.

- [ ] **Step 1: Create code_scene template**

`manim_explainer/templates/code_scene.py`:
```python
"""Example: Displaying and animating code in Manim Community Edition."""
from manim import *


class CodeExample(Scene):
    def construct(self):
        code = Code(
            code="""\
import asyncio

async def fetch(url):
    await asyncio.sleep(1)
    return f"Done: {url}"

async def main():
    results = await asyncio.gather(
        fetch("http://a.com"),
        fetch("http://b.com"),
    )
    print(results)
""",
            language="python",
            font_size=20,
            background="window",
        )
        self.play(Create(code))
        self.wait(2)

        # Highlight a specific line
        highlight = SurroundingRectangle(code.code[7], color=YELLOW)
        self.play(Create(highlight))
        self.wait(2)
        self.play(FadeOut(code), FadeOut(highlight))
```

- [ ] **Step 2: Create diagram_scene template**

`manim_explainer/templates/diagram_scene.py`:
```python
"""Example: Drawing diagrams with boxes and arrows in Manim CE."""
from manim import *


class DiagramExample(Scene):
    def construct(self):
        box1 = Rectangle(width=3, height=1, color=BLUE).shift(LEFT * 3)
        label1 = Text("Input", font_size=24).move_to(box1)

        box2 = Rectangle(width=3, height=1, color=GREEN).shift(RIGHT * 3)
        label2 = Text("Output", font_size=24).move_to(box2)

        arrow = Arrow(box1.get_right(), box2.get_left(), color=WHITE)
        arrow_label = Text("process", font_size=18).next_to(arrow, UP, buff=0.2)

        self.play(Create(box1), Write(label1))
        self.play(GrowArrow(arrow), Write(arrow_label))
        self.play(Create(box2), Write(label2))
        self.wait(2)
```

- [ ] **Step 3: Create math_scene template**

`manim_explainer/templates/math_scene.py`:
```python
"""Example: Rendering LaTeX math in Manim CE."""
from manim import *


class MathExample(Scene):
    def construct(self):
        title = Text("Euler's Identity", font_size=36).to_edge(UP)
        formula = MathTex(r"e^{i\pi} + 1 = 0", font_size=48)
        explanation = Text(
            "Connects five fundamental constants",
            font_size=24,
        ).next_to(formula, DOWN, buff=0.5)

        self.play(Write(title))
        self.play(Write(formula))
        self.wait(1)
        self.play(FadeIn(explanation))
        self.wait(2)
```

- [ ] **Step 4: Create templates/__init__.py**

`manim_explainer/templates/__init__.py`: empty file. Required for `importlib.resources.files()` to locate this subpackage.

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/templates/
git commit -m "feat: bundled Manim CE templates for LLM code generation prompts"
```

---

### Task 11: Pipeline — Scene Generation (DeepSeek)

**Files:**
- Create: `manim_explainer/pipeline/scenegen.py`
- Create: `tests/test_scenegen.py`

- [ ] **Step 1: Write tests**

`tests/test_scenegen.py`:
```python
from unittest.mock import patch
from manim_explainer.models import ScriptSection
from manim_explainer.pipeline.scenegen import generate_scene_code


FAKE_MANIM_CODE = '''\
from manim import *

class Scene01(Scene):
    def construct(self):
        text = Text("Hello")
        self.play(Write(text))
        self.wait(1)
'''


def _make_section():
    return ScriptSection(
        number=1,
        title="Introduction",
        raw_content="[code: hello world example]\nThis is the introduction.",
    )


@patch("manim_explainer.pipeline.scenegen._call_deepseek")
def test_generate_scene_code(mock_call):
    mock_call.return_value = FAKE_MANIM_CODE
    result = generate_scene_code(_make_section(), api_key="test", model="deepseek-chat")
    assert "class Scene01" in result
    assert "from manim import" in result


@patch("manim_explainer.pipeline.scenegen._call_deepseek")
def test_generate_scene_strips_markdown_fences(mock_call):
    mock_call.return_value = f"```python\n{FAKE_MANIM_CODE}\n```"
    result = generate_scene_code(_make_section(), api_key="test", model="deepseek-chat")
    assert "```" not in result
    assert "from manim import" in result


@patch("manim_explainer.pipeline.scenegen._call_deepseek")
def test_prompt_includes_templates(mock_call):
    mock_call.return_value = FAKE_MANIM_CODE
    generate_scene_code(_make_section(), api_key="test", model="deepseek-chat")
    prompt = mock_call.call_args[1]["system_prompt"]
    assert "Manim Community Edition" in prompt
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_scenegen.py -v
```

- [ ] **Step 3: Implement scenegen**

`manim_explainer/pipeline/scenegen.py`:
```python
from __future__ import annotations

import re
from importlib import resources

from manim_explainer.models import ScriptSection
from manim_explainer.pipeline.scriptgen import _call_deepseek


def _load_templates() -> str:
    templates_dir = resources.files("manim_explainer") / "templates"
    parts = []
    for name in ["code_scene.py", "diagram_scene.py", "math_scene.py"]:
        path = templates_dir / name
        parts.append(f"# --- {name} ---\n{path.read_text()}")
    return "\n\n".join(parts)


_SYSTEM_PROMPT_TEMPLATE = """\
You are a Manim Community Edition code generator. Given a scene description with visual directives and narration, produce a single Python file containing one Scene subclass.

Rules:
- Use ONLY Manim Community Edition API (not ManimGL)
- Class name must be Scene{number:02d}
- Include `from manim import *` at the top
- Make animations match the visual directives
- Keep animations simple and clean
- Target roughly {duration_hint} seconds of animation

Here are working examples of Manim CE code for reference:

{templates}
"""


def _strip_fences(text: str) -> str:
    text = re.sub(r"^```python\s*\n", "", text)
    text = re.sub(r"^```\w*\s*\n", "", text)
    text = re.sub(r"\n```\s*$", "", text)
    return text.strip()


def generate_scene_code(
    section: ScriptSection,
    *,
    api_key: str,
    model: str,
    base_url: str = "https://api.deepseek.com",
    error_context: str = "",
) -> str:
    templates = _load_templates()
    word_count = len(section.narration.split())
    duration_hint = max(10, word_count // 2)  # rough: ~2 words/sec

    system_prompt = _SYSTEM_PROMPT_TEMPLATE.format(
        number=section.number,
        duration_hint=duration_hint,
        templates=templates,
    )

    user_prompt = f"Scene {section.number}: {section.title}\n\n{section.raw_content}"
    if error_context:
        user_prompt += f"\n\nPREVIOUS ATTEMPT FAILED with this error. Fix the code:\n{error_context}"

    result = _call_deepseek(
        api_key=api_key,
        model=model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        base_url=base_url,
    )
    return _strip_fences(result)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_scenegen.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/scenegen.py tests/test_scenegen.py
git commit -m "feat: scene code generation via DeepSeek with Manim templates"
```

---

### Task 12: Pipeline — Render (Manim)

**Files:**
- Create: `manim_explainer/pipeline/render.py`
- Create: `tests/test_render.py`

- [ ] **Step 1: Write tests**

`tests/test_render.py`:
```python
from unittest.mock import patch, MagicMock
from pathlib import Path
from manim_explainer.pipeline.render import render_scene, find_scene_class_name, RenderResult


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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_render.py -v
```

- [ ] **Step 3: Implement render**

`manim_explainer/pipeline/render.py`:
```python
from __future__ import annotations

import re
import subprocess
from pathlib import Path

_CLASS_RE = re.compile(r"class\s+(\w+)\s*\(\s*\w*Scene\w*\s*\)")


def find_scene_class_name(code: str) -> str:
    match = _CLASS_RE.search(code)
    return match.group(1) if match else "Scene"


class RenderResult:
    def __init__(self, path: Path | None, error: str = ""):
        self.path = path
        self.error = error
    @property
    def ok(self) -> bool:
        return self.path is not None


def render_scene(
    scene_file: Path,
    output_dir: Path,
    quality: str = "draft",
) -> RenderResult:
    code = scene_file.read_text()
    class_name = find_scene_class_name(code)
    quality_flag = "-ql" if quality == "draft" else "-qh"

    result = subprocess.run(
        [
            "manim", "render",
            quality_flag,
            "--media_dir", str(output_dir.parent),
            str(scene_file),
            class_name,
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return RenderResult(None, error=result.stderr)

    # Find the output video — manim puts it in a subdirectory
    candidates = list(output_dir.rglob(f"{class_name}.mp4")) + list(output_dir.rglob(f"*.mp4"))
    path = candidates[0] if candidates else None
    return RenderResult(path)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_render.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/render.py tests/test_render.py
git commit -m "feat: Manim render pipeline stage"
```

---

### Task 13: Pipeline — Audio (Kokoro TTS)

**Files:**
- Create: `manim_explainer/pipeline/audio.py`
- Create: `tests/test_audio.py`

- [ ] **Step 1: Write tests**

`tests/test_audio.py`:
```python
from unittest.mock import patch, MagicMock
from pathlib import Path
from manim_explainer.pipeline.audio import generate_audio


@patch("manim_explainer.pipeline.audio.KPipeline")
@patch("manim_explainer.pipeline.audio.sf")
def test_generate_audio(mock_sf, mock_pipeline_cls, tmp_path):
    import numpy as np

    # Mock Kokoro pipeline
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_audio.py -v
```

- [ ] **Step 3: Implement audio**

`manim_explainer/pipeline/audio.py`:
```python
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline


def generate_audio(text: str, output_path: Path, voice: str = "af_heart") -> Path | None:
    if not text.strip():
        return None

    lang_code = voice[0] if voice else "a"
    pipeline = KPipeline(lang_code=lang_code)

    chunks = []
    for result in pipeline(text, voice=voice):
        if result.audios is not None:
            chunks.extend(result.audios)

    if not chunks:
        return None

    audio = np.concatenate(chunks)
    sf.write(str(output_path), audio, 24000)
    return output_path
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_audio.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/audio.py tests/test_audio.py
git commit -m "feat: Kokoro TTS audio generation pipeline stage"
```

---

### Task 14: Pipeline — Composite (ffmpeg)

**Files:**
- Create: `manim_explainer/pipeline/composite.py`
- Create: `tests/test_composite.py`

- [ ] **Step 1: Write tests**

`tests/test_composite.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_composite.py -v
```

- [ ] **Step 3: Implement composite**

`manim_explainer/pipeline/composite.py`:
```python
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


def composite_scene(video: Path, audio: Path, output: Path) -> Path | None:
    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(video),
            "-i", str(audio),
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"ffmpeg error compositing {output.name}: {result.stderr[:200]}")
        return None
    return output


def concatenate_scenes(clips: list[Path], output: Path) -> Path | None:
    if not clips:
        return None
    if len(clips) == 1:
        import shutil
        shutil.copy2(clips[0], output)
        return output

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        for clip in clips:
            f.write(f"file '{clip}'\n")
        list_path = f.name

    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_path,
            "-c", "copy",
            str(output),
        ],
        capture_output=True,
        text=True,
    )

    Path(list_path).unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"ffmpeg error concatenating: {result.stderr[:200]}")
        return None
    return output
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_composite.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/composite.py tests/test_composite.py
git commit -m "feat: ffmpeg composite and concatenation pipeline stage"
```

---

### Task 15: Pipeline — Freshness Checker

**Files:**
- Create: `manim_explainer/pipeline/freshness.py`
- Create: `tests/test_freshness.py`

- [ ] **Step 1: Write tests**

`tests/test_freshness.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_freshness.py -v
```

- [ ] **Step 3: Implement freshness checker**

`manim_explainer/pipeline/freshness.py`:
```python
from __future__ import annotations

from pathlib import Path


def is_fresh(output: Path, inputs: list[Path]) -> bool:
    if not output.exists() or not inputs:
        return False
    output_mtime = output.stat().st_mtime
    return all(
        inp.exists() and inp.stat().st_mtime <= output_mtime
        for inp in inputs
    )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_freshness.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/pipeline/freshness.py tests/test_freshness.py
git commit -m "feat: mtime-based freshness checker for pipeline caching"
```

---

### Task 16: `preview` and `generate` Commands (Pipeline Orchestrator)

**Files:**
- Modify: `manim_explainer/cli.py`
- Create: `tests/test_cli_generate.py`

This is the orchestrator that wires all pipeline stages together.

- [ ] **Step 1: Write tests for preview**

`tests/test_cli_generate.py`:
```python
import sys
import json
from pathlib import Path
from unittest.mock import patch
from manim_explainer.cli import main


def run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


FAKE_SCRIPT = """\
## Scene 1: Basics
[code: hello world]
This explains the basics.
"""


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_preview_generates_script(mock_deepseek, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

    run_cli(["init", "test"], monkeypatch)
    note = tmp_path / "note.md"
    note.write_text("Hello world example")
    run_cli(["add", "test", str(note)], monkeypatch)

    mock_deepseek.return_value = FAKE_SCRIPT
    run_cli(["preview", "test"], monkeypatch)

    script_path = tmp_path / ".local" / "manim-explainer" / "test" / "scripts" / "script.md"
    assert script_path.exists()
    assert "## Scene 1" in script_path.read_text()


FAKE_MANIM = "from manim import *\nclass Scene01(Scene):\n    def construct(self):\n        pass"


@patch("manim_explainer.pipeline.composite.subprocess.run")
@patch("manim_explainer.pipeline.audio.KPipeline")
@patch("manim_explainer.pipeline.audio.sf")
@patch("manim_explainer.pipeline.render.subprocess.run")
@patch("manim_explainer.pipeline.scenegen._call_deepseek")
@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_generate_full_pipeline(mock_script, mock_scene, mock_render, mock_sf, mock_tts, mock_ffmpeg, tmp_path, monkeypatch):
    import numpy as np
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

    run_cli(["init", "test"], monkeypatch)
    note = tmp_path / "note.md"
    note.write_text("Hello world example")
    run_cli(["add", "test", str(note)], monkeypatch)

    mock_script.return_value = FAKE_SCRIPT
    mock_scene.return_value = FAKE_MANIM

    # Simulate successful render by creating output file
    def fake_render(*a, **kw):
        from unittest.mock import MagicMock
        video_dir = tmp_path / ".local" / "manim-explainer" / "test" / "media" / "video"
        video_dir.mkdir(parents=True, exist_ok=True)
        (video_dir / "Scene01.mp4").touch()
        return MagicMock(returncode=0, stderr="")
    mock_render.side_effect = fake_render

    mock_pipeline = MagicMock()
    mock_tts.return_value = mock_pipeline
    mock_pipeline.return_value = [MagicMock(audios=[np.zeros(24000, dtype=np.float32)])]

    mock_ffmpeg.return_value = MagicMock(returncode=0, stderr="")

    run_cli(["generate", "test"], monkeypatch)

    # Verify pipeline stages were called
    assert mock_script.called
    assert mock_scene.called
    assert mock_render.called


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_preview_skips_if_fresh(mock_deepseek, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")

    run_cli(["init", "test"], monkeypatch)
    note = tmp_path / "note.md"
    note.write_text("Hello world example")
    run_cli(["add", "test", str(note)], monkeypatch)

    # Write script manually (simulating a previous run)
    script_dir = tmp_path / ".local" / "manim-explainer" / "test" / "scripts"
    script_dir.mkdir(parents=True, exist_ok=True)
    import time
    time.sleep(0.05)
    (script_dir / "script.md").write_text(FAKE_SCRIPT)

    run_cli(["preview", "test"], monkeypatch)
    mock_deepseek.assert_not_called()  # fresh, so skipped
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_cli_generate.py -v
```

- [ ] **Step 3: Implement preview and generate in cli.py**

Add to `manim_explainer/cli.py`:

```python
from manim_explainer.pipeline.collect import collect_learnings
from manim_explainer.pipeline.scriptgen import generate_script
from manim_explainer.pipeline.script_parser import parse_script
from manim_explainer.pipeline.scenegen import generate_scene_code
from manim_explainer.pipeline.render import render_scene
from manim_explainer.pipeline.audio import generate_audio
from manim_explainer.pipeline.composite import composite_scene, concatenate_scenes
from manim_explainer.pipeline.freshness import is_fresh
import time


def _load_manifest(topic_dir: Path) -> dict:
    return json.loads((topic_dir / "manifest.json").read_text())


def cmd_preview(args: argparse.Namespace, cfg: Config) -> None:
    topic_dir = cfg.topic_dir(args.topic)
    if not (topic_dir / "manifest.json").exists():
        print(f"Topic not found: {args.topic}")
        return

    force = getattr(args, "force", False)
    learnings_dir = topic_dir / "learnings"
    script_path = topic_dir / "scripts" / "script.md"
    learning_files = sorted(learnings_dir.glob("*.md"))

    if not learning_files:
        print("No learnings found. Use 'explainer add' first.")
        return

    if not force and is_fresh(script_path, learning_files):
        print(f"Script is up to date: {script_path}")
        return

    learnings = collect_learnings(learnings_dir)
    manifest = _load_manifest(topic_dir)
    model = manifest.get("model") or cfg.deepseek_model

    print("Generating script...")
    script_text = generate_script(
        learnings,
        api_key=cfg.deepseek_api_key,
        model=model,
        base_url=cfg.deepseek_base_url,
    )
    script_path.parent.mkdir(parents=True, exist_ok=True)
    script_path.write_text(script_text)
    print(f"Script written: {script_path}")


def cmd_generate(args: argparse.Namespace, cfg: Config) -> None:
    topic_dir = cfg.topic_dir(args.topic)
    if not (topic_dir / "manifest.json").exists():
        print(f"Topic not found: {args.topic}")
        return

    force = getattr(args, "force", False)
    manifest = _load_manifest(topic_dir)
    quality = args.quality or manifest.get("quality", "draft")
    model = manifest.get("model") or cfg.deepseek_model
    voice = manifest.get("voice", "af_heart")

    # Step 1-2: Collect and generate script (reuse preview logic)
    args_preview = argparse.Namespace(topic=args.topic, force=force)
    cmd_preview(args_preview, cfg)

    script_path = topic_dir / "scripts" / "script.md"
    if not script_path.exists():
        print("No script generated. Aborting.")
        return

    script_text = script_path.read_text()
    sections = parse_script(script_text)
    if not sections:
        print("No scenes found in script. Check script format.")
        return

    scenes_dir = topic_dir / "scenes"
    video_dir = topic_dir / "media" / "video"
    audio_dir = topic_dir / "media" / "audio"
    final_dir = topic_dir / "media" / "final"
    skipped = []

    # Step 3: Generate scene code
    for section in sections:
        scene_file = scenes_dir / f"scene_{section.number:02d}.py"
        if not force and is_fresh(scene_file, [script_path]):
            continue
        print(f"Generating scene {section.number}: {section.title}...")
        try:
            code = generate_scene_code(
                section, api_key=cfg.deepseek_api_key, model=model, base_url=cfg.deepseek_base_url,
            )
            scene_file.write_text(code)
        except Exception as e:
            print(f"  Warning: failed to generate scene {section.number}: {e}")
            skipped.append(section.number)

    # Step 4: Render scenes
    rendered_videos = {}
    for section in sections:
        if section.number in skipped:
            continue
        scene_file = scenes_dir / f"scene_{section.number:02d}.py"
        video_out = video_dir / f"scene_{section.number:02d}.mp4"
        if not scene_file.exists():
            continue
        if not force and is_fresh(video_out, [scene_file]):
            rendered_videos[section.number] = video_out
            continue
        print(f"Rendering scene {section.number}...")
        rr = render_scene(scene_file, video_dir, quality=quality)
        if rr.ok:
            if rr.path != video_out:
                import shutil
                shutil.copy2(rr.path, video_out)
            rendered_videos[section.number] = video_out
        else:
            # Retry: send render error back to DeepSeek for fix
            print(f"  Render failed, retrying with fix...")
            try:
                fixed = generate_scene_code(
                    section, api_key=cfg.deepseek_api_key, model=model, base_url=cfg.deepseek_base_url,
                    error_context=rr.error,
                )
                scene_file.write_text(fixed)
                rr2 = render_scene(scene_file, video_dir, quality=quality)
                if rr2.ok:
                    if rr2.path != video_out:
                        import shutil
                        shutil.copy2(rr2.path, video_out)
                    rendered_videos[section.number] = video_out
                else:
                    print(f"  Warning: scene {section.number} skipped after retry failure")
                    skipped.append(section.number)
            except Exception as e:
                print(f"  Warning: retry failed for scene {section.number}: {e}")
                skipped.append(section.number)

    # Step 5: Generate audio
    audio_files = {}
    for section in sections:
        if section.number in skipped:
            continue
        audio_out = audio_dir / f"scene_{section.number:02d}.wav"
        if not force and is_fresh(audio_out, [script_path]):
            audio_files[section.number] = audio_out
            continue
        print(f"Generating audio for scene {section.number}...")
        try:
            result = generate_audio(section.narration, audio_out, voice=voice)
            if result:
                audio_files[section.number] = result
            else:
                print(f"  Warning: no audio generated for scene {section.number}")
                skipped.append(section.number)
        except Exception as e:
            print(f"  Warning: TTS failed for scene {section.number}: {e}")
            skipped.append(section.number)

    # Step 6: Composite
    combined_clips = []
    for section in sections:
        if section.number in skipped:
            continue
        video = rendered_videos.get(section.number)
        audio = audio_files.get(section.number)
        if not video or not audio:
            continue
        combined = final_dir / f"combined_{section.number:02d}.mp4"
        print(f"Compositing scene {section.number}...")
        result = composite_scene(video, audio, combined)
        if result:
            combined_clips.append(result)
        else:
            skipped.append(section.number)

    if combined_clips:
        topic_slug = Path(args.topic).name
        final_output = final_dir / f"{topic_slug}.mp4"
        print("Concatenating final video...")
        concatenate_scenes(combined_clips, final_output)
        print(f"Done! Final video: {final_output}")
    else:
        print("No scenes rendered successfully.")

    if skipped:
        print(f"Skipped scenes: {sorted(set(skipped))}")
```

Wire into argparse:
```python
p_preview = sub.add_parser("preview", help="Generate script only")
p_preview.add_argument("topic")
p_preview.add_argument("--force", action="store_true")

p_gen = sub.add_parser("generate", help="Full pipeline")
p_gen.add_argument("topic")
p_gen.add_argument("--quality", choices=["draft", "final"], default=None)
p_gen.add_argument("--force", action="store_true")
```

Dispatch:
```python
elif args.command == "preview":
    cmd_preview(args, cfg)
elif args.command == "generate":
    cmd_generate(args, cfg)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_cli_generate.py -v
```

- [ ] **Step 5: Commit**

```bash
git add manim_explainer/cli.py tests/test_cli_generate.py
git commit -m "feat: preview and generate commands — full pipeline orchestration"
```

---

### Task 17: Integration Test

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write end-to-end integration test**

`tests/test_integration.py`:
```python
"""Integration test: init → add → preview with mocked DeepSeek."""
import sys
from unittest.mock import patch
from manim_explainer.cli import main
from manim_explainer.pipeline.script_parser import parse_script


FAKE_SCRIPT = """\
## Scene 1: Getting Started
[code: hello world example]
This is a basic introduction to the topic.

## Scene 2: Going Deeper
[diagram: architecture overview]
Now let's look at how the pieces fit together.
"""


def run_cli(args, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["explainer"] + args)
    return main()


@patch("manim_explainer.pipeline.scriptgen._call_deepseek")
def test_full_preview_flow(mock_deepseek, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    mock_deepseek.return_value = FAKE_SCRIPT

    # Init
    run_cli(["init", "demo/basics"], monkeypatch)
    base = tmp_path / ".local" / "manim-explainer" / "demo" / "basics"
    assert base.exists()

    # Add learnings
    for i, text in enumerate(["Hello world in Python", "Variables and types", "Functions and scope"]):
        f = tmp_path / f"note_{i}.md"
        f.write_text(text)
        run_cli(["add", "demo/basics", str(f)], monkeypatch)

    learnings = sorted((base / "learnings").glob("*.md"))
    assert len(learnings) == 3

    # List
    run_cli(["list"], monkeypatch)

    # Preview
    run_cli(["preview", "demo/basics"], monkeypatch)
    script = (base / "scripts" / "script.md").read_text()
    sections = parse_script(script)
    assert len(sections) == 2
    assert sections[0].title == "Getting Started"
    assert len(sections[0].directives) == 1
    assert sections[0].directives[0].type == "code"
```

- [ ] **Step 2: Run integration test**

```bash
pytest tests/test_integration.py -v
```
Expected: PASS.

- [ ] **Step 3: Run full test suite**

```bash
pytest tests/ -v
```
Expected: all PASS.

- [ ] **Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration test for init → add → preview flow"
```

---

### Task 18: Add .gitignore and Final Cleanup

**Files:**
- Create: `.gitignore`

- [ ] **Step 1: Create .gitignore**

```gitignore
.venv/
__pycache__/
*.egg-info/
dist/
build/
.local/
*.pyc
.pytest_cache/
```

- [ ] **Step 2: Commit**

```bash
git add .gitignore
git commit -m "chore: add .gitignore"
```

- [ ] **Step 3: Final verification**

```bash
source .venv/bin/activate
explainer --help
explainer init test-demo
echo "Python basics: variables hold values" | explainer add test-demo
explainer list
ls -la .local/manim-explainer/test-demo/
rm -rf .local/manim-explainer/test-demo
```

Expected: all commands work, directory structure is correct.
