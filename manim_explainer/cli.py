from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import frontmatter as fm

from manim_explainer.config import Config
from manim_explainer.models import Manifest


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


def main() -> None:
    parser = argparse.ArgumentParser(prog="explainer", description="Manim Explainer")
    sub = parser.add_subparsers(dest="command")

    p_init = sub.add_parser("init", help="Initialize a new topic")
    p_init.add_argument("topic", help="Topic path (e.g. python/async)")

    p_add = sub.add_parser("add", help="Add a learning entry")
    p_add.add_argument("topic", help="Topic path")
    p_add.add_argument("file", nargs="?", default=None, help="File to read content from")
    p_add.add_argument("--source", default="manual", choices=["session", "file", "url", "manual"])
    p_add.add_argument("--tags", default="", help="Comma-separated tags")

    p_list = sub.add_parser("list", help="List topics")

    args = parser.parse_args()
    cfg = Config()

    if args.command == "init":
        cmd_init(args, cfg)
    elif args.command == "add":
        cmd_add(args, cfg)
    elif args.command == "list":
        cmd_list(args, cfg)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
