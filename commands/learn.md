---
name: learn
description: Save learnings from this session to a topic. Usage: /learn <topic> [--tags tag1,tag2]
---

The user wants to save learnings from the current conversation to their explainer knowledge base.

## Your job

1. Parse the arguments. The first argument is the topic path (e.g. `python/async`, `math/eigenvalues`). Optional `--tags` flag.

2. If the topic doesn't exist yet, initialize it:
   ```bash
   explainer init <topic>
   ```

3. Review the conversation and extract the key insights, code patterns, or conceptual understanding the user gained. Write a concise but complete summary — this will become the narration source for a future explainer video.

4. Save the learning by piping the content to the CLI:
   ```bash
   echo '<learning content>' | explainer add <topic> --source session --tags <tags>
   ```
   Use `--source session` since this comes from a conversation.

5. Confirm what was saved and remind the user they can:
   - Add more learnings with `/learn <topic>`
   - Preview the script with `/explain <topic> preview`
   - Generate the video with `/explain <topic> generate`

## Guidelines for extracting learnings

- Focus on what the user actually learned or found valuable, not boilerplate
- Include code snippets if they were central to the learning
- Keep it conversational — this becomes narration for an explainer video
- One learning per invocation is fine; the user can run `/learn` multiple times
- If the conversation covered multiple distinct topics, ask which to save (or save each separately)
