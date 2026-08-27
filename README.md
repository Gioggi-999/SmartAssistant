# SmartAssistant

A personal assistant you run yourself. It has a **swappable brain**: talk to a
free local model (via [Ollama](https://ollama.com)) or, if you want more, the
[Claude API](https://console.anthropic.com). Every conversation is saved to a
local SQLite database so you can read it back later.

The long-term goal is a small always-on device (a Raspberry Pi) you speak to like
JARVIS, that can set reminders and drive a little info screen. This is being built
in phases.

## Status

| Phase | What it adds | State |
|---|---|---|
| **1. Brain + memory** | Terminal chat, JARVIS persona, swappable Ollama/Claude brain, every exchange saved and searchable | **done - you are here** |
| 2. Voice | Wake word "Jarvis", on-device speech-to-text and text-to-speech | planned |
| 3. Reminders | Create iCloud reminders on request (with confirmation) | planned |
| 4. Dashboard | Optional black-and-white e-paper screen: time, weather, temperature | undecided |
| 5. Always-on | Starts automatically on boot | planned |

## Requirements

- Python 3.10+
- For the **free local brain**: [Ollama](https://ollama.com) installed and running
- For the **Claude brain**: an Anthropic API key with some credit

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -e ".[dev]"

cp config.example.yaml config.yaml     # then edit config.yaml
cp .env.example .env                    # only needed for the Claude brain
```

### Using the local brain (default, free)

Install Ollama, then download a model once:

```bash
ollama pull llama3.2:3b
```

`llama3.2:3b` is a good starting point. Bigger models (`llama3.1:8b`,
`qwen2.5:7b`) are smarter but slower - fine on a desktop, slow on a Raspberry Pi.

### Using the Claude brain

In `config.yaml` set `brain.provider: claude`, and put your key in `.env`:

```
ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

```bash
smartassistant                      # start chatting
```

In-chat commands: `/help`, `/new`, `/info`, `/exit`.

Read back saved conversations:

```bash
smartassistant-history list             # all sessions
smartassistant-history show 3           # transcript of session 3
smartassistant-history search dentist   # every message mentioning "dentist"
```

## Configuration

All settings live in `config.yaml` (copied from `config.example.yaml`). Key ones:

- `brain.provider` - `ollama` or `claude`
- `brain.ollama.model` / `brain.claude.model` - which model to use
- `brain.history_turns` - how many past exchanges to remember in a session
- `persona.name` - what it calls itself
- `persona.user_name` - what it calls you (blank -> "sir")

## Project layout

```
src/smartassistant/
  config.py         settings (defaults + config.yaml + .env)
  persona.py        builds the system prompt / personality
  database.py       SQLite: sessions and messages
  conversation.py   one chat session: stream a reply, save both sides
  brain/
    base.py         the Brain interface
    ollama_brain.py local model backend
    claude_brain.py Claude API backend
  cli.py            the `smartassistant` chat command
  history_cli.py    the `smartassistant-history` command
tests/
```

## Running tests

```bash
pytest
```
