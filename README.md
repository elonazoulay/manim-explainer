# Overview

Create a python based manim and whisper (local) video explainer,
it will generate content to explain a codebase or set of notes (arxiv papers for example, in pdf or markdown or html).

It will save the multimedia to a directory like .local/manim-explainer so I can revise and extend the video as my learning of whatever the subject is evolves.

For any llm based calls, use the deepseek api and consult the deepseek tools mcp and any search you have of the https://api-docs.deepseek.com/guides/thinking_mode and related pages website for api docs to leverage it's abilities. Set DEEPSEEK_API_KEY in your environment.


---

I have whisper-cli:
import subprocess

def transcribe(audio_path: str) -> str:
    result = subprocess.run([
        "whisper-cli",
        "--model", "${HOME}/.cache/whisper.cpp/ggml-base.en.bin",
        "--output-txt",
        "--output-dir", "/tmp",  # writes .txt file here
        audio_path
    ], capture_output=True, text=True)
    
    # Read the output txt file
    txt_path = audio_path.rsplit(".", 1)[0] + ".txt"
    with open(txt_path) as f:
        return f.read().strip()

# Usage
text = transcribe("my_audio.mp3")
print(text)

---
