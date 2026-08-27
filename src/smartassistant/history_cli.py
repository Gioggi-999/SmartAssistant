"""Browse saved conversations: `smartassistant-history {list,show,search}`."""

from __future__ import annotations

import argparse

from rich.console import Console
from rich.table import Table

from .config import Config
from .database import Database


def _open_db() -> Database:
    db = Database(Config.load().database.path)
    db.init()
    return db


def cmd_list(args: argparse.Namespace, console: Console) -> None:
    rows = _open_db().list_sessions()
    if not rows:
        console.print("No conversations yet.")
        return
    table = Table("session", "started (UTC)", "ended", "brain", "model", "messages")
    for r in rows:
        table.add_row(
            str(r["id"]),
            r["started_at"],
            r["ended_at"] or "-",
            r["provider"],
            r["model"],
            str(r["message_count"]),
        )
    console.print(table)


def cmd_show(args: argparse.Namespace, console: Console) -> None:
    rows = _open_db().get_session_messages(args.session_id)
    if not rows:
        console.print(f"No messages for session {args.session_id}.")
        return
    for m in rows:
        who = "you" if m["role"] == "user" else "assistant"
        console.print(f"[dim]{m['ts']}[/dim] [bold]{who}[/bold]: {m['content']}")


def cmd_search(args: argparse.Namespace, console: Console) -> None:
    rows = _open_db().search(args.text)
    if not rows:
        console.print(f"No messages match {args.text!r}.")
        return
    for r in rows:
        who = "you" if r["role"] == "user" else "assistant"
        console.print(
            f"[dim]{r['ts']}[/dim] (session {r['session_id']}) "
            f"[bold]{who}[/bold]: {r['content']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="smartassistant-history",
        description="Browse saved assistant conversations.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list all conversations")
    p_show = sub.add_parser("show", help="print one conversation")
    p_show.add_argument("session_id", type=int)
    p_search = sub.add_parser("search", help="find messages containing text")
    p_search.add_argument("text")

    args = parser.parse_args()
    console = Console()
    {"list": cmd_list, "show": cmd_show, "search": cmd_search}[args.command](args, console)
