#!/usr/bin/env python3
"""
File I/O: File Operations and Data Persistence
==============================================

This file covers:
- Reading and writing text files
- Binary file operations
- Working with CSV, JSON, and other formats
- File system operations
- Path manipulation with pathlib
- Context managers for safe file handling
- Error handling for file operations
- Performance considerations
"""

import os
import sys
import json
import csv
import pickle
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
import tempfile

# ============================================================================
# BASIC FILE OPERATIONS
# ============================================================================

print("BASIC FILE OPERATIONS")
print("="*40)

# Create a temporary directory for our examples
temp_dir = tempfile.mkdtemp()
print(f"Working in temporary directory: {temp_dir}")

# Writing to a file
def write_text_file():
    """Demonstrate basic file writing."""
    filename = os.path.join(temp_dir, "sample.txt")

    # Method 1: Traditional file handling
    file_handle = open(filename, 'w')
    file_handle.write("Hello, World!\n")
    file_handle.write("This is a sample file.\n")
    file_handle.close()

    print(f"Created file: {filename}")
    return filename

# Reading from a file
def read_text_file(filename):
    """Demonstrate basic file reading."""
    # Method 1: Read entire file
    with open(filename, 'r') as file:
        content = file.read()
        print("File content (read()):")
        print(repr(content))

    # Method 2: Read line by line
    with open(filename, 'r') as file:
        print("\nFile content (line by line):")
        for line_num, line in enumerate(file, 1):
            print(f"  Line {line_num}: {repr(line)}")

    # Method 3: Read all lines into list
    with open(filename, 'r') as file:
        lines = file.readlines()
        print(f"\nFile content (readlines()): {lines}")

# Test basic operations
filename = write_text_file()
read_text_file(filename)

# ============================================================================
# CONTEXT MANAGERS FOR SAFE FILE HANDLING
# ============================================================================

print("\n\nCONTEXT MANAGERS")
print("="*40)

def safe_file_operations():
    """Demonstrate context managers for safe file handling."""
    filename = os.path.join(temp_dir, "safe_file.txt")

    # Writing with context manager
    try:
        with open(filename, 'w') as file:
            file.write("Line 1\n")
            file.write("Line 2\n")
            file.write("Line 3\n")
            # File automatically closed even if exception occurs

        print(f"Successfully wrote to {filename}")

        # Reading with context manager
        with open(filename, 'r') as file:
            content = file.read()
            print(f"Content: {repr(content)}")

    except IOError as e:
        print(f"File operation error: {e}")

    # File is guaranteed to be closed here
    return filename

safe_filename = safe_file_operations()

# ============================================================================
# FILE MODES AND ENCODING
# ============================================================================

print("\n\nFILE MODES AND ENCODING")
print("="*40)

def demonstrate_file_modes():
    """Show different file opening modes."""
    base_filename = os.path.join(temp_dir, "modes_test.txt")

    # Create initial file
    with open(base_filename, 'w') as f:
        f.write("Initial content\n")

    modes_info = {
        'r': "Read only (default)",
        'w': "Write only (overwrites existing)",
        'a': "Append only",
        'x': "Exclusive creation (fails if exists)",
        'r+': "Read and write",
        'w+': "Write and read (overwrites)",
        'a+': "Append and read"
    }

    print("File mode explanations:")
    for mode, description in modes_info.items():
        print(f"  '{mode}': {description}")

    # Demonstrate append mode
    append_filename = os.path.join(temp_dir, "append_test.txt")
    with open(append_filename, 'w') as f:
        f.write("First line\n")

    with open(append_filename, 'a') as f:
        f.write("Second line\n")
        f.write("Third line\n")

    with open(append_filename, 'r') as f:
        print(f"\nAppend test result:\n{f.read()}")

    # Demonstrate encoding
    unicode_filename = os.path.join(temp_dir, "unicode_test.txt")
    unicode_text = "Hello 世界! 🐍 Python"

    # Write with UTF-8 encoding
    with open(unicode_filename, 'w', encoding='utf-8') as f:
        f.write(unicode_text)

    # Read with UTF-8 encoding
    with open(unicode_filename, 'r', encoding='utf-8') as f:
        content = f.read()
        print(f"Unicode content: {content}")

demonstrate_file_modes()

# ============================================================================
# WORKING WITH DIFFERENT FILE FORMATS
# ============================================================================

print("\n\nWORKING WITH DIFFERENT FILE FORMATS")
print("="*40)

# JSON files
def json_operations():
    """Demonstrate JSON file operations."""
    json_filename = os.path.join(temp_dir, "data.json")

    # Sample data
    data = {
        "users": [
            {"id": 1, "name": "Alice", "age": 30, "active": True},
            {"id": 2, "name": "Bob", "age": 25, "active": False},
            {"id": 3, "name": "Charlie", "age": 35, "active": True}
        ],
        "metadata": {
            "version": "1.0",
            "created": "2024-01-01",
            "total_users": 3
        }
    }

    # Writing JSON
    with open(json_filename, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"JSON data written to {json_filename}")

    # Reading JSON
    with open(json_filename, 'r') as f:
        loaded_data = json.load(f)

    print("Loaded JSON data:")
    print(f"  Total users: {loaded_data['metadata']['total_users']}")
    for user in loaded_data['users']:
        status = "active" if user['active'] else "inactive"
        print(f"  User {user['id']}: {user['name']} ({user['age']}) - {status}")

    return json_filename

# CSV files
def csv_operations():
    """Demonstrate CSV file operations."""
    csv_filename = os.path.join(temp_dir, "employees.csv")

    # Sample data
    employees = [
        {"name": "Alice Johnson", "department": "Engineering", "salary": 85000, "hire_date": "2020-01-15"},
        {"name": "Bob Smith", "department": "Marketing", "salary": 65000, "hire_date": "2019-03-22"},
        {"name": "Charlie Brown", "department": "Engineering", "salary": 92000, "hire_date": "2018-07-10"},
        {"name": "Diana Prince", "department": "HR", "salary": 70000, "hire_date": "2021-11-05"}
    ]

    # Writing CSV with DictWriter
    with open(csv_filename, 'w', newline='') as f:
        fieldnames = ["name", "department", "salary", "hire_date"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(employees)

    print(f"CSV data written to {csv_filename}")

    # Reading CSV with DictReader
    with open(csv_filename, 'r') as f:
        reader = csv.DictReader(f)
        print("CSV data:")
        for row in reader:
            print(f"  {row['name']}: {row['department']}, ${row['salary']}")

    # Reading CSV as regular lists
    with open(csv_filename, 'r') as f:
        reader = csv.reader(f)
        rows = list(reader)
        print(f"\nCSV as lists (first 2 rows):")
        for i, row in enumerate(rows[:2]):
            print(f"  Row {i}: {row}")

    return csv_filename

json_operations()
csv_operations()

# ============================================================================
# BINARY FILE OPERATIONS
# ============================================================================

print("\n\nBINARY FILE OPERATIONS")
print("="*40)

def binary_file_operations():
    """Demonstrate binary file handling."""

    # Writing binary data
    binary_filename = os.path.join(temp_dir, "binary_data.bin")

    # Create some sample binary data
    data = bytes([0, 1, 2, 3, 255, 254, 253, 252])

    with open(binary_filename, 'wb') as f:
        f.write(data)

    print(f"Written binary data: {list(data)}")

    # Reading binary data
    with open(binary_filename, 'rb') as f:
        read_data = f.read()

    print(f"Read binary data: {list(read_data)}")

    # Working with pickle (Python object serialization)
    pickle_filename = os.path.join(temp_dir, "objects.pickle")

    # Complex Python objects
    python_objects = {
        "numbers": [1, 2, 3, 4, 5],
        "person": {"name": "Alice", "age": 30},
        "nested": {"a": {"b": {"c": "deep value"}}},
        "mixed": [1, "string", [2, 3], {"key": "value"}]
    }

    # Serialize objects
    with open(pickle_filename, 'wb') as f:
        pickle.dump(python_objects, f)

    print(f"Pickled objects to {pickle_filename}")

    # Deserialize objects
    with open(pickle_filename, 'rb') as f:
        loaded_objects = pickle.load(f)

    print("Loaded pickled objects:")
    for key, value in loaded_objects.items():
        print(f"  {key}: {value}")

binary_file_operations()

# ============================================================================
# PATH MANIPULATION WITH PATHLIB
# ============================================================================

print("\n\nPATH MANIPULATION WITH PATHLIB")
print("="*40)

def pathlib_operations():
    """Demonstrate pathlib for modern path handling."""

    # Create Path objects
    temp_path = Path(temp_dir)
    file_path = temp_path / "pathlib_test.txt"

    print(f"Temp directory path: {temp_path}")
    print(f"File path: {file_path}")

    # Path properties
    print(f"Path parts: {file_path.parts}")
    print(f"Parent directory: {file_path.parent}")
    print(f"File name: {file_path.name}")
    print(f"File stem: {file_path.stem}")
    print(f"File suffix: {file_path.suffix}")

    # Create file using pathlib
    file_path.write_text("Hello from pathlib!")
    content = file_path.read_text()
    print(f"File content: {content}")

    # Check file properties
    print(f"File exists: {file_path.exists()}")
    print(f"Is file: {file_path.is_file()}")
    print(f"Is directory: {file_path.is_dir()}")
    print(f"File size: {file_path.stat().st_size} bytes")

    # Create subdirectories
    sub_dir = temp_path / "subdirectory" / "nested"
    sub_dir.mkdir(parents=True, exist_ok=True)
    print(f"Created nested directory: {sub_dir}")

    # List directory contents
    print(f"Directory contents:")
    for item in temp_path.iterdir():
        if item.is_file():
            print(f"  File: {item.name}")
        elif item.is_dir():
            print(f"  Directory: {item.name}")

    # Find files with glob patterns
    # Create some test files first
    for i in range(3):
        (temp_path / f"test_{i}.txt").write_text(f"Test file {i}")
        (temp_path / f"data_{i}.csv").write_text(f"CSV file {i}")

    print(f"Text files:")
    for txt_file in temp_path.glob("*.txt"):
        print(f"  {txt_file.name}")

    print(f"All test files:")
    for test_file in temp_path.glob("test_*"):
        print(f"  {test_file.name}")

pathlib_operations()

# ============================================================================
# FILE SYSTEM OPERATIONS
# ============================================================================

print("\n\nFILE SYSTEM OPERATIONS")
print("="*40)

def file_system_operations():
    """Demonstrate file system operations."""

    # Create test files and directories
    fs_test_dir = Path(temp_dir) / "fs_test"
    fs_test_dir.mkdir(exist_ok=True)

    source_file = fs_test_dir / "source.txt"
    source_file.write_text("This is the source file content.")

    # File copying
    dest_file = fs_test_dir / "destination.txt"
    shutil.copy2(source_file, dest_file)
    print(f"Copied {source_file.name} to {dest_file.name}")

    # File moving/renaming
    new_name = fs_test_dir / "renamed_source.txt"
    shutil.move(str(source_file), str(new_name))
    print(f"Moved {source_file.name} to {new_name.name}")

    # Directory operations
    src_dir = fs_test_dir / "source_dir"
    src_dir.mkdir()
    (src_dir / "file1.txt").write_text("File 1")
    (src_dir / "file2.txt").write_text("File 2")

    # Copy entire directory
    dest_dir = fs_test_dir / "copied_dir"
    shutil.copytree(src_dir, dest_dir)
    print(f"Copied directory {src_dir.name} to {dest_dir.name}")

    # Get file information
    print(f"\nFile information for {dest_file.name}:")
    stat_info = dest_file.stat()
    print(f"  Size: {stat_info.st_size} bytes")
    print(f"  Modified: {stat_info.st_mtime}")
    print(f"  Permissions: {oct(stat_info.st_mode)}")

    # Check disk usage
    usage = shutil.disk_usage(temp_dir)
    print(f"\nDisk usage for {temp_dir}:")
    print(f"  Total: {usage.total // (1024**3)} GB")
    print(f"  Used: {usage.used // (1024**3)} GB")
    print(f"  Free: {usage.free // (1024**3)} GB")

file_system_operations()

# ============================================================================
# ERROR HANDLING FOR FILE OPERATIONS
# ============================================================================

print("\n\nERROR HANDLING FOR FILE OPERATIONS")
print("="*40)

def safe_file_operations():
    """Demonstrate error handling for file operations."""

    def safe_read_file(filename):
        """Safely read a file with comprehensive error handling."""
        try:
            with open(filename, 'r') as f:
                return f.read()
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found")
            return None
        except PermissionError:
            print(f"Error: Permission denied for '{filename}'")
            return None
        except IsADirectoryError:
            print(f"Error: '{filename}' is a directory, not a file")
            return None
        except UnicodeDecodeError:
            print(f"Error: Cannot decode '{filename}' as text")
            return None
        except Exception as e:
            print(f"Unexpected error reading '{filename}': {e}")
            return None

    def safe_write_file(filename, content):
        """Safely write to a file with error handling."""
        try:
            # Ensure parent directory exists
            Path(filename).parent.mkdir(parents=True, exist_ok=True)

            with open(filename, 'w') as f:
                f.write(content)
            return True
        except PermissionError:
            print(f"Error: Permission denied writing to '{filename}'")
            return False
        except OSError as e:
            print(f"Error: OS error writing to '{filename}': {e}")
            return False
        except Exception as e:
            print(f"Unexpected error writing to '{filename}': {e}")
            return False

    # Test error handling
    test_files = [
        os.path.join(temp_dir, "existing_file.txt"),
        "nonexistent_file.txt",
        temp_dir,  # This is a directory
    ]

    # Create one existing file
    safe_write_file(test_files[0], "This file exists!")

    print("Testing file reading with error handling:")
    for filename in test_files:
        print(f"  Reading '{filename}':")
        content = safe_read_file(filename)
        if content:
            print(f"    Content: {content[:50]}...")

safe_file_operations()

# ============================================================================
# WORKING WITH LARGE FILES
# ============================================================================

print("\n\nWORKING WITH LARGE FILES")
print("="*40)

def large_file_operations():
    """Demonstrate efficient handling of large files."""

    large_filename = os.path.join(temp_dir, "large_file.txt")

    # Create a moderately large file for demonstration
    print("Creating sample large file...")
    with open(large_filename, 'w') as f:
        for i in range(10000):
            f.write(f"Line {i}: This is a sample line with some content.\n")

    print(f"Created large file: {Path(large_filename).stat().st_size} bytes")

    # Method 1: Read line by line (memory efficient)
    def count_lines_iteratively(filename):
        """Count lines without loading entire file into memory."""
        count = 0
        with open(filename, 'r') as f:
            for line in f:
                count += 1
        return count

    # Method 2: Process in chunks
    def count_words_in_chunks(filename, chunk_size=1024):
        """Count words by reading file in chunks."""
        word_count = 0
        with open(filename, 'r') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                word_count += len(chunk.split())
        return word_count

    # Method 3: Using generator for memory efficiency
    def read_lines_lazily(filename):
        """Generator to read lines lazily."""
        with open(filename, 'r') as f:
            for line in f:
                yield line.strip()

    # Test different approaches
    line_count = count_lines_iteratively(large_filename)
    print(f"Line count (iterative): {line_count}")

    word_count = count_words_in_chunks(large_filename)
    print(f"Word count (chunked): {word_count}")

    # Process first 5 lines using generator
    print("First 5 lines (generator):")
    for i, line in enumerate(read_lines_lazily(large_filename)):
        if i >= 5:
            break
        print(f"  {i+1}: {line[:50]}...")

large_file_operations()

# ============================================================================
# CONFIGURATION FILE HANDLING
# ============================================================================

print("\n\nCONFIGURATION FILE HANDLING")
print("="*40)

def config_file_operations():
    """Demonstrate handling different configuration file formats."""

    # JSON configuration
    json_config = {
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "myapp",
            "username": "admin"
        },
        "api": {
            "base_url": "https://api.example.com",
            "timeout": 30,
            "retries": 3
        },
        "features": {
            "debug_mode": True,
            "cache_enabled": False
        }
    }

    json_config_file = os.path.join(temp_dir, "config.json")
    with open(json_config_file, 'w') as f:
        json.dump(json_config, f, indent=2)

    # Read and use configuration
    with open(json_config_file, 'r') as f:
        config = json.load(f)

    print("Configuration loaded:")
    print(f"  Database: {config['database']['host']}:{config['database']['port']}")
    print(f"  API URL: {config['api']['base_url']}")
    print(f"  Debug mode: {config['features']['debug_mode']}")

    # Simple key-value configuration
    simple_config_file = os.path.join(temp_dir, "simple.conf")
    with open(simple_config_file, 'w') as f:
        f.write("# Simple configuration file\n")
        f.write("host=localhost\n")
        f.write("port=8080\n")
        f.write("debug=true\n")
        f.write("# This is a comment\n")
        f.write("name=MyApplication\n")

    # Parse simple configuration
    def parse_simple_config(filename):
        """Parse simple key=value configuration file."""
        config = {}
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        # Convert boolean strings
                        if value.lower() in ('true', 'false'):
                            value = value.lower() == 'true'
                        # Convert numbers
                        elif value.isdigit():
                            value = int(value)
                        config[key.strip()] = value
        return config

    simple_config = parse_simple_config(simple_config_file)
    print(f"\nSimple config: {simple_config}")

config_file_operations()

# ============================================================================
# CLEANUP
# ============================================================================

print("\n\nCLEANUP")
print("="*40)

# Clean up temporary directory
try:
    shutil.rmtree(temp_dir)
    print(f"Cleaned up temporary directory: {temp_dir}")
except Exception as e:
    print(f"Error cleaning up: {e}")

print("\n" + "="*50)
print("FILE I/O BEST PRACTICES:")
print("="*50)
print("1. Always use context managers (with statements) for file operations")
print("2. Handle file-related exceptions explicitly")
print("3. Specify encoding when working with text files")
print("4. Use pathlib for modern path manipulation")
print("5. Process large files in chunks or line-by-line")
print("6. Validate file paths and handle edge cases")
print("7. Use appropriate file formats (JSON for config, CSV for data)")
print("8. Close files properly to avoid resource leaks")
print("9. Use binary mode for non-text files")
print("10. Consider security implications of file operations")