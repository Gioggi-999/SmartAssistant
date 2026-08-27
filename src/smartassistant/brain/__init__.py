"""Brain backends and the factory that picks one from config."""

from __future__ import annotations

from .base import Brain, BrainError

__all__ = ["Brain", "BrainError", "build_brain"]


def build_brain(config) -> Brain:
    """Create the brain named by `config.brain.provider`."""
    provider = config.brain.provider.lower().strip()

    if provider == "ollama":
        from .ollama_brain import OllamaBrain

        return OllamaBrain(config.brain.ollama, config.brain.temperature)

    if provider == "claude":
        from .claude_brain import ClaudeBrain

        return ClaudeBrain(
            config.brain.claude,
            config.brain.temperature,
            config.anthropic_api_key,
        )

    raise BrainError(
        f"Unknown brain provider {config.brain.provider!r}. Use 'ollama' or 'claude'."
    )
