---
name: learnings
description: List explainer topics and their learnings. Usage: /learnings [topic]
---

The user wants to see their explainer knowledge base.

## Without a topic argument

List all topics:
```bash
explainer list
```

## With a topic argument

Show the learnings in that specific topic:
```bash
ls .local/manim-explainer/<topic>/learnings/
```

Then read and summarize each learning file briefly so the user can see what's accumulated:
```bash
cat .local/manim-explainer/<topic>/learnings/*.md
```

Present a concise summary showing:
- Number of learnings
- Date each was added
- First line / title of each
- Tags if any
- Whether a script/video has been generated (check if `scripts/script.md` and `media/final/` contain files)
