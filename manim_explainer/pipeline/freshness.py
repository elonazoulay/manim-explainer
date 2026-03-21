from __future__ import annotations

from pathlib import Path


def is_fresh(output: Path, inputs: list[Path]) -> bool:
    if not output.exists() or not inputs:
        return False
    output_mtime = output.stat().st_mtime
    return all(
        inp.exists() and inp.stat().st_mtime <= output_mtime
        for inp in inputs
    )
