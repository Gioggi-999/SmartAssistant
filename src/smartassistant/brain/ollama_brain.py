"""Local model backend, via Ollama (https://ollama.com)."""

from __future__ import annotations

from collections.abc import Iterator

from .base import Brain, BrainError


def _get(obj, key: str, default=""):
    """Read `key` from an ollama response whether it's a dict or a typed object."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class OllamaBrain(Brain):
    name = "ollama"

    def __init__(self, cfg, temperature: float) -> None:
        import ollama

        self._ollama = ollama
        self._cfg = cfg
        self.model = cfg.model
        self._temperature = temperature
        self._client = ollama.Client(host=cfg.host)

    def health_check(self) -> tuple[bool, str]:
        try:
            listing = self._client.list()
        except Exception:
            return False, (
                f"Can't reach Ollama at {self._cfg.host}.\n"
                "Install it from https://ollama.com, then make sure it is running "
                "(the desktop app runs in the background, or run `ollama serve`)."
            )

        models = _get(listing, "models", []) or []
        installed = [(_get(m, "model", "") or _get(m, "name", "")) for m in models]
        head = self.model.split(":")[0]
        if installed and not any(m.split(":")[0] == head for m in installed):
            return False, (
                f"The model '{self.model}' isn't downloaded yet. Run:\n"
                f"  ollama pull {self.model}"
            )
        return True, ""

    def stream_reply(self, system: str, messages: list[dict]) -> Iterator[str]:
        payload = [{"role": "system", "content": system}, *messages]
        try:
            stream = self._client.chat(
                model=self.model,
                messages=payload,
                stream=True,
                think=self._cfg.think,
                options={
                    "temperature": self._temperature,
                    "num_ctx": self._cfg.num_ctx,
                    "num_predict": self._cfg.num_predict,
                },
            )
            for chunk in stream:
                content = _get(_get(chunk, "message", {}), "content", "")
                if content:
                    yield content
        except self._ollama.ResponseError as exc:
            raise BrainError(f"Ollama refused the request: {exc}") from exc
        except BrainError:
            raise
        except Exception as exc:  # e.g. the connection drops mid-stream
            raise BrainError(f"Ollama request failed: {exc}") from exc
