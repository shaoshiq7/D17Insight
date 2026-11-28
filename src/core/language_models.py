"""Lazy provider loading keeps offline preparation independent of LLM SDKs."""

import importlib
import os
from pathlib import Path
import yaml


class LanguageModelManager:
    def __init__(self, config_path=None):
        self.path = Path(
            config_path
            or Path(__file__).resolve().parents[2] / "config/agent_models.yaml"
        )
        self.config = yaml.safe_load(self.path.read_text(encoding="utf-8"))

    def create_model(self, role):
        item = self.config.get("agents", {}).get(role, self.config["default"])
        provider = item["provider"]
        classes = {
            "openai": ("langchain_openai", "ChatOpenAI"),
            "anthropic": ("langchain_anthropic", "ChatAnthropic"),
            "google": ("langchain_google_genai", "ChatGoogleGenerativeAI"),
            "ollama": ("langchain_ollama", "ChatOllama"),
        }
        if provider not in classes:
            raise ValueError(f"Unsupported active provider: {provider}")
        module, name = classes[provider]
        config = {
            k: os.path.expandvars(str(v)) if isinstance(v, str) else v
            for k, v in item["model_config"].items()
        }
        if not config.get("model") or "${" in config["model"]:
            raise ValueError("Set DATAGEN_MODEL to a model available to your account")
        return getattr(importlib.import_module(module), name)(**config)
