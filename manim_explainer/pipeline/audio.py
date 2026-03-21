from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline


def generate_audio(text: str, output_path: Path, voice: str = "af_heart") -> Path | None:
    if not text.strip():
        return None

    lang_code = voice[0] if voice else "a"
    pipeline = KPipeline(lang_code=lang_code)

    chunks = []
    for result in pipeline(text, voice=voice):
        if result.audios is not None:
            chunks.extend(result.audios)

    if not chunks:
        return None

    audio = np.concatenate(chunks)
    sf.write(str(output_path), audio, 24000)
    return output_path
