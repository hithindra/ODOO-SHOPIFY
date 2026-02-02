#!/usr/bin/env python3
"""
Simple Day-to-Day Agent CLI
- Manage local tasks (add/list/complete/remind)
- Hook points to call existing odoo_integration and shopify_integration
- Execution kernel tracking for future reference and pattern analysis
Usage: python day_agent.py --help
"""

import argparse
import json
import os
import time
from datetime import datetime, timezone
from typing import Any, cast
from kernel import ExecutionKernel

TASKS_FILE = os.path.join(os.path.dirname(__file__), ".day_agent_tasks.json")

# Try to import optional integrations
try:
    import odoo_integration
except Exception:
    odoo_integration = None

try:
    import shopify_integration
except Exception:
    shopify_integration = None


def load_tasks() -> list[dict[str, Any]]:
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r") as f:
        data: Any = json.load(f)
        return cast(list[dict[str, Any]], data) if isinstance(data, list) else []


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2, default=str)


def add_task(title: str, notes: str | None = None, due_ts: str | None = None) -> None:
    tasks = load_tasks()
    task: dict[str, Any] = {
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


def complete_task(task_id: str | int) -> None:
    tasks = load_tasks()
    for t in tasks:
        if str(t["id"]) == str(task_id):
            t["completed"] = True
            t["completed_at"] = datetime.now(timezone.utc).isoformat()
            save_tasks(tasks)
            print(f"Completed {task_id}")
            return
    print(f"Task not found: {task_id}")


def set_reminder(task_id: str | int, due_iso: str) -> None:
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
            due_dt = datetime.fromisoformat(due)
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
        if hasattr(odoo_integration, "sync_tasks"):
            odoo_integration.sync_tasks()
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
        if hasattr(shopify_integration, "sync_orders"):
            shopify_integration.sync_orders()
            print("Shopify sync_orders called.")
        else:
            print("No sync_orders() in shopify_integration.")
    except Exception as e:
        print(f"Shopify sync error: {e}")


def main() -> None:
    """Main CLI entry point with kernel tracking"""
    kernel = ExecutionKernel("day_agent")
    kernel.start()
    
    try:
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
            kernel.track_feature("task_management")
            kernel.track_event("task_added", {"title": args.title})
            add_task(args.title, notes=args.notes, due_ts=args.due)
        elif args.cmd == "list":
            kernel.track_feature("task_management")
            kernel.track_event("task_listed")
            list_tasks(show_all=args.all)
        elif args.cmd == "complete":
            kernel.track_feature("task_management")
            kernel.track_event("task_completed", {"task_id": args.task_id})
            complete_task(args.task_id)
        elif args.cmd == "remind":
            kernel.track_feature("task_management")
            kernel.track_event("reminder_set", {"task_id": args.task_id})
            set_reminder(args.task_id, args.due)
        elif args.cmd == "run-reminders":
            kernel.track_feature("task_management")
            kernel.track_event("reminders_run")
            run_reminders()
        elif args.cmd == "sync-odoo":
            kernel.track_feature("odoo_integration")
            kernel.track_event("odoo_sync_started")
            sync_odoo()
            kernel.track_event("odoo_sync_completed")
        elif args.cmd == "sync-shopify":
            kernel.track_feature("shopify_integration")
            kernel.track_event("shopify_sync_started")
            sync_shopify()
            kernel.track_event("shopify_sync_completed")
        else:
            p.print_help()
        
        kernel.end(success=True, summary=f"Executed {args.cmd}")
        kernel.print_summary()
    
    except Exception as e:
        kernel.track_error(str(e))
        kernel.end(success=False, summary=f"Error: {str(e)}")
        kernel.print_summary()
        raise


if __name__ == "__main__":
    main()
