#!/usr/bin/env python3
"""
Advanced Features: Context Managers
===================================

This file covers:
- Understanding context managers and the 'with' statement
- Creating custom context managers with __enter__ and __exit__
- Using contextlib for simpler context managers
- Nested context managers
- Exception handling in context managers
- Real-world use cases and patterns
- Performance and resource management benefits
"""

import os
import time
import tempfile
import threading
from contextlib import contextmanager, ExitStack, suppress, closing
from typing import Optional, Any, IO
import sqlite3

# ============================================================================
# CONTEXT MANAGER BASICS
# ============================================================================

print("CONTEXT MANAGER BASICS")
print("="*40)

# Built-in context managers demonstration
def demonstrate_builtin_context_managers():
    """Show common built-in context managers."""

    # File handling - most common context manager
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False)
    filename = temp_file.name
    temp_file.close()

    print("1. File context manager:")
    with open(filename, 'w') as f:
        f.write("Hello, World!\n")
        f.write("Context managers ensure proper cleanup.\n")
        print(f"   File written: {filename}")
        print(f"   File closed automatically: {f.closed}")

    # File is automatically closed here
    with open(filename, 'r') as f:
        content = f.read()
        print(f"   Content read: {content.strip()}")

    # Clean up
    os.unlink(filename)

    # Thread locks
    print("\n2. Threading lock context manager:")
    lock = threading.Lock()

    def worker_function(worker_id):
        with lock:
            print(f"   Worker {worker_id} acquired lock")
            time.sleep(0.1)  # Simulate work
            print(f"   Worker {worker_id} releasing lock")
        # Lock automatically released here

    # Simulate multiple workers (in sequence for clarity)
    for i in range(3):
        worker_function(i)

demonstrate_builtin_context_managers()

# ============================================================================
# CREATING CUSTOM CONTEXT MANAGERS (CLASS-BASED)
# ============================================================================

print("\n\nCUSTOM CONTEXT MANAGERS (CLASS-BASED)")
print("="*40)

class TimingContext:
    """Context manager to measure execution time."""

    def __init__(self, operation_name="Operation"):
        self.operation_name = operation_name
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        """Called when entering the 'with' block."""
        print(f"Starting {self.operation_name}...")
        self.start_time = time.time()
        return self  # Return self to allow access to the context manager

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Called when exiting the 'with' block."""
        self.end_time = time.time()
        duration = self.end_time - self.start_time

        if exc_type is None:
            print(f"{self.operation_name} completed in {duration:.4f} seconds")
        else:
            print(f"{self.operation_name} failed after {duration:.4f} seconds")
            print(f"Exception: {exc_type.__name__}: {exc_val}")

        # Return False to propagate any exception
        return False

    def get_duration(self):
        """Get the measured duration."""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None

# Using the custom timing context manager
print("Testing TimingContext:")

with TimingContext("Fast operation") as timer:
    time.sleep(0.1)
    result = sum(range(1000))

print(f"Final duration: {timer.get_duration():.4f} seconds")

# Test with exception
print("\nTesting with exception:")
try:
    with TimingContext("Operation that fails"):
        time.sleep(0.05)
        raise ValueError("Something went wrong!")
except ValueError as e:
    print(f"Caught exception: {e}")

# ============================================================================
# DATABASE CONNECTION CONTEXT MANAGER
# ============================================================================

print("\n\nDATABASE CONNECTION CONTEXT MANAGER")
print("="*40)

class DatabaseConnection:
    """Context manager for database connections with transaction handling."""

    def __init__(self, database_path=":memory:"):
        self.database_path = database_path
        self.connection = None
        self.transaction_started = False

    def __enter__(self):
        """Establish database connection and start transaction."""
        print(f"Connecting to database: {self.database_path}")
        self.connection = sqlite3.connect(self.database_path)
        self.connection.execute("BEGIN TRANSACTION")
        self.transaction_started = True
        print("Transaction started")
        return self.connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Handle transaction commit/rollback and close connection."""
        if self.connection:
            if exc_type is None:
                # No exception - commit transaction
                self.connection.execute("COMMIT")
                print("Transaction committed")
            else:
                # Exception occurred - rollback transaction
                self.connection.execute("ROLLBACK")
                print(f"Transaction rolled back due to: {exc_type.__name__}")

            self.connection.close()
            print("Database connection closed")

        # Don't suppress exceptions
        return False

# Test database context manager
print("Testing DatabaseConnection:")

with DatabaseConnection() as conn:
    # Create table and insert data
    conn.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE
        )
    ''')

    conn.execute("INSERT INTO users (name, email) VALUES (?, ?)",
                 ("Alice", "alice@example.com"))
    conn.execute("INSERT INTO users (name, email) VALUES (?, ?)",
                 ("Bob", "bob@example.com"))

    # Query data
    cursor = conn.execute("SELECT * FROM users")
    users = cursor.fetchall()
    print(f"Inserted users: {users}")

# Test with exception (rollback)
print("\nTesting with constraint violation:")
try:
    with DatabaseConnection() as conn:
        conn.execute('''
            CREATE TABLE products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE
            )
        ''')

        conn.execute("INSERT INTO products (name) VALUES (?)", ("Widget",))
        # This will cause a constraint violation
        conn.execute("INSERT INTO products (name) VALUES (?)", ("Widget",))

except sqlite3.IntegrityError as e:
    print(f"Caught database error: {e}")

# ============================================================================
# CONTEXTLIB-BASED CONTEXT MANAGERS
# ============================================================================

print("\n\nCONTEXTLIB-BASED CONTEXT MANAGERS")
print("="*40)

@contextmanager
def temporary_directory():
    """Context manager that creates and cleans up a temporary directory."""
    temp_dir = tempfile.mkdtemp()
    print(f"Created temporary directory: {temp_dir}")

    try:
        yield temp_dir
    finally:
        # Cleanup
        import shutil
        shutil.rmtree(temp_dir)
        print(f"Cleaned up temporary directory: {temp_dir}")

@contextmanager
def changing_directory(path):
    """Context manager to temporarily change working directory."""
    original_dir = os.getcwd()
    print(f"Changing directory from {original_dir} to {path}")

    try:
        os.chdir(path)
        yield path
    finally:
        os.chdir(original_dir)
        print(f"Restored directory to {original_dir}")

@contextmanager
def suppressed_output():
    """Context manager to suppress stdout temporarily."""
    import sys
    from io import StringIO

    original_stdout = sys.stdout
    temp_stdout = StringIO()

    try:
        print("Suppressing output...")
        sys.stdout = temp_stdout
        yield temp_stdout
    finally:
        sys.stdout = original_stdout
        suppressed_content = temp_stdout.getvalue()
        print(f"Restored output. Suppressed: {len(suppressed_content)} characters")

# Test contextlib-based context managers
print("Testing contextlib context managers:")

print("\n1. Temporary directory:")
with temporary_directory() as temp_dir:
    # Create a file in the temporary directory
    test_file = os.path.join(temp_dir, "test.txt")
    with open(test_file, 'w') as f:
        f.write("Temporary file content")
    print(f"   Created file: {test_file}")

print("\n2. Changing directory:")
original_cwd = os.getcwd()
with changing_directory(tempfile.gettempdir()):
    current_dir = os.getcwd()
    print(f"   Currently in: {current_dir}")

print("\n3. Suppressed output:")
with suppressed_output() as output_buffer:
    print("This output is suppressed")
    print("So is this")
    print("And this too")

# ============================================================================
# NESTED CONTEXT MANAGERS
# ============================================================================

print("\n\nNESTED CONTEXT MANAGERS")
print("="*40)

def demonstrate_nested_context_managers():
    """Show different ways to handle multiple context managers."""

    # Method 1: Nested with statements
    print("1. Nested with statements:")
    temp_dir1 = tempfile.mkdtemp()
    temp_dir2 = tempfile.mkdtemp()

    try:
        with open(os.path.join(temp_dir1, "file1.txt"), 'w') as f1:
            with open(os.path.join(temp_dir2, "file2.txt"), 'w') as f2:
                f1.write("Content 1")
                f2.write("Content 2")
                print("   Both files written")
    finally:
        import shutil
        shutil.rmtree(temp_dir1)
        shutil.rmtree(temp_dir2)

    # Method 2: Multiple context managers in one with statement
    print("\n2. Multiple context managers in one statement:")
    with temporary_directory() as temp_dir, \
         TimingContext("File operations") as timer:

        file1 = os.path.join(temp_dir, "data1.txt")
        file2 = os.path.join(temp_dir, "data2.txt")

        with open(file1, 'w') as f1, open(file2, 'w') as f2:
            f1.write("Data file 1")
            f2.write("Data file 2")
            print("   Multiple files created")

    # Method 3: Using ExitStack for dynamic context managers
    print("\n3. Using ExitStack for dynamic context managers:")
    with ExitStack() as stack:
        # Add context managers dynamically
        temp_dir = stack.enter_context(temporary_directory())
        timer = stack.enter_context(TimingContext("Dynamic operations"))

        # Conditionally add more context managers
        files = []
        for i in range(3):
            filename = os.path.join(temp_dir, f"file_{i}.txt")
            f = stack.enter_context(open(filename, 'w'))
            f.write(f"Content {i}")
            files.append(filename)

        print(f"   Created {len(files)} files dynamically")

demonstrate_nested_context_managers()

# ============================================================================
# ADVANCED CONTEXT MANAGER PATTERNS
# ============================================================================

print("\n\nADVANCED CONTEXT MANAGER PATTERNS")
print("="*40)

class ResourcePool:
    """Context manager for managing a pool of resources."""

    def __init__(self, resource_factory, pool_size=5):
        self.resource_factory = resource_factory
        self.pool = []
        self.in_use = set()
        self.pool_size = pool_size

        # Pre-populate pool
        for _ in range(pool_size):
            self.pool.append(resource_factory())

    def __enter__(self):
        """Get a resource from the pool."""
        if self.pool:
            resource = self.pool.pop()
            self.in_use.add(resource)
            print(f"Acquired resource from pool (pool size: {len(self.pool)})")
            return resource
        else:
            raise RuntimeError("No resources available in pool")

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Return resource to the pool."""
        # In a real implementation, you'd need to track which resource to return
        # This is simplified for demonstration
        if self.in_use:
            resource = self.in_use.pop()
            self.pool.append(resource)
            print(f"Returned resource to pool (pool size: {len(self.pool)})")

@contextmanager
def atomic_operation(operations):
    """Context manager for atomic operations with rollback capability."""
    completed_operations = []
    print(f"Starting atomic operation with {len(operations)} steps")

    try:
        for i, operation in enumerate(operations):
            print(f"  Executing step {i+1}: {operation['description']}")
            result = operation['execute']()
            completed_operations.append((operation, result))
            operation['completed'] = True

        yield completed_operations

    except Exception as e:
        print(f"Operation failed at step {len(completed_operations)+1}: {e}")
        print("Rolling back completed operations...")

        # Rollback in reverse order
        for operation, result in reversed(completed_operations):
            if 'rollback' in operation:
                try:
                    operation['rollback'](result)
                    print(f"  Rolled back: {operation['description']}")
                except Exception as rollback_error:
                    print(f"  Rollback failed for {operation['description']}: {rollback_error}")

        raise  # Re-raise the original exception

# Test advanced patterns
print("Testing ResourcePool:")

def create_dummy_resource():
    """Factory function for creating dummy resources."""
    return f"Resource_{id(object())}"

pool = ResourcePool(create_dummy_resource, pool_size=2)

# Use resources from pool
with pool as resource1:
    print(f"  Using resource: {resource1}")
    with pool as resource2:
        print(f"  Using resource: {resource2}")

print("\nTesting atomic operations:")

# Define operations that can be rolled back
operations = [
    {
        'description': 'Create temporary file',
        'execute': lambda: tempfile.NamedTemporaryFile(delete=False),
        'rollback': lambda result: os.unlink(result.name)
    },
    {
        'description': 'Write to file',
        'execute': lambda: "File content written",
        'rollback': lambda result: print(f"Undoing write: {result}")
    },
    {
        'description': 'Validate data',
        'execute': lambda: "Data validated",
        'rollback': lambda result: print(f"Undoing validation: {result}")
    }
]

try:
    with atomic_operation(operations[:2]) as results:  # Only first 2 operations
        print(f"All operations completed successfully: {len(results)} steps")
except Exception as e:
    print(f"Atomic operation failed: {e}")

# Test with failure
operations_with_failure = operations + [
    {
        'description': 'Failing operation',
        'execute': lambda: exec('raise ValueError("Simulated failure")'),
        'rollback': lambda result: print("Rolling back failed operation")
    }
]

try:
    with atomic_operation(operations_with_failure):
        pass
except ValueError as e:
    print(f"Expected failure caught: {e}")

# ============================================================================
# CONTEXTLIB UTILITIES
# ============================================================================

print("\n\nCONTEXTLIB UTILITIES")
print("="*40)

def demonstrate_contextlib_utilities():
    """Show useful contextlib utilities."""

    # suppress - ignore specific exceptions
    print("1. contextlib.suppress:")
    with suppress(FileNotFoundError):
        # This won't raise an error if file doesn't exist
        os.remove("nonexistent_file.txt")
        print("   File removed (or didn't exist)")

    with suppress(ZeroDivisionError, ValueError):
        result = 10 / 0  # This would normally raise ZeroDivisionError
        print(f"   Result: {result}")

    print("   No exceptions were raised")

    # closing - ensure an object is closed
    print("\n2. contextlib.closing:")
    from urllib.request import urlopen

    # Simulate a resource that needs closing
    class MyResource:
        def __init__(self, name):
            self.name = name
            print(f"   Opened resource: {name}")

        def close(self):
            print(f"   Closed resource: {self.name}")

        def read(self):
            return f"Data from {self.name}"

    with closing(MyResource("test_resource")) as resource:
        data = resource.read()
        print(f"   Read: {data}")
    # Resource automatically closed here

    # ExitStack for programmatic context management
    print("\n3. ExitStack for programmatic management:")
    filenames = ["file1.txt", "file2.txt", "file3.txt"]

    with ExitStack() as stack:
        temp_dir = stack.enter_context(temporary_directory())
        files = []

        for filename in filenames:
            filepath = os.path.join(temp_dir, filename)
            f = stack.enter_context(open(filepath, 'w'))
            f.write(f"Content of {filename}")
            files.append(filepath)

        print(f"   Opened {len(files)} files in context stack")

    # All files and temp directory cleaned up automatically

demonstrate_contextlib_utilities()

# ============================================================================
# ASYNC CONTEXT MANAGERS
# ============================================================================

print("\n\nASYNC CONTEXT MANAGERS")
print("="*40)

# Note: This demonstrates the concept, but requires async execution
async_context_manager_example = '''
import asyncio
from contextlib import asynccontextmanager

class AsyncDatabaseConnection:
    """Async context manager for database connections."""

    async def __aenter__(self):
        print("Async: Connecting to database...")
        await asyncio.sleep(0.1)  # Simulate async connection
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print("Async: Closing database connection...")
        await asyncio.sleep(0.1)  # Simulate async cleanup
        return False

@asynccontextmanager
async def async_timer(operation_name):
    """Async context manager using asynccontextmanager decorator."""
    print(f"Async: Starting {operation_name}")
    start_time = asyncio.get_event_loop().time()

    try:
        yield
    finally:
        end_time = asyncio.get_event_loop().time()
        print(f"Async: {operation_name} took {end_time - start_time:.4f} seconds")

# Usage example:
async def main():
    async with AsyncDatabaseConnection() as conn:
        async with async_timer("Database operation"):
            await asyncio.sleep(0.2)  # Simulate async work
            print("Async: Database operation completed")

# To run: asyncio.run(main())
'''

print("Async context manager example (conceptual):")
print("```python")
print(async_context_manager_example)
print("```")

# ============================================================================
# PERFORMANCE AND RESOURCE MANAGEMENT
# ============================================================================

print("\n\nPERFORMANCE AND RESOURCE MANAGEMENT")
print("="*40)

def demonstrate_resource_management():
    """Show the importance of proper resource management."""

    # Example: File handle leakage without context managers
    def bad_file_handling():
        """Demonstrates resource leakage."""
        files = []
        try:
            for i in range(5):
                f = open(f"/tmp/test_{i}.txt", 'w')  # No context manager!
                f.write(f"Test file {i}")
                files.append(f)
                # Files are not explicitly closed - resource leak!
        except Exception:
            pass
        finally:
            # Manual cleanup
            for f in files:
                if not f.closed:
                    f.close()

    def good_file_handling():
        """Proper resource management with context managers."""
        for i in range(5):
            temp_file = tempfile.NamedTemporaryFile(mode='w', delete=True)
            with open(temp_file.name, 'w') as f:  # Context manager!
                f.write(f"Test file {i}")
                # File automatically closed when leaving context

    print("Resource management comparison:")
    print("  Bad: Manual file handling - risk of resource leaks")
    print("  Good: Context managers - guaranteed cleanup")

    # Memory usage context manager
    @contextmanager
    def memory_monitor(operation_name):
        """Monitor memory usage during operation."""
        try:
            import psutil
            process = psutil.Process()
            start_memory = process.memory_info().rss / 1024 / 1024  # MB

            print(f"Memory before {operation_name}: {start_memory:.2f} MB")
            yield

            end_memory = process.memory_info().rss / 1024 / 1024  # MB
            print(f"Memory after {operation_name}: {end_memory:.2f} MB")
            print(f"Memory change: {end_memory - start_memory:.2f} MB")

        except ImportError:
            print(f"Memory monitoring for {operation_name} (psutil not available)")
            yield

    # Test memory monitoring
    with memory_monitor("Large list creation"):
        large_list = list(range(100000))
        del large_list

demonstrate_resource_management()

print("\n" + "="*50)
print("CONTEXT MANAGER BEST PRACTICES:")
print("="*50)
print("1. Always use context managers for resource management")
print("2. Implement both __enter__ and __exit__ in class-based managers")
print("3. Use @contextmanager decorator for simple cases")
print("4. Handle exceptions properly in __exit__ method")
print("5. Return False from __exit__ to propagate exceptions")
print("6. Use ExitStack for dynamic context management")
print("7. Consider using suppress() for expected exceptions")
print("8. Ensure cleanup happens in finally blocks")
print("9. Use async context managers for async resources")
print("10. Test both success and failure scenarios")