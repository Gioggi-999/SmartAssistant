"""Claude API backend, via the official `anthropic` SDK."""

from __future__ import annotations

import os
from collections.abc import Iterator

from .base import Brain, BrainError


class ClaudeBrain(Brain):
    name = "claude"

    def __init__(self, cfg, temperature: float, api_key: str = "") -> None:
        import anthropic

        self._anthropic = anthropic
        self._cfg = cfg
        self.model = cfg.model
        # `temperature` is accepted for interface symmetry but not sent: current
        # Claude models reject sampling parameters.
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self._client = anthropic.Anthropic(api_key=self._api_key or None)

    def health_check(self) -> tuple[bool, str]:
        if not self._api_key:
            return False, (
                "No Anthropic API key found.\n"
                "1. Get one at https://console.anthropic.com and add a little credit.\n"
                "2. Copy .env.example to .env and set ANTHROPIC_API_KEY=..."
            )
        return True, ""

    def stream_reply(self, system: str, messages: list[dict]) -> Iterator[str]:
        anthropic = self._anthropic
        try:
            with self._client.messages.stream(
                model=self.model,
                max_tokens=self._cfg.max_tokens,
                system=system,
                messages=messages,
            ) as stream:
                for text in stream.text_stream:
                    yield text
        except anthropic.AuthenticationError as exc:
            raise BrainError("Anthropic rejected the API key - check ANTHROPIC_API_KEY.") from exc
        except anthropic.RateLimitError as exc:
            raise BrainError("Anthropic rate limit hit. Wait a moment and try again.") from exc
        except anthropic.APIStatusError as exc:
            raise BrainError(f"Anthropic API error {exc.status_code}.") from exc
        except anthropic.APIConnectionError as exc:
            raise BrainError("Couldn't reach Anthropic - check your internet connection.") from exc
