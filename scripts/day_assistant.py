#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime

DATA_PATH = os.path.expanduser("~/.day_assistant.json")


def load_data():
    if not os.path.exists(DATA_PATH):
        return {"todos": [], "notes": []}
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_todo(text, priority=3):
    data = load_data()
    item = {
        "id": (data["todos"][-1]["id"] + 1) if data["todos"] else 1,
        "text": text,
        "priority": int(priority),
        "done": False,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    data["todos"].append(item)
    save_data(data)
    print(f"Added todo #{item['id']}: {text}")


def list_todos(all=False):
    data = load_data()
    todos = data["todos"]
    if not all:
        todos = [t for t in todos if not t.get("done")]
    if not todos:
        print("No todos.")
        return
    for t in todos:
        status = "✓" if t.get("done") else " "
        print(f"#{t['id']:>3} [{status}] (p{t.get('priority')}) {t['text']}")


def complete_todo(todo_id):
    data = load_data()
    for t in data["todos"]:
        if t["id"] == todo_id:
            t["done"] = True
            t["completed_at"] = datetime.utcnow().isoformat() + "Z"
            save_data(data)
            print(f"Marked todo #{todo_id} done.")
            return
    print(f"Todo #{todo_id} not found.")


def add_note(text):
    data = load_data()
    note = {"id": (data["notes"][-1]["id"] + 1) if data["notes"] else 1,
            "text": text,
            "created_at": datetime.utcnow().isoformat() + "Z"}
    data["notes"].append(note)
    save_data(data)
    print(f"Added note #{note['id']}")


def list_notes():
    data = load_data()
    notes = data.get("notes", [])
    if not notes:
        print("No notes.")
        return
    for n in notes:
        print(f"#{n['id']:>3} {n['created_at']} - {n['text']}")


def run_shell(cmd):
    try:
        subprocess.run(cmd, shell=True, check=False)
    except KeyboardInterrupt:
        pass


def open_file(path):
    editor = os.environ.get("EDITOR")
    if editor:
        subprocess.call([editor, path])
    else:
        # macOS `open` fallback
        subprocess.call(["open", path])


def parse_args():
    p = argparse.ArgumentParser(description="Day Assistant - small CLI for todos, notes, and quick actions")
    sub = p.add_subparsers(dest="cmd")

    tadd = sub.add_parser("todo-add", help="Add a todo")
    tadd.add_argument("text", nargs="+", help="Todo text")
    tadd.add_argument("--priority", "-p", default=3, help="Priority (1-5)")

    tlist = sub.add_parser("todo-list", help="List todos")
    tlist.add_argument("--all", action="store_true", help="Show completed todos")

    tdone = sub.add_parser("todo-done", help="Mark todo done")
    tdone.add_argument("id", type=int, help="Todo id")

    nadd = sub.add_parser("note-add", help="Add a note")
    nadd.add_argument("text", nargs="+", help="Note text")

    nlist = sub.add_parser("note-list", help="List notes")

    runp = sub.add_parser("run", help="Run a shell command")
    runp.add_argument("command", nargs="+", help="Command to run")

    openp = sub.add_parser("open", help="Open a file in $EDITOR or default app")
    openp.add_argument("path", help="Path to open")

    return p.parse_args()


def main():
    args = parse_args()
    if not args.cmd:
        print("Run with --help for usage.")
        return
    if args.cmd == "todo-add":
        text = " ".join(args.text)
        add_todo(text, priority=args.priority)
    elif args.cmd == "todo-list":
        list_todos(all=args.all)
    elif args.cmd == "todo-done":
        complete_todo(args.id)
    elif args.cmd == "note-add":
        text = " ".join(args.text)
        add_note(text)
    elif args.cmd == "note-list":
        list_notes()
    elif args.cmd == "run":
        run_shell(" ".join(args.command))
    elif args.cmd == "open":
        open_file(args.path)


if __name__ == "__main__":
    main()
