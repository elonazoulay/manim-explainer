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
from manim_explainer.pipeline.collect import collect_learnings
from manim_explainer.pipeline.scriptgen import generate_script
from manim_explainer.pipeline.script_parser import parse_script
from manim_explainer.pipeline.scenegen import generate_scene_code
from manim_explainer.pipeline.render import render_scene, render_still
from manim_explainer.pipeline.audio import generate_audio
from manim_explainer.pipeline.composite import composite_scene, concatenate_scenes
from manim_explainer.pipeline.freshness import is_fresh
from manim_explainer.pipeline.slides import build_slides, needs_manim_render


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
        "media/images",
        "media/slides",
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
    with_video = getattr(args, "video", False)
    manifest = _load_manifest(topic_dir)
    quality = args.quality or manifest.get("quality", "draft")
    model = manifest.get("model") or cfg.deepseek_model
    voice = manifest.get("voice", "af_heart")
    topic_name = manifest.get("name", Path(args.topic).name)
    topic_slug = Path(args.topic).name

    # Step 1-2: Generate script
    args_preview = argparse.Namespace(topic=args.topic, force=force)
    cmd_preview(args_preview, cfg)

    script_path = topic_dir / "scripts" / "script.md"
    if not script_path.exists():
        print("No script generated. Aborting.")
        return

    sections = parse_script(script_path.read_text())
    if not sections:
        print("No scenes found in script. Check script format.")
        return

    scenes_dir = topic_dir / "scenes"
    images_dir = topic_dir / "media" / "images"
    audio_dir = topic_dir / "media" / "audio"
    slides_dir = topic_dir / "media" / "slides"
    video_dir = topic_dir / "media" / "video"
    final_dir = topic_dir / "media" / "final"
    for d in [images_dir, audio_dir, slides_dir, video_dir, final_dir]:
        d.mkdir(parents=True, exist_ok=True)

    skipped: list[int] = []

    # Step 3: Generate scene code (for all sections — used both for Manim and as code display)
    scene_codes: dict[int, str] = {}
    for section in sections:
        scene_file = scenes_dir / f"scene_{section.number:02d}.py"
        if not force and is_fresh(scene_file, [script_path]) and scene_file.exists():
            scene_codes[section.number] = scene_file.read_text()
            continue
        print(f"Generating scene code {section.number}: {section.title}...")
        try:
            code = generate_scene_code(
                section, api_key=cfg.deepseek_api_key, model=model, base_url=cfg.deepseek_base_url,
            )
            scene_file.write_text(code)
            scene_codes[section.number] = code
        except Exception as e:
            print(f"  Warning: failed to generate scene {section.number}: {e}")
            skipped.append(section.number)

    # Step 4: Render still frames (only for diagram/animation sections)
    still_images: dict[int, Path] = {}
    for section in sections:
        if section.number in skipped:
            continue
        if not needs_manim_render(section):
            continue  # code/math sections don't need Manim
        scene_file = scenes_dir / f"scene_{section.number:02d}.py"
        img_out = images_dir / f"scene_{section.number:02d}.png"
        if not scene_file.exists():
            continue
        if not force and is_fresh(img_out, [scene_file]):
            still_images[section.number] = img_out
            continue
        print(f"Rendering still frame {section.number}...")
        sr = render_still(scene_file, images_dir)
        if sr.ok:
            import shutil
            if sr.path != img_out:
                shutil.copy2(sr.path, img_out)
            still_images[section.number] = img_out
        else:
            print(f"  Still render failed, retrying with fix...")
            try:
                fixed = generate_scene_code(
                    section, api_key=cfg.deepseek_api_key, model=model, base_url=cfg.deepseek_base_url,
                    error_context=sr.error,
                )
                scene_file.write_text(fixed)
                scene_codes[section.number] = fixed
                sr2 = render_still(scene_file, images_dir)
                if sr2.ok:
                    import shutil
                    if sr2.path != img_out:
                        shutil.copy2(sr2.path, img_out)
                    still_images[section.number] = img_out
                else:
                    print(f"  Warning: still frame {section.number} skipped after retry")
            except Exception as e:
                print(f"  Warning: retry failed for scene {section.number}: {e}")

    # Step 5: Generate audio
    audio_files: dict[int, Path] = {}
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
        except Exception as e:
            print(f"  Warning: TTS failed for scene {section.number}: {e}")

    # Step 6: Build HTML slides (always)
    slides_path = build_slides(
        sections,
        images=still_images,
        audio_files=audio_files,
        scene_codes=scene_codes,
        output_dir=slides_dir,
        topic_name=topic_name,
    )
    print(f"Slides: {slides_path}")

    # Step 7: Optional full video pipeline
    final_video: Path | None = None
    if with_video:
        rendered_videos: dict[int, Path] = {}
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
            print(f"Rendering video scene {section.number}...")
            rr = render_scene(scene_file, video_dir, quality=quality)
            if rr.ok:
                import shutil
                if rr.path != video_out:
                    shutil.copy2(rr.path, video_out)
                rendered_videos[section.number] = video_out
            else:
                print(f"  Warning: video render failed for scene {section.number}")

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

        if combined_clips:
            final_video = final_dir / f"{topic_slug}.mp4"
            print("Concatenating final video...")
            concatenate_scenes(combined_clips, final_video)
            print(f"Video: {final_video}")

        # Rebuild slides with video link
        if final_video and final_video.exists():
            build_slides(
                sections,
                images=still_images,
                audio_files=audio_files,
                scene_codes=scene_codes,
                output_dir=slides_dir,
                topic_name=topic_name,
                video_path=final_video,
            )

    if skipped:
        print(f"Skipped scenes: {sorted(set(skipped))}")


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

    p_preview = sub.add_parser("preview", help="Generate script only")
    p_preview.add_argument("topic")
    p_preview.add_argument("--force", action="store_true")

    p_gen = sub.add_parser("generate", help="Generate slides with audio (default). Use --video for full video.")
    p_gen.add_argument("topic")
    p_gen.add_argument("--quality", choices=["draft", "final"], default=None)
    p_gen.add_argument("--force", action="store_true")
    p_gen.add_argument("--video", action="store_true", help="Also render full video and link from slides")

    args = parser.parse_args()
    cfg = Config()

    if args.command == "init":
        cmd_init(args, cfg)
    elif args.command == "add":
        cmd_add(args, cfg)
    elif args.command == "list":
        cmd_list(args, cfg)
    elif args.command == "preview":
        cmd_preview(args, cfg)
    elif args.command == "generate":
        cmd_generate(args, cfg)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
