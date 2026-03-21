---
name: explain
description: Generate or iterate on an explainer video. Usage: /explain <topic> [preview|generate|edit] [--quality draft|final] [--force]
---

The user wants to work with their explainer video pipeline.

## Parse the arguments

- First arg: topic path (e.g. `python/async`)
- Second arg (optional): action — `preview` (default), `generate`, or `edit`
- `--quality draft|final` — rendering quality (default: draft)
- `--force` — regenerate even if cached

## Actions

### preview (default)
Generate just the narration script, no rendering. Good for reviewing before committing to a full render.

```bash
explainer preview <topic> [--force]
```

After running, read the generated script and present it to the user:
```bash
cat .local/manim-explainer/<topic>/scripts/script.md
```

Ask if they want to:
- Edit specific scenes (you can edit the script directly)
- Regenerate with `--force`
- Proceed to full generation with `/explain <topic> generate`

### generate
Full pipeline: script, Manim scenes, render, TTS audio, composite.

```bash
explainer generate <topic> [--quality draft|final] [--force]
```

After running, report:
- Where the final video is: `.local/manim-explainer/<topic>/media/final/<slug>.mp4`
- Any skipped scenes
- Suggest opening the video to review

### edit
Interactive editing of the generated script. Read the script file, let the user make changes, then they can re-run generate.

1. Read the current script:
   ```bash
   cat .local/manim-explainer/<topic>/scripts/script.md
   ```

2. Present the scenes to the user and ask what to change.

3. Edit the script file directly using the Edit tool — this is the key iteration loop. The user can refine narration, add/remove visual directives, reorder scenes.

4. After editing, remind them to run `/explain <topic> generate` to re-render. Since the script was manually edited (newer mtime), the pipeline will skip script regeneration and use their edits.

## Important

- The script at `scripts/script.md` is the source of truth. Manual edits are preserved — the pipeline respects mtime-based caching.
- If the user adds new learnings and wants them incorporated, they should use `--force` to regenerate the script.
- Scene format uses `## Scene N: Title` headers with `[type: description]` visual directives.
