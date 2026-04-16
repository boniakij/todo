# todoc

Simple Python command-line todo app with SQLite persistence.

## Requirements

- Python 3.10+

## Run

```bash
python todoc.py list
python todoc.py add "Buy milk"
python todoc.py done 1
python todoc.py remove 1
```

By default, tasks are stored in `db.sqlite3` in the current working directory.

You can use a custom file:

```bash
python todoc.py --file data/my-todos.sqlite3 add "Write report"
```

## Commands

- `list`: Show all tasks
- `add <text>`: Add a task
- `done <id>`: Mark a task as completed
- `remove <id>`: Delete a task
- `clear`: Delete all tasks

## Test

```bash
python -m unittest discover -s tests
```

## Docker

Build the image:

```bash
docker build -t todoc .
```

Run a command in the container:

```bash
docker run --rm -v ${PWD}:/app todoc add "Write report"
docker run --rm -v ${PWD}:/app todoc list
```
