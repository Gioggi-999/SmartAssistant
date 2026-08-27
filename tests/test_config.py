from smartassistant.config import Config


def test_defaults_when_no_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    cfg = Config.load()
    assert cfg.brain.provider == "ollama"
    assert cfg.brain.ollama.model == "llama3.2:3b"
    assert cfg.persona.name == "Jarvis"
    assert cfg.database.path == "data/conversations.db"


def test_yaml_overrides(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config.yaml").write_text(
        "brain:\n"
        "  provider: claude\n"
        "  claude:\n"
        "    model: claude-test\n"
        "persona:\n"
        "  user_name: Gioele\n",
        encoding="utf-8",
    )
    cfg = Config.load()
    assert cfg.brain.provider == "claude"
    assert cfg.brain.claude.model == "claude-test"
    assert cfg.persona.user_name == "Gioele"
    # untouched values keep their defaults
    assert cfg.brain.ollama.model == "llama3.2:3b"


def test_unknown_keys_are_ignored(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config.yaml").write_text(
        "persona:\n  name: Friday\n  nonsense: 1\n", encoding="utf-8"
    )
    cfg = Config.load()
    assert cfg.persona.name == "Friday"
