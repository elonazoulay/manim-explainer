---
name: explainer
description: Use when the user wants to save learnings, capture insights from a session, generate explainer videos, or iterate on narration scripts. Triggers on phrases like "save this learning", "remember this", "add to my notes", "explain this topic", "generate a video", "update my explainer", or when the user mentions their manim-explainer knowledge base.
---

# Manim Explainer Skill

You have access to the `explainer` CLI tool for managing an evolving knowledge base that renders as narrated Manim videos.

## Available commands

| Command | What it does |
|---------|-------------|
| `explainer init <topic/path>` | Create a new topic (supports nesting: `python/async`) |
| `explainer add <topic> [--source TYPE] [--tags t1,t2] [FILE]` | Add a learning entry (reads from FILE or stdin) |
| `explainer list` | Show all topics with learning counts |
| `explainer preview <topic> [--force]` | Generate narration script only |
| `explainer generate <topic> [--quality draft\|final] [--force]` | Full pipeline: script, scenes, render, audio, composite |

## Slash commands

The user also has these slash commands available:
- `/learn <topic>` — extract and save learnings from the current conversation
- `/explain <topic> [preview|generate|edit]` — work with the video pipeline
- `/learnings [topic]` — browse the knowledge base

## How to help

### When the user wants to save learnings
Extract the key insights from the conversation. Write them as clear, conversational text — this becomes narration for an explainer video. Pipe it to `explainer add`:

```bash
explainer init <topic>  # if new
echo '<content>' | explainer add <topic> --source session --tags <relevant,tags>
```

### When the user wants to iterate on a video
The iteration loop is:
1. `explainer preview <topic>` — generates the script
2. Read and review `scripts/script.md` with the user
3. Edit the script directly (the Edit tool works on these files)
4. `explainer generate <topic>` — renders with the edited script
5. Review output, repeat

Manual edits to `script.md` are preserved — the pipeline checks mtimes and skips regeneration if the script is newer than the learnings.

### Script format
The script uses structured markdown:
```markdown
## Scene 1: Title
[code: description of what to show]
Narration text explaining the concept.

[diagram: description of diagram]
More narration here.
```

Visual directive types: `[code: ...]`, `[diagram: ...]`, `[math: ...]`, `[highlight: ...]`

### Where things live
All data is under `.local/manim-explainer/<topic>/`:
- `learnings/` — accumulated markdown entries
- `scripts/script.md` — generated/edited narration script
- `scenes/` — generated Manim Python files
- `media/final/` — output video

## Environment
Requires `DEEPSEEK_API_KEY` env var for script/scene generation.
