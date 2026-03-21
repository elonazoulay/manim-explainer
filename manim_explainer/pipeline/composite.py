from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


def composite_scene(video: Path, audio: Path, output: Path) -> Path | None:
    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(video),
            "-i", str(audio),
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"ffmpeg error compositing {output.name}: {result.stderr[:200]}")
        return None
    return output


def concatenate_scenes(clips: list[Path], output: Path) -> Path | None:
    if not clips:
        return None
    if len(clips) == 1:
        import shutil
        shutil.copy2(clips[0], output)
        return output

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        for clip in clips:
            f.write(f"file '{clip}'\n")
        list_path = f.name

    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_path,
            "-c", "copy",
            str(output),
        ],
        capture_output=True,
        text=True,
    )

    Path(list_path).unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"ffmpeg error concatenating: {result.stderr[:200]}")
        return None
    return output
