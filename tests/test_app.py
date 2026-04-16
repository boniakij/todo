from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from todoc.app import build_parser, run_command


class TodoAppTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.todo_file = Path(self.temp_dir.name) / "db.sqlite3"
        self.parser = build_parser()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def run_cli(self, *args: str) -> tuple[int, str]:
        parsed = self.parser.parse_args(["--file", str(self.todo_file), *args])
        return run_command(parsed)

    def test_add_and_list_tasks(self) -> None:
        exit_code, message = self.run_cli("add", "Buy milk")

        self.assertEqual(exit_code, 0)
        self.assertEqual(message, "Added task 1.")

        exit_code, message = self.run_cli("list")

        self.assertEqual(exit_code, 0)
        self.assertEqual(message, "1. [ ] Buy milk")

    def test_complete_task(self) -> None:
        self.run_cli("add", "Write tests")

        exit_code, message = self.run_cli("done", "1")

        self.assertEqual(exit_code, 0)
        self.assertEqual(message, "Completed task 1.")

        _, message = self.run_cli("list")
        self.assertEqual(message, "1. [x] Write tests")

    def test_remove_task(self) -> None:
        self.run_cli("add", "One")
        self.run_cli("add", "Two")

        exit_code, message = self.run_cli("remove", "1")

        self.assertEqual(exit_code, 0)
        self.assertEqual(message, "Removed task 1.")

        _, list_message = self.run_cli("list")
        self.assertEqual(list_message, "2. [ ] Two")

    def test_clear_tasks(self) -> None:
        self.run_cli("add", "Keep")

        exit_code, message = self.run_cli("clear")

        self.assertEqual(exit_code, 0)
        self.assertEqual(message, "Cleared all tasks.")

        _, list_message = self.run_cli("list")
        self.assertEqual(list_message, "No tasks found.")

    def test_missing_task_returns_error(self) -> None:
        parsed = self.parser.parse_args(["--file", str(self.todo_file), "done", "99"])

        with self.assertRaises(ValueError):
            run_command(parsed)


if __name__ == "__main__":
    unittest.main()