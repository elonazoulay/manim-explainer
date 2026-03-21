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
