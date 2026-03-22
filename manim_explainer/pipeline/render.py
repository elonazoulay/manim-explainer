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

    candidates = list(output_dir.rglob(f"{class_name}.mp4")) + list(output_dir.rglob(f"*.mp4"))
    path = candidates[0] if candidates else None
    return RenderResult(path)


class StillResult:
    def __init__(self, path: Path | None, error: str = ""):
        self.path = path
        self.error = error

    @property
    def ok(self) -> bool:
        return self.path is not None


def render_still(
    scene_file: Path,
    output_dir: Path,
) -> StillResult:
    """Render only the last frame of a scene as a PNG image."""
    code = scene_file.read_text()
    class_name = find_scene_class_name(code)

    result = subprocess.run(
        [
            "manim", "render",
            "-ql",
            "--save_last_frame",
            "--media_dir", str(output_dir.parent),
            str(scene_file),
            class_name,
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return StillResult(None, error=result.stderr)

    candidates = (
        list(output_dir.rglob(f"{class_name}.png"))
        + list(output_dir.rglob("*.png"))
    )
    path = candidates[0] if candidates else None
    return StillResult(path)
