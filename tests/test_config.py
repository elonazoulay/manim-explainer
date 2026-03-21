import os
from pathlib import Path
from manim_explainer.config import Config


def test_base_dir_default(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cfg = Config()
    assert cfg.base_dir == tmp_path / ".local" / "manim-explainer"


def test_topic_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cfg = Config()
    assert cfg.topic_dir("python/async") == cfg.base_dir / "python" / "async"


def test_deepseek_api_key(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    cfg = Config()
    assert cfg.deepseek_api_key == "test-key"


def test_deepseek_model_default(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_MODEL", raising=False)
    cfg = Config()
    assert cfg.deepseek_model == "deepseek-chat"


def test_deepseek_model_override(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-reasoner")
    cfg = Config()
    assert cfg.deepseek_model == "deepseek-reasoner"
