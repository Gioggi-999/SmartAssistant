"""Configuration loading.

Defaults live here as dataclass field values. `config.yaml` (if present) overrides
them, and a couple of things come from the environment / `.env`.
"""

from __future__ import annotations

import dataclasses
import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from dotenv import load_dotenv


@dataclass
class OllamaConfig:
    model: str = "llama3.2:3b"
    host: str = "http://localhost:11434"
    num_ctx: int = 4096
    num_predict: int = 400
    think: bool = False   # let "thinking" models reason first (slower, longer)


@dataclass
class ClaudeConfig:
    model: str = "claude-sonnet-5"
    max_tokens: int = 1000


@dataclass
class BrainConfig:
    provider: str = "ollama"
    temperature: float = 0.4          # Ollama only; current Claude models ignore it
    history_turns: int = 6            # past exchanges to resend within a session
    ollama: OllamaConfig = field(default_factory=OllamaConfig)
    claude: ClaudeConfig = field(default_factory=ClaudeConfig)


@dataclass
class PersonaConfig:
    name: str = "Jarvis"
    user_name: str = ""              # how it addresses you; "" -> "sir"


@dataclass
class DatabaseConfig:
    path: str = "data/conversations.db"


@dataclass
class Config:
    brain: BrainConfig = field(default_factory=BrainConfig)
    persona: PersonaConfig = field(default_factory=PersonaConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    anthropic_api_key: str = ""

    @classmethod
    def load(cls, path: str | None = None) -> "Config":
        load_dotenv()

        raw: dict = {}
        candidate = path or os.environ.get("SMARTASSISTANT_CONFIG", "config.yaml")
        cfg_path = Path(candidate)
        if cfg_path.is_file():
            raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}

        brain_raw = raw.get("brain", {}) or {}
        return cls(
            brain=BrainConfig(
                provider=brain_raw.get("provider", "ollama"),
                temperature=brain_raw.get("temperature", 0.4),
                history_turns=brain_raw.get("history_turns", 6),
                ollama=_build(OllamaConfig, brain_raw.get("ollama")),
                claude=_build(ClaudeConfig, brain_raw.get("claude")),
            ),
            persona=_build(PersonaConfig, raw.get("persona")),
            database=_build(DatabaseConfig, raw.get("database")),
            anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
        )


def _build(cls, overrides):
    """Build a dataclass from a dict, ignoring unknown keys."""
    names = {f.name for f in dataclasses.fields(cls)}
    clean = {k: v for k, v in (overrides or {}).items() if k in names}
    return cls(**clean)
