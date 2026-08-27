"""Ties a brain and the database together for one chat session."""

from __future__ import annotations

from collections.abc import Iterator

from .brain import Brain
from .database import Database


class Conversation:
    def __init__(
        self,
        brain: Brain,
        db: Database,
        system_prompt: str,
        history_turns: int,
    ) -> None:
        self.brain = brain
        self.db = db
        self.system_prompt = system_prompt
        self.history_turns = max(1, history_turns)
        self.session_id = db.start_session(brain.name, brain.model)
        self._messages: list[dict] = []

    def _window(self) -> list[dict]:
        """The recent slice of history to send to the brain."""
        return self._messages[-self.history_turns * 2 :]

    def send(self, user_text: str) -> Iterator[str]:
        """Record the user's line, stream the reply, then record the reply."""
        self._messages.append({"role": "user", "content": user_text})
        self.db.add_message(self.session_id, "user", user_text)

        chunks: list[str] = []
        for piece in self.brain.stream_reply(self.system_prompt, self._window()):
            chunks.append(piece)
            yield piece

        reply = "".join(chunks).strip()
        self._messages.append({"role": "assistant", "content": reply})
        self.db.add_message(self.session_id, "assistant", reply)

    def close(self) -> None:
        self.db.end_session(self.session_id)
