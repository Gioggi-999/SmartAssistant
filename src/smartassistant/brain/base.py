"""The Brain interface: anything that can turn a conversation into a reply."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator


class BrainError(RuntimeError):
    """Raised when a brain backend can't produce a reply. The message is safe
    to show the user and should say what to fix."""


class Brain(ABC):
    name: str = "brain"
    model: str = "unknown"

    @abstractmethod
    def stream_reply(self, system: str, messages: list[dict]) -> Iterator[str]:
        """Yield chunks of the assistant's reply.

        `messages` is a list of {"role": "user"|"assistant", "content": str},
        oldest first. `system` is the persona prompt.
        """

    def health_check(self) -> tuple[bool, str]:
        """Return (ok, message). When not ok, `message` explains what to fix."""
        return True, ""
