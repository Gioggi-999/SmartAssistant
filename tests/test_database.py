from smartassistant.database import Database


def make_db() -> Database:
    db = Database(":memory:")
    db.init()
    return db


def test_session_and_messages_roundtrip():
    db = make_db()
    sid = db.start_session("ollama", "llama3.2:3b")
    db.add_message(sid, "user", "hello there")
    db.add_message(sid, "assistant", "good evening")
    db.end_session(sid)

    msgs = db.get_session_messages(sid)
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[0]["content"] == "hello there"

    sessions = db.list_sessions()
    assert sessions[0]["message_count"] == 2
    assert sessions[0]["ended_at"] is not None


def test_search_matches_content():
    db = make_db()
    sid = db.start_session("claude", "claude-test")
    db.add_message(sid, "user", "remind me about the dentist")
    db.add_message(sid, "assistant", "noted")

    hits = db.search("dentist")
    assert len(hits) == 1
    assert hits[0]["session_id"] == sid
