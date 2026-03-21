from __future__ import annotations

import os
from pathlib import Path


class Config:
    def __init__(self) -> None:
        self.base_dir = Path.cwd() / ".local" / "manim-explainer"
        self.deepseek_api_key = os.environ.get("DEEPSEEK_API_KEY", "")
        self.deepseek_model = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
        self.deepseek_base_url = "https://api.deepseek.com"

    def topic_dir(self, topic_path: str) -> Path:
        return self.base_dir / topic_path
