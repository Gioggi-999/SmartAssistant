"""Terminal chat: `smartassistant` (or `python -m smartassistant`)."""

from __future__ import annotations

import sys

from rich.console import Console
from rich.panel import Panel

from .brain import BrainError, build_brain
from .config import Config
from .conversation import Conversation
from .database import Database
from .persona import build_system_prompt

HELP = """\
Commands:
  /help          show this help
  /new           start a fresh conversation (the previous one stays saved)
  /info          show the active brain and current session id
  /exit  /quit   leave  (Ctrl+D or Ctrl+C also work)
Anything else is sent to the assistant."""


def _new_conversation(config: Config, brain, db: Database) -> Conversation:
    return Conversation(
        brain=brain,
        db=db,
        system_prompt=build_system_prompt(config.persona),
        history_turns=config.brain.history_turns,
    )


def main() -> None:
    console = Console()
    config = Config.load()

    try:
        brain = build_brain(config)
    except BrainError as exc:
        console.print(f"[red]{exc}[/red]")
        sys.exit(1)

    ok, message = brain.health_check()
    if not ok:
        console.print(Panel(message, title="Brain not ready", border_style="red"))
        sys.exit(1)

    db = Database(config.database.path)
    db.init()

    convo = _new_conversation(config, brain, db)
    name = config.persona.name

    console.print(
        Panel(
            f"{name} online - brain: [bold]{brain.name}[/bold] ({brain.model})\n"
            f"Type [bold]/help[/bold] for commands.",
            border_style="cyan",
        )
    )

    try:
        while True:
            try:
                user = console.input("[bold green]you >[/bold green] ").strip()
            except (EOFError, KeyboardInterrupt):
                console.print()
                break

            if not user:
                continue

            low = user.lower()
            if low in ("/exit", "/quit"):
                break
            if low == "/help":
                console.print(HELP)
                continue
            if low == "/info":
                console.print(
                    f"brain: {brain.name} ({brain.model})   "
                    f"session: {convo.session_id}   db: {config.database.path}"
                )
                continue
            if low == "/new":
                convo.close()
                convo = _new_conversation(config, brain, db)
                console.print(f"[dim]New conversation (session {convo.session_id}).[/dim]")
                continue
            if user.startswith("/"):
                console.print(f"[yellow]Unknown command {user!r}. Try /help.[/yellow]")
                continue

            console.print(f"[bold cyan]{name} >[/bold cyan] ", end="")
            try:
                for piece in convo.send(user):
                    sys.stdout.write(piece)
                    sys.stdout.flush()
                sys.stdout.write("\n")
            except BrainError as exc:
                console.print(f"\n[red]{exc}[/red]")
    finally:
        convo.close()
        db.close()
        console.print(
            f"[dim]Conversation saved (session {convo.session_id}) -> {config.database.path}[/dim]"
        )
