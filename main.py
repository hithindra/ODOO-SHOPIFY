#!/usr/bin/env python3
"""
🎯 UNIFIED DARWIN ENERGY ORCHESTRATOR
Complete integration platform for Odoo + Shopify
Merges all agents, integrations, and demo capabilities into one coherent flow
"""

import sys
import argparse
from typing import Any

from src.core.kernel import ExecutionKernel
from src.demo.builder import DemoOrchestrator
from src.demo.config import DemoConfig
from src.demo.tests import run_all_tests
from src.demo.validator import generate_validation_report
from src.agents.day_agent import (
    load_tasks, add_task, list_tasks, complete_task,
    set_reminder, run_reminders, sync_odoo, sync_shopify
)
from src.agents.copilot_bot import CopilotBot


class DarwinOrchestrator:
    """Main orchestrator merging all functions into one flow"""
    
    def __init__(self) -> None:
        self.kernel = ExecutionKernel("darwin_orchestrator")
        self.demo_orchestrator = DemoOrchestrator()
        self.copilot = CopilotBot()
        
    def demo_workflow(self, mode: str = "insights") -> None:
        """Run complete demo workflow"""
        self.kernel.start()
        self.kernel.track_feature("demo_orchestration")
        
        try:
            print("\n🎯 DARWIN ENERGY DEMO ORCHESTRATOR")
            print("=" * 70)
            
            if mode == "full":
                print("\n📦 Building demo instance...")
                self.kernel.track_event("demo_build_started")
                self.demo_orchestrator.build_instance()
                self.kernel.track_event("demo_build_completed")
                
                print("\n🚀 Showcasing API flows...")
                self.kernel.track_event("showcase_started")
                self.demo_orchestrator.showcase_flows()
                self.kernel.track_event("showcase_completed")
                
                print("\n💡 Generating insights...")
                self.kernel.track_event("insights_started")
                self.demo_orchestrator.generate_insights()
                self.kernel.track_event("insights_completed")
                
            elif mode == "build":
                print("\n📦 Building demo instance...")
                self.demo_orchestrator.build_instance()
                
            elif mode == "test":
                print("\n✅ Running comprehensive test suite...")
                self.kernel.track_feature("testing")
                self.kernel.track_event("tests_started")
                from src.demo.tests import run_all_tests
                run_all_tests()
                self.kernel.track_event("tests_completed")
                
            elif mode == "validate":
                print("\n📊 Validating demo instance...")
                self.kernel.track_feature("validation")
                self.kernel.track_event("validation_started")
                report = generate_validation_report()
                print("\n✅ Validation Report Generated:")
                print(f"   Tests: {report.get('test_results', {}).get('total_tests', 0)} total")
                print(f"   Status: {report.get('test_results', {}).get('overall_status', 'UNKNOWN')}")
                self.kernel.track_event("validation_completed")
                
            print("\n" + "=" * 70)
            self.kernel.end(success=True, summary=f"Demo workflow completed ({mode})")
            self.kernel.print_summary()
            
        except Exception as e:
            self.kernel.track_error(str(e))
            self.kernel.end(success=False, summary=f"Error: {str(e)}")
            self.kernel.print_summary()
            raise
    
    def task_workflow(self, args: Any) -> None:
        """Task management workflow"""
        self.kernel.start()
        self.kernel.track_feature("task_management")
        
        try:
            if args.task_cmd == "add":
                add_task(args.title, notes=args.notes, due_ts=args.due)
                self.kernel.track_event("task_added", {"title": args.title})
                
            elif args.task_cmd == "list":
                list_tasks(show_all=args.all)
                self.kernel.track_event("tasks_listed")
                
            elif args.task_cmd == "complete":
                complete_task(args.task_id)
                self.kernel.track_event("task_completed", {"task_id": args.task_id})
                
            elif args.task_cmd == "remind":
                set_reminder(args.task_id, args.due)
                self.kernel.track_event("reminder_set", {"task_id": args.task_id})
                
            elif args.task_cmd == "run-reminders":
                run_reminders()
                self.kernel.track_event("reminders_run")
            
            self.kernel.end(success=True, summary=f"Task command: {args.task_cmd}")
            self.kernel.print_summary()
            
        except Exception as e:
            self.kernel.track_error(str(e))
            self.kernel.end(success=False, summary=f"Error: {str(e)}")
            self.kernel.print_summary()
            raise
    
    def sync_workflow(self, args: Any) -> None:
        """Integration sync workflow"""
        self.kernel.start()
        
        try:
            if args.sync_target == "odoo":
                self.kernel.track_feature("odoo_integration")
                self.kernel.track_event("odoo_sync_started")
                sync_odoo()
                self.kernel.track_event("odoo_sync_completed")
                
            elif args.sync_target == "shopify":
                self.kernel.track_feature("shopify_integration")
                self.kernel.track_event("shopify_sync_started")
                sync_shopify()
                self.kernel.track_event("shopify_sync_completed")
            
            self.kernel.end(success=True, summary=f"Sync: {args.sync_target}")
            self.kernel.print_summary()
            
        except Exception as e:
            self.kernel.track_error(str(e))
            self.kernel.end(success=False, summary=f"Sync error: {str(e)}")
            self.kernel.print_summary()
            raise
    
    def copilot_workflow(self, query: str) -> None:
        """Copilot assistance workflow"""
        self.kernel.start()
        self.kernel.track_feature("copilot_assistance")
        
        try:
            print("\n🤖 COPILOT RESPONSE")
            print("=" * 70)
            response = self.copilot.answer_query(query)
            print(response)
            self.kernel.track_event("copilot_query", {"query": query})
            self.kernel.end(success=True, summary=f"Copilot query processed")
            
        except Exception as e:
            self.kernel.track_error(str(e))
            self.kernel.end(success=False, summary=f"Error: {str(e)}")
            raise


def main() -> None:
    """Main entry point with unified command structure"""
    parser = argparse.ArgumentParser(
        description="🎯 Darwin Energy - Unified Orchestrator for Odoo + Shopify Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
EXAMPLES:
  # Run complete demo with insights
  python main.py demo --mode insights
  
  # Run demo tests only
  python main.py demo --mode test
  
  # Validate demo instance
  python main.py demo --mode validate
  
  # Manage tasks
  python main.py task add "My Task"
  python main.py task list --all
  python main.py task complete <task_id>
  
  # Sync integrations
  python main.py sync odoo
  python main.py sync shopify
  
  # Get copilot assistance
  python main.py copilot "question here"
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Main command")
    
    # Demo command
    demo_parser = subparsers.add_parser("demo", help="Run demo workflows")
    demo_parser.add_argument(
        "--mode",
        choices=["full", "build", "test", "validate", "insights"],
        default="insights",
        help="Demo mode to run"
    )
    
    # Task command
    task_parser = subparsers.add_parser("task", help="Manage tasks")
    task_sub = task_parser.add_subparsers(dest="task_cmd", required=True)
    
    task_add = task_sub.add_parser("add")
    task_add.add_argument("title")
    task_add.add_argument("--notes", default=None)
    task_add.add_argument("--due", default=None)
    
    task_list = task_sub.add_parser("list")
    task_list.add_argument("--all", action="store_true")
    
    task_complete = task_sub.add_parser("complete")
    task_complete.add_argument("task_id")
    
    task_remind = task_sub.add_parser("remind")
    task_remind.add_argument("task_id")
    task_remind.add_argument("due")
    
    task_sub.add_parser("run-reminders")
    
    # Sync command
    sync_parser = subparsers.add_parser("sync", help="Sync integrations")
    sync_parser.add_argument("sync_target", choices=["odoo", "shopify"], help="Target system to sync")
    
    # Copilot command
    copilot_parser = subparsers.add_parser("copilot", help="Get copilot assistance")
    copilot_parser.add_argument("query", nargs="+", help="Question for copilot")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    orchestrator = DarwinOrchestrator()
    
    if args.command == "demo":
        orchestrator.demo_workflow(mode=args.mode)
    elif args.command == "task":
        orchestrator.task_workflow(args)
    elif args.command == "sync":
        orchestrator.sync_workflow(args)
    elif args.command == "copilot":
        query = " ".join(args.query)
        orchestrator.copilot_workflow(query)


if __name__ == "__main__":
    main()
