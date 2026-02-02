#!/usr/bin/env python3
"""
Execution Kernel - Tracks execution state, metrics, and context for all agents.

Provides:
- Execution metrics (latency, success rate, errors)
- Execution context (start time, end time, duration)
- Feature tracking (which features were used)
- State management (previous execution state for continuity)
- Future reference (logs all executions for pattern analysis)

Usage:
    from kernel import ExecutionKernel
    
    kernel = ExecutionKernel(agent_name="day_agent")
    kernel.start()
    
    # Do work...
    kernel.track_event("task_added", {"task_id": 123})
    kernel.track_feature("task_management")
    
    # End
    result = kernel.end(success=True, summary="Added 5 tasks")
    print(result)  # Pretty-printed summary
"""

import json
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass, asdict, field
from enum import Enum
import uuid
import time


class ExecutionStatus(Enum):
    """Execution status"""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PARTIAL = "PARTIAL"


@dataclass
class ExecutionMetrics:
    """Metrics for a single execution"""
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: float = 0.0
    events_count: int = 0
    features_used: list[str] = field(default_factory=list)
    errors_count: int = 0
    warnings_count: int = 0
    success_rate: float = 100.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": self.duration_ms,
            "events_count": self.events_count,
            "features_used": self.features_used,
            "errors_count": self.errors_count,
            "warnings_count": self.warnings_count,
            "success_rate": f"{self.success_rate:.1f}%"
        }


class ExecutionKernel:
    """
    Core execution kernel for tracking agent state and metrics.
    
    Manages:
    - Execution lifecycle (start, end)
    - Event tracking (what happened during execution)
    - Feature usage (which features were used)
    - Metrics collection (latency, errors, etc.)
    - State persistence (for future reference and continuity)
    """
    
    KERNEL_DIR = ".kernel"
    EXECUTIONS_LOG = "executions.jsonl"
    STATE_FILE = "state.json"
    FEATURES_FILE = "features.json"
    
    def __init__(self, agent_name: str):
        """Initialize kernel for an agent"""
        self.agent_name = agent_name
        self.execution_id = str(uuid.uuid4())[:8]
        self.status = ExecutionStatus.PENDING
        self.metrics = ExecutionMetrics(start_time=datetime.now(timezone.utc))
        self.events: list[dict[str, Any]] = []
        self.features: set[str] = set()
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.summary = ""
        
        # Initialize kernel directory
        self._init_kernel_dir()
    
    def _init_kernel_dir(self) -> None:
        """Initialize kernel directory structure"""
        Path(self.KERNEL_DIR).mkdir(exist_ok=True)
        
        # Create agent-specific subdirectory
        agent_dir = Path(self.KERNEL_DIR) / self.agent_name
        agent_dir.mkdir(exist_ok=True)
    
    def start(self) -> None:
        """Mark execution as started"""
        self.status = ExecutionStatus.RUNNING
        self.metrics.start_time = datetime.now(timezone.utc)
        print(f"🚀 Execution started: {self.execution_id} ({self.agent_name})")
    
    def track_event(self, event_type: str, data: Optional[dict[str, Any]] = None) -> None:
        """Track an event during execution"""
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            "data": data or {},
        }
        self.events.append(event)
        self.metrics.events_count = len(self.events)
    
    def track_feature(self, feature_name: str) -> None:
        """Track a feature being used"""
        self.features.add(feature_name)
        self.metrics.features_used = list(self.features)
    
    def track_error(self, error_msg: str) -> None:
        """Track an error"""
        self.errors.append(error_msg)
        self.metrics.errors_count = len(self.errors)
        self.metrics.success_rate = max(0, 100 - (self.metrics.errors_count * 10))
    
    def track_warning(self, warning_msg: str) -> None:
        """Track a warning"""
        self.warnings.append(warning_msg)
        self.metrics.warnings_count = len(self.warnings)
    
    def end(self, success: bool = True, summary: str = "") -> dict[str, Any]:
        """End execution and return summary"""
        self.metrics.end_time = datetime.now(timezone.utc)
        self.metrics.duration_ms = (
            self.metrics.end_time - self.metrics.start_time
        ).total_seconds() * 1000
        
        self.status = ExecutionStatus.SUCCESS if success else ExecutionStatus.FAILED
        self.summary = summary
        
        # Save execution record
        self._save_execution()
        
        # Print summary
        return self._get_summary()
    
    def _get_summary(self) -> dict[str, Any]:
        """Get execution summary"""
        summary = {
            "execution_id": self.execution_id,
            "agent": self.agent_name,
            "status": self.status.value,
            "metrics": self.metrics.to_dict(),
            "summary": self.summary,
            "events_count": len(self.events),
            "features_used": list(self.features),
            "errors": self.errors,
            "warnings": self.warnings,
        }
        return summary
    
    def _save_execution(self) -> None:
        """Save execution record to kernel storage"""
        agent_dir = Path(self.KERNEL_DIR) / self.agent_name
        
        # Save to executions log (append)
        executions_log = agent_dir / self.EXECUTIONS_LOG
        execution_record = {
            "execution_id": self.execution_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent": self.agent_name,
            "status": self.status.value,
            "duration_ms": self.metrics.duration_ms,
            "events_count": len(self.events),
            "features_used": list(self.features),
            "errors_count": len(self.errors),
            "warnings_count": len(self.warnings),
            "summary": self.summary,
        }
        
        with open(executions_log, "a") as f:
            f.write(json.dumps(execution_record) + "\n")
        
        # Update state file (for continuity)
        state_file = agent_dir / self.STATE_FILE
        state = {
            "last_execution_id": self.execution_id,
            "last_execution_time": self.metrics.end_time.isoformat() if self.metrics.end_time else None,
            "status": self.status.value,
            "features_used": list(self.features),
            "metrics": self.metrics.to_dict(),
        }
        
        with open(state_file, "w") as f:
            json.dump(state, f, indent=2)
        
        # Update features summary
        features_file = agent_dir / self.FEATURES_FILE
        features_data = self._load_features_summary()
        for feature in self.features:
            if feature not in features_data:
                features_data[feature] = {"count": 0, "last_used": None}
            features_data[feature]["count"] += 1
            features_data[feature]["last_used"] = datetime.now(timezone.utc).isoformat()
        
        with open(features_file, "w") as f:
            json.dump(features_data, f, indent=2)
    
    def _load_features_summary(self) -> dict[str, Any]:
        """Load existing features summary"""
        agent_dir = Path(self.KERNEL_DIR) / self.agent_name
        features_file = agent_dir / self.FEATURES_FILE
        
        if features_file.exists():
            with open(features_file, "r") as f:
                return json.load(f)
        return {}
    
    def get_state(self) -> dict[str, Any]:
        """Get current kernel state"""
        agent_dir = Path(self.KERNEL_DIR) / self.agent_name
        state_file = agent_dir / self.STATE_FILE
        
        if state_file.exists():
            with open(state_file, "r") as f:
                return json.load(f)
        return {}
    
    def get_execution_history(self, limit: int = 10) -> list[dict[str, Any]]:
        """Get recent execution history"""
        agent_dir = Path(self.KERNEL_DIR) / self.agent_name
        executions_log = agent_dir / self.EXECUTIONS_LOG
        
        executions = []
        if executions_log.exists():
            with open(executions_log, "r") as f:
                for line in f.readlines()[-limit:]:
                    try:
                        executions.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
        
        return executions
    
    def get_feature_stats(self) -> dict[str, Any]:
        """Get feature usage statistics"""
        features = self._load_features_summary()
        total_uses = sum(f["count"] for f in features.values())
        
        return {
            "total_features": len(features),
            "total_uses": total_uses,
            "features": features,
        }
    
    def print_summary(self) -> None:
        """Print execution summary to console"""
        summary = self._get_summary()
        
        print("\n" + "=" * 70)
        print(f"✅ EXECUTION SUMMARY - {self.agent_name}")
        print("=" * 70)
        print(f"Execution ID: {summary['execution_id']}")
        print(f"Status: {summary['status']}")
        print(f"Duration: {summary['metrics']['duration_ms']:.1f}ms")
        print(f"Events: {summary['events_count']}")
        print(f"Features: {', '.join(summary['features_used']) if summary['features_used'] else 'None'}")
        print(f"Success Rate: {summary['metrics']['success_rate']}")
        
        if summary['summary']:
            print(f"Summary: {summary['summary']}")
        
        if summary['errors']:
            print(f"\nErrors ({len(summary['errors'])}):")
            for error in summary['errors'][:5]:
                print(f"  - {error}")
        
        if summary['warnings']:
            print(f"\nWarnings ({len(summary['warnings'])}):")
            for warning in summary['warnings'][:5]:
                print(f"  - {warning}")
        
        print("=" * 70 + "\n")


def print_kernel_report(agent_name: str) -> None:
    """Print kernel report for an agent"""
    kernel = ExecutionKernel(agent_name)
    
    print("\n" + "=" * 70)
    print(f"📊 KERNEL REPORT - {agent_name}")
    print("=" * 70)
    
    # Execution history
    history = kernel.get_execution_history(limit=5)
    print(f"\nRecent Executions ({len(history)}):")
    for exec_record in history[-5:]:
        status_icon = "✅" if exec_record["status"] == "SUCCESS" else "❌"
        print(f"  {status_icon} {exec_record['execution_id']} | "
              f"{exec_record['duration_ms']:.0f}ms | "
              f"{exec_record['events_count']} events | "
              f"{exec_record['summary'][:30]}...")
    
    # Feature stats
    stats = kernel.get_feature_stats()
    print(f"\nFeature Usage ({stats['total_features']} features, {stats['total_uses']} total uses):")
    if stats['features']:
        for feature, data in sorted(stats['features'].items(), 
                                   key=lambda x: x[1]['count'], 
                                   reverse=True)[:5]:
            print(f"  • {feature}: {data['count']} uses (last: {data['last_used'][:10]})")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    # Demo
    kernel = ExecutionKernel("demo_agent")
    kernel.start()
    
    kernel.track_feature("task_management")
    kernel.track_feature("odoo_sync")
    kernel.track_event("task_added", {"task_id": 123, "title": "Test task"})
    kernel.track_event("odoo_synced", {"orders": 5})
    
    result = kernel.end(success=True, summary="Processed 1 task and synced Odoo")
    kernel.print_summary()
    
    print("\nFeature Stats:")
    print(json.dumps(kernel.get_feature_stats(), indent=2))
