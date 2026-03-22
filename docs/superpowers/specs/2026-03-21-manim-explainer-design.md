# Manim Explainer — Design Spec

An evolving knowledge base that renders as narrated Manim videos. Learnings accumulate over time from sessions, files, URLs, or external tools. When ready, the tool synthesizes them into an animated, narrated explainer video.

## Data Model

### Directory Structure

```
.local/manim-explainer/
  <topic/subtopic/...>/          # arbitrary nesting via directories
    manifest.json                # topic metadata, section ordering, config
    learnings/
      001-<slug>.md              # individual entries (YAML frontmatter + markdown)
    scripts/
      script.md                  # DeepSeek-generated narration script (editable)
    scenes/
      scene_01.py                # Generated Manim scene files
    media/
      audio/                     # Kokoro TTS output (per scene)
      video/                     # Manim rendered output (per scene)
      final/                     # Composited final video
```

**Rule:** Any directory containing a `manifest.json` is a topic. Nesting is free-form. Each topic generates independently — no automatic roll-up from parent directories.

### Learning Entry Format

```markdown
---
added: 2026-03-21
source: session
tags: [async, python]
---

Content here — code snippets, explanations, observations, links.
```

### manifest.json

```json
{
  "name": "Python Async",
  "description": "How asyncio works under the hood",
  "created": "2026-03-21",
  "voice": "af_heart",
  "quality": "draft",
  "sections": []
}
```

`sections` is initially empty — populated during generation to record which learnings mapped to which scenes. `voice` and `quality` are generation defaults, overridable via CLI flags.

## CLI Interface

Entry point: `explainer` (installed via pip/setuptools or run as `python -m manim_explainer`).

### Commands

| Command | Description |
|---|---|
| `explainer init <topic/path>` | Create directory structure + empty manifest |
| `explainer add <topic/path> [--source TYPE] [--tags t1,t2] [FILE]` | Add a learning entry. Reads from FILE or stdin |
| `explainer list [topic/path]` | Show topics tree with learning counts |
| `explainer preview <topic/path>` | Generate script only (no render) for review/editing |
| `explainer generate <topic/path> [--quality draft|final]` | Full pipeline: script → scenes → render → audio → composite |

### `explainer add` Details

- `--source`: metadata label, one of `session`, `file`, `url`, `manual` (default: `manual`). This is stored in frontmatter only — no fetching or special behavior.
- `--tags`: comma-separated tags for filtering
- If FILE is provided, reads content from that file; otherwise reads from stdin until EOF (suitable for piping)
- Auto-numbers entries (001, 002, ...) and slugifies the first line for the filename

### `explainer generate` Pipeline

Each step is independent and resumable. Use `--force` to bypass caching and regenerate everything.

**Freshness rule:** each stage checks if its output is newer than its inputs. If so, it is skipped. Inputs per stage:

1. **Collect** — read all `learnings/*.md`, sorted by number. Inputs: the `learnings/` directory.
2. **Script** — send learnings to DeepSeek → write `scripts/script.md`. Inputs: `learnings/*.md`. Skipped if `script.md` is newer than all learning files. Manual edits to `script.md` are preserved (the file's mtime makes it "newer").
3. **Scenes** — send each script section to DeepSeek for Manim code generation → write `scenes/scene_XX.py`. Inputs: `scripts/script.md`.
4. **Render** — run `manim render -ql` (draft) or `-qh` (final) on each scene file → `media/video/scene_XX.mp4`. Inputs: `scenes/scene_XX.py`.
5. **Audio** — run Kokoro TTS on each scene's narration text → `media/audio/scene_XX.wav`. Inputs: `scripts/script.md`.
6. **Composite** — ffmpeg combines video + audio per scene, then concatenates all → `media/final/<topic-slug>.mp4`. Inputs: all files in `media/video/` and `media/audio/`.

Steps 4 and 5 are independent and can run in parallel.

**Error handling:** All stages print errors and continue to the next item where possible. DeepSeek API errors are retried once after a short delay. Manim render failures are sent back to DeepSeek for one fix attempt, then skipped. TTS or ffmpeg failures skip that scene with a warning. A summary of skipped scenes is printed at the end.

## DeepSeek Integration

Uses the `openai` Python SDK pointed at `https://api.deepseek.com` with `DEEPSEEK_API_KEY` env var. No abstraction layers.

### Script Generation Prompt

Input: all learning entries concatenated with separators.

Output format — a structured markdown script where each scene has a header, one or more visual annotations on their own lines, and narration paragraphs. The parser splits on `## Scene N:` headers. Within each scene, lines matching `[type: ...]` are visual directives; all other text is narration (sent to TTS).

```markdown
## Scene 1: Introduction to Async
[code: asyncio.gather example from learnings]
Python's asyncio.gather lets you run multiple coroutines concurrently.
This is different from parallelism — everything runs on a single thread.

[highlight: the await keyword]
Notice how each coroutine must be awaited...

## Scene 2: How the Event Loop Works
[diagram: event loop with task queue and callbacks]
Under the hood, the event loop maintains a queue of tasks...

[math: O(n) complexity of task scheduling]
The scheduling overhead is linear in the number of pending tasks.
```

Visual directive types:
- `[code: ...]` — show/animate code
- `[diagram: ...]` — draw a diagram
- `[math: ...]` — render LaTeX formula
- `[highlight: ...]` — highlight specific code/element

Multiple directives per scene are allowed. Each directive applies to the narration text that follows it until the next directive or scene boundary.

### Manim Code Generation Prompt

Input: one script section + a bundled set of working Manim code examples (shipped with the tool in `manim_explainer/templates/`). These templates cover common patterns: code display, diagrams, LaTeX, transitions.

Output: a complete Manim Community Edition `Scene` subclass. The prompt specifies Manim CE to avoid API confusion with ManimGL.

**DeepSeek model:** Uses `deepseek-chat` by default. Configurable via `DEEPSEEK_MODEL` env var or `model` field in `manifest.json`.

**Error recovery:** If `manim render` fails, the error is sent back to DeepSeek for one fix attempt. If still broken, the scene is skipped with a warning.

## TTS with Kokoro

- Library: `kokoro` Python package
- Narration text extracted per scene from `scripts/script.md`
- Output: one `.wav` file per scene in `media/audio/`
- Voice configurable in `manifest.json` (default: `af_heart`)

## Video Composition

- **Per-scene:** ffmpeg merges `media/video/scene_XX.mp4` + `media/audio/scene_XX.wav`, padding shorter stream
- **Final:** all scene clips concatenated → `media/final/<topic-slug>.mp4`
- Subtitles: v1 does not include subtitle support. Future enhancement.

## Topic Path Resolution

All topic paths are resolved relative to `.local/manim-explainer/` in the current working directory. For example, `explainer init python/async` creates `.local/manim-explainer/python/async/`.

## Quality Levels

- `draft` — Manim renders at `-ql` (480p, 15fps). Fast iteration.
- `final` — Manim renders at `-qh` (1080p, 60fps). For sharing.

Set in `manifest.json` or overridden with `--quality` flag.

## Dependencies

- **Python packages:** `manim` (Community Edition), `kokoro`, `openai`, `python-frontmatter`
- **System tools:** `ffmpeg`
- **Environment:** `DEEPSEEK_API_KEY` (required), `DEEPSEEK_MODEL` (optional, default `deepseek-chat`)

## File Layout (source code)

```
manim_explainer/
  __init__.py
  cli.py              # argparse CLI entry point
  config.py           # paths, env vars, defaults
  pipeline/
    __init__.py
    collect.py         # read learnings
    scriptgen.py       # DeepSeek script generation
    scenegen.py        # DeepSeek Manim code generation
    render.py          # Manim rendering
    audio.py           # Kokoro TTS
    composite.py       # ffmpeg composition
  models.py            # dataclasses for Learning, Manifest, ScriptSection
  templates/           # bundled Manim code examples for LLM prompts
    code_scene.py
    diagram_scene.py
    math_scene.py
```

## Testing

- Unit tests with pytest for each pipeline stage (mock DeepSeek calls)
- Integration test: `init` → `add` sample learnings → `preview` → verify script structure
- Manual smoke test: full `generate` on a small topic with 2-3 learnings
