#!/usr/bin/env python3
"""
Project: Task Scheduler
=======================

A comprehensive task scheduling system that demonstrates:
- DateTime manipulation and timezone handling
- Threading and concurrent execution
- Persistence with JSON and SQLite
- Cron-like scheduling expressions
- Task management and monitoring
- Plugin architecture for different task types
- Command-line interface
- Inter-process communication
"""

import threading
import time
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, field, asdict
from abc import ABC, abstractmethod
from queue import Queue, PriorityQueue
import argparse
import sys
import signal
import os
from pathlib import Path
import re
import subprocess
import logging
from contextlib import contextmanager

# ============================================================================
# DATA STRUCTURES AND MODELS
# ============================================================================

@dataclass
class Task:
    """Represents a scheduled task."""
    id: str
    name: str
    command: str
    schedule: str  # Cron-like expression or interval
    enabled: bool = True
    max_retries: int = 3
    timeout: int = 300  # seconds
    environment: Dict[str, str] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_run: Optional[str] = None
    next_run: Optional[str] = None
    run_count: int = 0
    failure_count: int = 0

@dataclass
class TaskExecution:
    """Represents a task execution instance."""
    id: str
    task_id: str
    status: str  # 'pending', 'running', 'completed', 'failed', 'timeout'
    start_time: str
    end_time: Optional[str] = None
    exit_code: Optional[int] = None
    output: str = ""
    error: str = ""
    retry_count: int = 0

class TaskPlugin(ABC):
    """Abstract base class for task plugins."""

    @abstractmethod
    def execute(self, task: Task) -> TaskExecution:
        """Execute the task."""
        pass

    @abstractmethod
    def validate(self, task: Task) -> bool:
        """Validate task configuration."""
        pass

# ============================================================================
# TASK PLUGINS
# ============================================================================

class ShellTaskPlugin(TaskPlugin):
    """Plugin for executing shell commands."""

    def execute(self, task: Task) -> TaskExecution:
        """Execute shell command."""
        execution = TaskExecution(
            id=f"{task.id}_{int(time.time())}",
            task_id=task.id,
            status='running',
            start_time=datetime.now().isoformat()
        )

        try:
            # Setup environment
            env = os.environ.copy()
            env.update(task.environment)

            # Execute command
            process = subprocess.Popen(
                task.command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env
            )

            # Wait for completion with timeout
            try:
                stdout, stderr = process.communicate(timeout=task.timeout)
                execution.exit_code = process.returncode
                execution.output = stdout
                execution.error = stderr
                execution.status = 'completed' if process.returncode == 0 else 'failed'
            except subprocess.TimeoutExpired:
                process.kill()
                execution.status = 'timeout'
                execution.error = f"Task timed out after {task.timeout} seconds"

        except Exception as e:
            execution.status = 'failed'
            execution.error = str(e)

        execution.end_time = datetime.now().isoformat()
        return execution

    def validate(self, task: Task) -> bool:
        """Validate shell task."""
        return bool(task.command and task.command.strip())

class PythonTaskPlugin(TaskPlugin):
    """Plugin for executing Python code."""

    def execute(self, task: Task) -> TaskExecution:
        """Execute Python code."""
        execution = TaskExecution(
            id=f"{task.id}_{int(time.time())}",
            task_id=task.id,
            status='running',
            start_time=datetime.now().isoformat()
        )

        try:
            # Create a namespace for execution
            namespace = {
                '__name__': '__main__',
                'task': task,
                'execution': execution
            }

            # Add environment variables
            namespace.update(task.environment)

            # Execute the code
            exec(task.command, namespace)
            execution.status = 'completed'
            execution.exit_code = 0

        except Exception as e:
            execution.status = 'failed'
            execution.error = str(e)
            execution.exit_code = 1

        execution.end_time = datetime.now().isoformat()
        return execution

    def validate(self, task: Task) -> bool:
        """Validate Python task."""
        try:
            compile(task.command, '<task>', 'exec')
            return True
        except SyntaxError:
            return False

# ============================================================================
# SCHEDULE PARSING
# ============================================================================

class ScheduleParser:
    """Parse and evaluate schedule expressions."""

    def __init__(self):
        """Initialize schedule parser."""
        self.interval_pattern = re.compile(r'^(\d+)([smhd])$')  # 30s, 5m, 2h, 1d
        self.cron_pattern = re.compile(r'^(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)$')

    def parse_schedule(self, schedule: str) -> Optional[Dict[str, Any]]:
        """Parse schedule expression."""
        schedule = schedule.strip().lower()

        # Handle special keywords
        if schedule == '@hourly':
            return {'type': 'cron', 'minute': 0, 'hour': '*', 'day': '*', 'month': '*', 'weekday': '*'}
        elif schedule == '@daily':
            return {'type': 'cron', 'minute': 0, 'hour': 0, 'day': '*', 'month': '*', 'weekday': '*'}
        elif schedule == '@weekly':
            return {'type': 'cron', 'minute': 0, 'hour': 0, 'day': '*', 'month': '*', 'weekday': 0}
        elif schedule == '@monthly':
            return {'type': 'cron', 'minute': 0, 'hour': 0, 'day': 1, 'month': '*', 'weekday': '*'}

        # Try interval pattern (e.g., "30s", "5m", "2h", "1d")
        interval_match = self.interval_pattern.match(schedule)
        if interval_match:
            value, unit = interval_match.groups()
            multipliers = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}
            seconds = int(value) * multipliers[unit]
            return {'type': 'interval', 'seconds': seconds}

        # Try cron pattern (minute hour day month weekday)
        cron_match = self.cron_pattern.match(schedule)
        if cron_match:
            minute, hour, day, month, weekday = cron_match.groups()
            return {
                'type': 'cron',
                'minute': self._parse_cron_field(minute, 0, 59),
                'hour': self._parse_cron_field(hour, 0, 23),
                'day': self._parse_cron_field(day, 1, 31),
                'month': self._parse_cron_field(month, 1, 12),
                'weekday': self._parse_cron_field(weekday, 0, 6)
            }

        return None

    def _parse_cron_field(self, field: str, min_val: int, max_val: int) -> Union[str, int, List[int]]:
        """Parse individual cron field."""
        if field == '*':
            return '*'

        if ',' in field:
            # Multiple values: 1,3,5
            return [int(x) for x in field.split(',') if min_val <= int(x) <= max_val]

        if '/' in field:
            # Step values: */5 or 0-20/5
            if field.startswith('*/'):
                step = int(field[2:])
                return list(range(min_val, max_val + 1, step))
            else:
                range_part, step = field.split('/')
                if '-' in range_part:
                    start, end = map(int, range_part.split('-'))
                    return list(range(start, end + 1, int(step)))

        if '-' in field:
            # Range: 1-5
            start, end = map(int, field.split('-'))
            return list(range(start, end + 1))

        # Single value
        return int(field)

    def calculate_next_run(self, schedule_dict: Dict[str, Any], last_run: Optional[datetime] = None) -> datetime:
        """Calculate next run time based on schedule."""
        now = datetime.now()
        base_time = last_run or now

        if schedule_dict['type'] == 'interval':
            return base_time + timedelta(seconds=schedule_dict['seconds'])

        elif schedule_dict['type'] == 'cron':
            return self._calculate_next_cron_run(schedule_dict, now)

        return now + timedelta(minutes=1)  # Default fallback

    def _calculate_next_cron_run(self, schedule_dict: Dict[str, Any], now: datetime) -> datetime:
        """Calculate next cron run time."""
        # Start from next minute
        next_time = now.replace(second=0, microsecond=0) + timedelta(minutes=1)

        # Find next matching time (simple implementation)
        for _ in range(366 * 24 * 60):  # Max iterations to prevent infinite loop
            if self._matches_cron_time(next_time, schedule_dict):
                return next_time
            next_time += timedelta(minutes=1)

        return now + timedelta(hours=1)  # Fallback

    def _matches_cron_time(self, dt: datetime, schedule_dict: Dict[str, Any]) -> bool:
        """Check if datetime matches cron schedule."""
        def field_matches(value: int, field: Union[str, int, List[int]]) -> bool:
            if field == '*':
                return True
            elif isinstance(field, int):
                return value == field
            elif isinstance(field, list):
                return value in field
            return False

        return (
            field_matches(dt.minute, schedule_dict['minute']) and
            field_matches(dt.hour, schedule_dict['hour']) and
            field_matches(dt.day, schedule_dict['day']) and
            field_matches(dt.month, schedule_dict['month']) and
            field_matches(dt.weekday(), schedule_dict['weekday'])
        )

# ============================================================================
# PERSISTENCE LAYER
# ============================================================================

class TaskStorage:
    """Handle task persistence."""

    def __init__(self, db_path: str = "tasks.db"):
        """Initialize task storage."""
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Initialize SQLite database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    command TEXT NOT NULL,
                    schedule TEXT NOT NULL,
                    enabled BOOLEAN DEFAULT 1,
                    max_retries INTEGER DEFAULT 3,
                    timeout INTEGER DEFAULT 300,
                    environment TEXT DEFAULT '{}',
                    dependencies TEXT DEFAULT '[]',
                    created_at TEXT,
                    last_run TEXT,
                    next_run TEXT,
                    run_count INTEGER DEFAULT 0,
                    failure_count INTEGER DEFAULT 0
                )
            ''')

            conn.execute('''
                CREATE TABLE IF NOT EXISTS executions (
                    id TEXT PRIMARY KEY,
                    task_id TEXT,
                    status TEXT,
                    start_time TEXT,
                    end_time TEXT,
                    exit_code INTEGER,
                    output TEXT,
                    error TEXT,
                    retry_count INTEGER DEFAULT 0,
                    FOREIGN KEY (task_id) REFERENCES tasks (id)
                )
            ''')

    def save_task(self, task: Task):
        """Save task to database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO tasks
                (id, name, command, schedule, enabled, max_retries, timeout,
                 environment, dependencies, created_at, last_run, next_run,
                 run_count, failure_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                task.id, task.name, task.command, task.schedule, task.enabled,
                task.max_retries, task.timeout, json.dumps(task.environment),
                json.dumps(task.dependencies), task.created_at, task.last_run,
                task.next_run, task.run_count, task.failure_count
            ))

    def load_tasks(self) -> List[Task]:
        """Load all tasks from database."""
        tasks = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('SELECT * FROM tasks')
            for row in cursor.fetchall():
                task = Task(
                    id=row[0], name=row[1], command=row[2], schedule=row[3],
                    enabled=bool(row[4]), max_retries=row[5], timeout=row[6],
                    environment=json.loads(row[7]), dependencies=json.loads(row[8]),
                    created_at=row[9], last_run=row[10], next_run=row[11],
                    run_count=row[12], failure_count=row[13]
                )
                tasks.append(task)
        return tasks

    def delete_task(self, task_id: str):
        """Delete task from database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
            conn.execute('DELETE FROM executions WHERE task_id = ?', (task_id,))

    def save_execution(self, execution: TaskExecution):
        """Save task execution to database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO executions
                (id, task_id, status, start_time, end_time, exit_code, output, error, retry_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                execution.id, execution.task_id, execution.status, execution.start_time,
                execution.end_time, execution.exit_code, execution.output,
                execution.error, execution.retry_count
            ))

    def get_executions(self, task_id: Optional[str] = None, limit: int = 100) -> List[TaskExecution]:
        """Get task executions."""
        executions = []
        with sqlite3.connect(self.db_path) as conn:
            if task_id:
                cursor = conn.execute(
                    'SELECT * FROM executions WHERE task_id = ? ORDER BY start_time DESC LIMIT ?',
                    (task_id, limit)
                )
            else:
                cursor = conn.execute(
                    'SELECT * FROM executions ORDER BY start_time DESC LIMIT ?',
                    (limit,)
                )

            for row in cursor.fetchall():
                execution = TaskExecution(
                    id=row[0], task_id=row[1], status=row[2], start_time=row[3],
                    end_time=row[4], exit_code=row[5], output=row[6],
                    error=row[7], retry_count=row[8]
                )
                executions.append(execution)

        return executions

# ============================================================================
# TASK SCHEDULER
# ============================================================================

class TaskScheduler:
    """Main task scheduler class."""

    def __init__(self, storage: Optional[TaskStorage] = None):
        """Initialize task scheduler."""
        self.storage = storage or TaskStorage()
        self.schedule_parser = ScheduleParser()
        self.plugins = {
            'shell': ShellTaskPlugin(),
            'python': PythonTaskPlugin()
        }

        self.tasks: Dict[str, Task] = {}
        self.running = False
        self.scheduler_thread: Optional[threading.Thread] = None
        self.execution_queue = PriorityQueue()
        self.executor_threads: List[threading.Thread] = []
        self.max_concurrent_tasks = 5

        # Load tasks from storage
        self.load_tasks()

        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scheduler.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def load_tasks(self):
        """Load tasks from storage."""
        for task in self.storage.load_tasks():
            self.tasks[task.id] = task
            self._update_next_run(task)

    def add_task(self, task: Task) -> bool:
        """Add a new task."""
        try:
            # Validate task
            plugin_type = self._detect_plugin_type(task)
            if plugin_type not in self.plugins:
                raise ValueError(f"Unsupported task type: {plugin_type}")

            if not self.plugins[plugin_type].validate(task):
                raise ValueError("Task validation failed")

            # Calculate next run
            self._update_next_run(task)

            # Save to storage and memory
            self.storage.save_task(task)
            self.tasks[task.id] = task

            self.logger.info(f"Added task: {task.name} ({task.id})")
            return True

        except Exception as e:
            self.logger.error(f"Failed to add task {task.name}: {e}")
            return False

    def remove_task(self, task_id: str) -> bool:
        """Remove a task."""
        try:
            if task_id in self.tasks:
                task_name = self.tasks[task_id].name
                del self.tasks[task_id]
                self.storage.delete_task(task_id)
                self.logger.info(f"Removed task: {task_name} ({task_id})")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Failed to remove task {task_id}: {e}")
            return False

    def enable_task(self, task_id: str, enabled: bool = True) -> bool:
        """Enable or disable a task."""
        try:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                task.enabled = enabled
                self.storage.save_task(task)
                status = "enabled" if enabled else "disabled"
                self.logger.info(f"Task {task.name} {status}")
                return True
            return False
        except Exception as e:
            self.logger.error(f"Failed to update task {task_id}: {e}")
            return False

    def _detect_plugin_type(self, task: Task) -> str:
        """Detect plugin type from task command."""
        command = task.command.strip()
        if command.startswith('python ') or command.startswith('#!/usr/bin/env python'):
            return 'python'
        return 'shell'

    def _update_next_run(self, task: Task):
        """Update task's next run time."""
        try:
            schedule_dict = self.schedule_parser.parse_schedule(task.schedule)
            if schedule_dict:
                last_run = None
                if task.last_run:
                    last_run = datetime.fromisoformat(task.last_run)

                next_run = self.schedule_parser.calculate_next_run(schedule_dict, last_run)
                task.next_run = next_run.isoformat()
        except Exception as e:
            self.logger.error(f"Failed to calculate next run for task {task.id}: {e}")

    def start(self):
        """Start the scheduler."""
        if self.running:
            return

        self.running = True
        self.logger.info("Starting task scheduler")

        # Start scheduler thread
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()

        # Start executor threads
        for i in range(self.max_concurrent_tasks):
            executor_thread = threading.Thread(target=self._executor_loop, daemon=True)
            executor_thread.start()
            self.executor_threads.append(executor_thread)

    def stop(self):
        """Stop the scheduler."""
        if not self.running:
            return

        self.logger.info("Stopping task scheduler")
        self.running = False

        # Wait for threads to finish
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)

        for thread in self.executor_threads:
            thread.join(timeout=5)

    def _scheduler_loop(self):
        """Main scheduler loop."""
        while self.running:
            try:
                current_time = datetime.now()

                for task in self.tasks.values():
                    if not task.enabled:
                        continue

                    if task.next_run and datetime.fromisoformat(task.next_run) <= current_time:
                        # Check dependencies
                        if self._check_dependencies(task):
                            # Queue task for execution
                            priority = 0  # Higher priority = lower number
                            self.execution_queue.put((priority, current_time.timestamp(), task.id))
                            self.logger.info(f"Queued task for execution: {task.name}")

                            # Update next run time
                            self._update_next_run(task)
                            self.storage.save_task(task)

                # Sleep for a short interval
                time.sleep(1)

            except Exception as e:
                self.logger.error(f"Error in scheduler loop: {e}")
                time.sleep(5)

    def _executor_loop(self):
        """Task executor loop."""
        while self.running:
            try:
                # Get task from queue (blocks until available)
                _, _, task_id = self.execution_queue.get(timeout=1)

                if task_id in self.tasks:
                    task = self.tasks[task_id]
                    self._execute_task(task)

                self.execution_queue.task_done()

            except:
                continue  # Timeout or other error, continue

    def _check_dependencies(self, task: Task) -> bool:
        """Check if task dependencies are satisfied."""
        if not task.dependencies:
            return True

        # Check if all dependency tasks have completed successfully recently
        for dep_task_id in task.dependencies:
            if dep_task_id not in self.tasks:
                return False

            # Get recent executions for dependency
            recent_executions = self.storage.get_executions(dep_task_id, limit=1)
            if not recent_executions or recent_executions[0].status != 'completed':
                return False

        return True

    def _execute_task(self, task: Task):
        """Execute a task."""
        try:
            self.logger.info(f"Executing task: {task.name}")

            # Update task statistics
            task.run_count += 1
            task.last_run = datetime.now().isoformat()

            # Detect plugin type and execute
            plugin_type = self._detect_plugin_type(task)
            plugin = self.plugins[plugin_type]

            execution = plugin.execute(task)

            # Handle retries for failed tasks
            if execution.status == 'failed' and execution.retry_count < task.max_retries:
                execution.retry_count += 1
                self.logger.info(f"Retrying task {task.name} (attempt {execution.retry_count + 1})")

                # Retry after a delay
                time.sleep(2 ** execution.retry_count)  # Exponential backoff
                execution = plugin.execute(task)

            # Update failure count
            if execution.status == 'failed':
                task.failure_count += 1

            # Save execution and task
            self.storage.save_execution(execution)
            self.storage.save_task(task)

            # Log result
            if execution.status == 'completed':
                self.logger.info(f"Task completed successfully: {task.name}")
            else:
                self.logger.error(f"Task failed: {task.name} - {execution.error}")

        except Exception as e:
            self.logger.error(f"Error executing task {task.name}: {e}")

    def get_task_status(self, task_id: Optional[str] = None) -> Dict[str, Any]:
        """Get status of tasks."""
        if task_id:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                executions = self.storage.get_executions(task_id, limit=5)
                return {
                    'task': asdict(task),
                    'recent_executions': [asdict(ex) for ex in executions]
                }
            return {}

        # Return status of all tasks
        status = {
            'running': self.running,
            'total_tasks': len(self.tasks),
            'enabled_tasks': len([t for t in self.tasks.values() if t.enabled]),
            'tasks': []
        }

        for task in self.tasks.values():
            task_info = asdict(task)
            recent_executions = self.storage.get_executions(task.id, limit=1)
            task_info['last_execution'] = asdict(recent_executions[0]) if recent_executions else None
            status['tasks'].append(task_info)

        return status

# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main function with command line interface."""
    parser = argparse.ArgumentParser(description="Task Scheduler")
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Start command
    start_parser = subparsers.add_parser('start', help='Start the scheduler')
    start_parser.add_argument('--daemon', action='store_true', help='Run as daemon')

    # Stop command
    stop_parser = subparsers.add_parser('stop', help='Stop the scheduler')

    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new task')
    add_parser.add_argument('name', help='Task name')
    add_parser.add_argument('schedule', help='Schedule expression (e.g., "*/5 * * * *", "30s", "@hourly")')
    add_parser.add_argument('command', help='Command to execute')
    add_parser.add_argument('--timeout', type=int, default=300, help='Timeout in seconds')
    add_parser.add_argument('--retries', type=int, default=3, help='Maximum retries')

    # List command
    list_parser = subparsers.add_parser('list', help='List all tasks')

    # Remove command
    remove_parser = subparsers.add_parser('remove', help='Remove a task')
    remove_parser.add_argument('task_id', help='Task ID to remove')

    # Enable/disable commands
    enable_parser = subparsers.add_parser('enable', help='Enable a task')
    enable_parser.add_argument('task_id', help='Task ID to enable')

    disable_parser = subparsers.add_parser('disable', help='Disable a task')
    disable_parser.add_argument('task_id', help='Task ID to disable')

    # Status command
    status_parser = subparsers.add_parser('status', help='Show task status')
    status_parser.add_argument('--task-id', help='Show status for specific task')

    # Logs command
    logs_parser = subparsers.add_parser('logs', help='Show execution logs')
    logs_parser.add_argument('--task-id', help='Show logs for specific task')
    logs_parser.add_argument('--limit', type=int, default=20, help='Number of log entries')

    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run demonstration')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    scheduler = TaskScheduler()

    try:
        if args.command == 'demo':
            print("⏰ Task Scheduler Demo")
            print("=" * 50)

            # Create demo tasks
            demo_tasks = [
                Task(
                    id="demo_hello",
                    name="Hello World",
                    command="echo 'Hello from scheduled task!'",
                    schedule="10s"  # Every 10 seconds
                ),
                Task(
                    id="demo_python",
                    name="Python Task",
                    command="print(f'Python task executed at {datetime.now()}')",
                    schedule="15s"
                ),
                Task(
                    id="demo_date",
                    name="Show Date",
                    command="date",
                    schedule="*/30 * * * *"  # Every 30 minutes (cron)
                )
            ]

            # Add demo tasks
            for task in demo_tasks:
                success = scheduler.add_task(task)
                print(f"{'✓' if success else '✗'} Added task: {task.name}")

            print(f"\n📋 Task Status:")
            status = scheduler.get_task_status()
            for task_info in status['tasks']:
                next_run = task_info.get('next_run', 'Not scheduled')
                print(f"  {task_info['name']}: {task_info['schedule']} (next: {next_run})")

            print(f"\n🚀 Starting scheduler for demo...")
            scheduler.start()

            # Run for 30 seconds
            try:
                time.sleep(30)
            except KeyboardInterrupt:
                pass

            print(f"\n📊 Demo Results:")
            for task in demo_tasks:
                executions = scheduler.storage.get_executions(task.id, limit=5)
                print(f"  {task.name}: {len(executions)} executions")
                for ex in executions:
                    status_emoji = "✓" if ex.status == "completed" else "✗"
                    print(f"    {status_emoji} {ex.start_time} - {ex.status}")

            scheduler.stop()
            print("\n✅ Demo completed!")
            return

        elif args.command == 'add':
            task = Task(
                id=f"task_{int(time.time())}",
                name=args.name,
                command=args.command,
                schedule=args.schedule,
                timeout=args.timeout,
                max_retries=args.retries
            )

            success = scheduler.add_task(task)
            if success:
                print(f"✓ Task '{args.name}' added successfully (ID: {task.id})")
            else:
                print(f"✗ Failed to add task '{args.name}'")

        elif args.command == 'list':
            status = scheduler.get_task_status()
            if not status['tasks']:
                print("No tasks found")
                return

            print(f"Tasks ({status['total_tasks']} total, {status['enabled_tasks']} enabled):")
            print("-" * 80)
            for task_info in status['tasks']:
                enabled = "✓" if task_info['enabled'] else "✗"
                print(f"{enabled} {task_info['id']}: {task_info['name']}")
                print(f"    Schedule: {task_info['schedule']}")
                print(f"    Next run: {task_info.get('next_run', 'Not scheduled')}")
                print(f"    Runs: {task_info['run_count']}, Failures: {task_info['failure_count']}")
                print()

        elif args.command == 'remove':
            success = scheduler.remove_task(args.task_id)
            if success:
                print(f"✓ Task '{args.task_id}' removed successfully")
            else:
                print(f"✗ Task '{args.task_id}' not found")

        elif args.command == 'enable':
            success = scheduler.enable_task(args.task_id, True)
            if success:
                print(f"✓ Task '{args.task_id}' enabled")
            else:
                print(f"✗ Task '{args.task_id}' not found")

        elif args.command == 'disable':
            success = scheduler.enable_task(args.task_id, False)
            if success:
                print(f"✓ Task '{args.task_id}' disabled")
            else:
                print(f"✗ Task '{args.task_id}' not found")

        elif args.command == 'status':
            status = scheduler.get_task_status(args.task_id)
            if args.task_id:
                if status:
                    task_info = status['task']
                    print(f"Task: {task_info['name']} ({task_info['id']})")
                    print(f"Schedule: {task_info['schedule']}")
                    print(f"Enabled: {task_info['enabled']}")
                    print(f"Next run: {task_info.get('next_run', 'Not scheduled')}")
                    print(f"Runs: {task_info['run_count']}, Failures: {task_info['failure_count']}")

                    if status['recent_executions']:
                        print(f"\nRecent executions:")
                        for ex in status['recent_executions']:
                            print(f"  {ex['start_time']}: {ex['status']}")
                else:
                    print(f"Task '{args.task_id}' not found")
            else:
                print(f"Scheduler running: {status['running']}")
                print(f"Total tasks: {status['total_tasks']}")
                print(f"Enabled tasks: {status['enabled_tasks']}")

        elif args.command == 'logs':
            executions = scheduler.storage.get_executions(args.task_id, args.limit)
            if not executions:
                print("No execution logs found")
                return

            print(f"Execution logs ({len(executions)} entries):")
            print("-" * 80)
            for ex in executions:
                status_emoji = "✓" if ex.status == "completed" else "✗"
                print(f"{status_emoji} {ex.start_time} - {ex.task_id} - {ex.status}")
                if ex.output:
                    print(f"    Output: {ex.output[:100]}...")
                if ex.error:
                    print(f"    Error: {ex.error[:100]}...")
                print()

        elif args.command == 'start':
            print("Starting task scheduler...")
            scheduler.start()

            # Handle shutdown gracefully
            def signal_handler(signum, frame):
                print("\nShutting down scheduler...")
                scheduler.stop()
                sys.exit(0)

            signal.signal(signal.SIGINT, signal_handler)
            signal.signal(signal.SIGTERM, signal_handler)

            try:
                while scheduler.running:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nShutting down scheduler...")
                scheduler.stop()

    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    main()