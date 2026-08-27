from smartassistant.conversation import Conversation
from smartassistant.database import Database


class FakeBrain:
    name = "fake"
    model = "fake-1"

    def __init__(self, reply: str = "good evening, sir") -> None:
        self.reply = reply
        self.seen: list[dict] | None = None

    def stream_reply(self, system, messages):
        self.seen = list(messages)
        for word in self.reply.split():
            yield word + " "


def _db() -> Database:
    db = Database(":memory:")
    db.init()
    return db


def test_send_streams_and_persists():
    db = _db()
    convo = Conversation(FakeBrain(), db, "SYSTEM", history_turns=3)

    out = "".join(convo.send("hello"))
    assert out.strip() == "good evening, sir"

    msgs = db.get_session_messages(convo.session_id)
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[1]["content"] == "good evening, sir"


def test_history_window_is_trimmed():
    db = _db()
    brain = FakeBrain(reply="ok")
    convo = Conversation(brain, db, "SYSTEM", history_turns=1)

    list(convo.send("one"))
    list(convo.send("two"))
    list(convo.send("three"))

    # history_turns=1 -> the brain sees at most 2 messages (1 prior + current)
    assert brain.seen is not None
    assert len(brain.seen) <= 2
    assert brain.seen[-1] == {"role": "user", "content": "three"}
