from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sqlite3


DEFAULT_DB_PATH = "db.sqlite3"


@dataclass
class TodoItem:
    id: int
    text: str
    completed: bool = False


def get_connection(file_path: Path) -> sqlite3.Connection:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(file_path)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY,
            text TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    connection.commit()
    return connection


def load_items(file_path: Path) -> list[TodoItem]:
    with get_connection(file_path) as connection:
        rows = connection.execute(
            "SELECT id, text, completed FROM todos ORDER BY id"
        ).fetchall()

    return [
        TodoItem(id=row["id"], text=row["text"], completed=bool(row["completed"]))
        for row in rows
    ]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todoc", description="Simple todo CLI")
    parser.add_argument(
        "--file",
        default=DEFAULT_DB_PATH,
        help="Path to the SQLite file used for persistence",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all tasks")

    add_parser = subparsers.add_parser("add", help="Add a task")
    add_parser.add_argument("text", help="Task description")

    done_parser = subparsers.add_parser("done", help="Mark a task as completed")
    done_parser.add_argument("id", type=int, help="Task id")

    remove_parser = subparsers.add_parser("remove", help="Remove a task")
    remove_parser.add_argument("id", type=int, help="Task id")

    subparsers.add_parser("clear", help="Remove all tasks")

    return parser


def format_items(items: list[TodoItem]) -> str:
    if not items:
        return "No tasks found."

    lines = []
    for item in items:
        marker = "x" if item.completed else " "
        lines.append(f"{item.id}. [{marker}] {item.text}")
    return "\n".join(lines)


def next_id(items: list[TodoItem]) -> int:
    return max((item.id for item in items), default=0) + 1


def require_item(items: list[TodoItem], item_id: int) -> TodoItem:
    for item in items:
        if item.id == item_id:
            return item
    raise ValueError(f"Task {item_id} does not exist.")


def run_command(args: argparse.Namespace) -> tuple[int, str]:
    file_path = Path(args.file)

    if args.command == "list":
        items = load_items(file_path)
        return 0, format_items(items)

    if args.command == "add":
        items = load_items(file_path)
        item = TodoItem(id=next_id(items), text=args.text)
        with get_connection(file_path) as connection:
            connection.execute(
                "INSERT INTO todos (id, text, completed) VALUES (?, ?, ?)",
                (item.id, item.text, int(item.completed)),
            )
            connection.commit()
        return 0, f"Added task {item.id}."

    if args.command == "done":
        items = load_items(file_path)
        item = require_item(items, args.id)
        with get_connection(file_path) as connection:
            connection.execute(
                "UPDATE todos SET completed = 1 WHERE id = ?",
                (item.id,),
            )
            connection.commit()
        return 0, f"Completed task {item.id}."

    if args.command == "remove":
        items = load_items(file_path)
        item = require_item(items, args.id)
        with get_connection(file_path) as connection:
            connection.execute("DELETE FROM todos WHERE id = ?", (item.id,))
            connection.commit()
        return 0, f"Removed task {item.id}."

    if args.command == "clear":
        with get_connection(file_path) as connection:
            connection.execute("DELETE FROM todos")
            connection.commit()
        return 0, "Cleared all tasks."

    return 1, f"Unknown command: {args.command}"


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        exit_code, message = run_command(args)
    except ValueError as error:
        print(error)
        return 1

    print(message)
    return exit_code
