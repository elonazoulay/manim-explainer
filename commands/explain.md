---
name: explain
description: Generate or iterate on an explainer. Usage: /explain <topic> [preview|generate|edit] [--video] [--quality draft|final] [--force]
---

The user wants to work with their explainer pipeline.

## Parse the arguments

- First arg: topic path (e.g. `python/async`)
- Second arg (optional): action — `preview` (default), `generate`, or `edit`
- `--video` — also render a full video and link it from the slides (slow, disk-heavy — only on request)
- `--quality draft|final` — video rendering quality (default: draft, only relevant with --video)
- `--force` — regenerate even if cached

## Actions

### preview (default)
Generate just the narration script, no rendering. Fast — good for reviewing before committing.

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
- Proceed to slides with `/explain <topic> generate`

### generate (default: slides with audio)
Default: generates HTML slides at `media/slides/index.html` with:
- Per-section audio narration (Kokoro TTS)
- Manim still frames only for `[diagram]`/`[animation]` sections — code and math sections skip Manim entirely
- KaTeX for math rendering in the browser
- Prism.js syntax-highlighted scene code

```bash
explainer generate <topic> [--force]
```

With `--video`: also renders a full composited video and links it from the slides.

```bash
explainer generate <topic> --video [--quality draft|final] [--force]
```

After running, report:
- Slides location: `.local/manim-explainer/<topic>/media/slides/index.html`
- Video location (if --video): `.local/manim-explainer/<topic>/media/final/<slug>.mp4`
- Any skipped scenes
- Suggest opening the slides in a browser: `open .local/manim-explainer/<topic>/media/slides/index.html`

### edit
Interactive editing of the generated script.

1. Read the current script:
   ```bash
   cat .local/manim-explainer/<topic>/scripts/script.md
   ```

2. Present the scenes to the user and ask what to change.

3. Edit the script file directly using the Edit tool. The user can refine narration, add/remove visual directives, reorder scenes, change `[code:]` to `[diagram:]` etc.

4. After editing, remind them to run `/explain <topic> generate` to re-render. Since the script was manually edited (newer mtime), the pipeline will skip script regeneration and use their edits.

## Important

- **Default is fast** — code/math sections skip Manim entirely. Only `[diagram]`, `[animation]`, `[graph]`, `[chart]`, `[visual]` directives trigger Manim still-frame rendering.
- **`--video` is slow and disk-heavy** — only suggest it when the user explicitly asks for a video.
- The script at `scripts/script.md` is the source of truth. Manual edits are preserved via mtime-based caching.
- If the user adds new learnings and wants them incorporated, use `--force` to regenerate the script.
- Scene format: `## Scene N: Title` headers with `[type: description]` visual directives.
