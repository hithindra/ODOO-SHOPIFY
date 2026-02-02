#!/usr/bin/env python3
"""
Simple Day-to-Day Agent CLI
- Manage local tasks (add/list/complete/remind)
- Hook points to call existing odoo_integration and shopify_integration
Usage: python day_agent.py --help
"""

import argparse
import json
import os
import time
from datetime import datetime, timezone
from typing import Any as _Any, List, Dict, Optional, Union, cast as _cast

TASKS_FILE = os.path.join(os.path.dirname(__file__), ".day_agent_tasks.json")

# Try to import optional integrations
try:
    import odoo_integration  # type: ignore
except Exception:
    odoo_integration = None  # type: ignore

try:
    import shopify_integration  # type: ignore
except Exception:
    shopify_integration = None  # type: ignore

# Cast integrations to Any to silence type-checker for optional attributes
odoo_integration = _cast(_Any, odoo_integration)
shopify_integration = _cast(_Any, shopify_integration)


def load_tasks() -> List[Dict[str, _Any]]:
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r") as f:
        return _cast(List[Dict[str, _Any]], json.load(f))


def save_tasks(tasks: List[Dict[str, _Any]]) -> None:
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2, default=str)


def add_task(title: str, notes: Optional[str] = None, due_ts: Optional[str] = None) -> None:
    tasks = load_tasks()
    task: Dict[str, _Any] = {
        "id": int(time.time() * 1000),
        "title": title,
        "notes": notes or "",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed": False,
        "due": due_ts,
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added task: {task['id']} - {title}")


def list_tasks(show_all: bool = False) -> None:
    tasks = load_tasks()
    for t in tasks:
        if not show_all and t.get("completed"):
            continue
        due = t.get("due") or "-"
        status = "done" if t.get("completed") else "open"
        print(f"{t['id']} | {status} | due: {due} | {t['title']}")


def complete_task(task_id: Union[str, int]) -> None:
    tasks = load_tasks()
    for t in tasks:
        if str(t["id"]) == str(task_id):
            t["completed"] = True
            t["completed_at"] = datetime.now(timezone.utc).isoformat()
            save_tasks(tasks)
            print(f"Completed {task_id}")
            return
    print(f"Task not found: {task_id}")


def set_reminder(task_id: Union[str, int], due_iso: str) -> None:
    tasks = load_tasks()
    for t in tasks:
        if str(t["id"]) == str(task_id):
            t["due"] = due_iso
            save_tasks(tasks)
            print(f"Set reminder for {task_id} at {due_iso}")
            return
    print(f"Task not found: {task_id}")


def run_reminders() -> None:
    tasks = load_tasks()
    now = datetime.now(timezone.utc)
    fired = False
    for t in tasks:
        if t.get("completed"):
            continue
        due = t.get("due")
        if not due:
            continue
        try:
            due_dt = datetime.fromisoformat(due)  # type: ignore[arg-type]
        except Exception:
            continue
        if due_dt <= now:
            print(f"REMINDER: {t['id']} | {t['title']} -- {t.get('notes','')}")
            fired = True
    if not fired:
        print("No reminders due.")


def sync_odoo() -> None:
    if odoo_integration is None:
        print("Odoo integration not available in this environment.")
        return
    try:
        # call a generic sync function if present
        sync_fn = getattr(odoo_integration, "sync_tasks", None)
        if callable(sync_fn):
            _cast(_Any, sync_fn)()
            print("Odoo sync_tasks called.")
        else:
            print("No sync_tasks() in odoo_integration.")
    except Exception as e:
        print(f"Odoo sync error: {e}")


def sync_shopify() -> None:
    if shopify_integration is None:
        print("Shopify integration not available in this environment.")
        return
    try:
        sync_fn = getattr(shopify_integration, "sync_orders", None)
        if callable(sync_fn):
            _cast(_Any, sync_fn)()
            print("Shopify sync_orders called.")
        else:
            print("No sync_orders() in shopify_integration.")
    except Exception as e:
        print(f"Shopify sync error: {e}")


def main():
    p = argparse.ArgumentParser(description="Day-to-day agent CLI")
    sub = p.add_subparsers(dest="cmd")

    a_add = sub.add_parser("add")
    a_add.add_argument("title")
    a_add.add_argument("--notes")
    a_add.add_argument("--due", help="ISO timestamp for reminder, e.g. 2026-02-02T15:00:00+00:00")

    a_list = sub.add_parser("list")
    a_list.add_argument("--all", action="store_true")

    a_done = sub.add_parser("complete")
    a_done.add_argument("task_id")

    a_remind = sub.add_parser("remind")
    a_remind.add_argument("task_id")
    a_remind.add_argument("due")

    sub.add_parser("run-reminders")
    sub.add_parser("sync-odoo")
    sub.add_parser("sync-shopify")

    args = p.parse_args()

    if args.cmd == "add":
        add_task(args.title, notes=args.notes, due_ts=args.due)
    elif args.cmd == "list":
        list_tasks(show_all=args.all)
    elif args.cmd == "complete":
        complete_task(args.task_id)
    elif args.cmd == "remind":
        set_reminder(args.task_id, args.due)
    elif args.cmd == "run-reminders":
        run_reminders()
    elif args.cmd == "sync-odoo":
        sync_odoo()
    elif args.cmd == "sync-shopify":
        sync_shopify()
    else:
        p.print_help()


if __name__ == "__main__":
    main()
