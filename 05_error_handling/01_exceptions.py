#!/usr/bin/env python3
"""
Error Handling: Exceptions and Error Management
===============================================

This file covers:
- Understanding exceptions and error types
- try/except/else/finally blocks
- Raising custom exceptions
- Exception hierarchy and handling strategies
- Context managers for resource management
- Debugging and logging best practices
- Common error patterns and solutions
"""

import sys
import traceback
import logging
from typing import Optional, Any
import os
import json

# ============================================================================
# EXCEPTION BASICS
# ============================================================================

print("EXCEPTION BASICS")
print("="*40)

# Basic try-except
def divide_numbers(a, b):
    """Demonstrate basic exception handling."""
    try:
        result = a / b
        print(f"{a} / {b} = {result}")
        return result
    except ZeroDivisionError:
        print("Error: Cannot divide by zero!")
        return None

divide_numbers(10, 2)
divide_numbers(10, 0)

# Multiple exception types
def process_input(user_input):
    """Handle multiple types of exceptions."""
    try:
        # Try to convert to integer
        number = int(user_input)
        # Try some calculation
        result = 100 / number
        print(f"100 / {number} = {result}")
        return result
    except ValueError:
        print(f"Error: '{user_input}' is not a valid number")
    except ZeroDivisionError:
        print("Error: Cannot divide by zero")
    except Exception as e:
        print(f"Unexpected error: {type(e).__name__}: {e}")

    return None

# Test different inputs
test_inputs = ["10", "0", "abc", ""]
for inp in test_inputs:
    print(f"Processing '{inp}':")
    process_input(inp)
    print()

# ============================================================================
# EXCEPTION HIERARCHY
# ============================================================================

print("\nEXCEPTION HIERARCHY")
print("="*40)

def demonstrate_exception_hierarchy():
    """Show how exception hierarchy works."""

    # Catching specific exceptions first, then general ones
    test_cases = [
        lambda: int("abc"),           # ValueError
        lambda: 1 / 0,               # ZeroDivisionError
        lambda: [1, 2, 3][10],       # IndexError
        lambda: {"a": 1}["b"],       # KeyError
        lambda: open("nonexistent.txt")  # FileNotFoundError
    ]

    for i, test_func in enumerate(test_cases, 1):
        try:
            print(f"Test {i}: ", end="")
            test_func()
        except ValueError as e:
            print(f"ValueError: {e}")
        except ZeroDivisionError as e:
            print(f"ZeroDivisionError: {e}")
        except IndexError as e:
            print(f"IndexError: {e}")
        except KeyError as e:
            print(f"KeyError: {e}")
        except FileNotFoundError as e:
            print(f"FileNotFoundError: {e}")
        except Exception as e:
            print(f"General Exception: {type(e).__name__}: {e}")

demonstrate_exception_hierarchy()

# Exception inheritance demonstration
print(f"\nException inheritance:")
print(f"Is ValueError a subclass of Exception? {issubclass(ValueError, Exception)}")
print(f"Is FileNotFoundError a subclass of OSError? {issubclass(FileNotFoundError, OSError)}")
print(f"Is OSError a subclass of Exception? {issubclass(OSError, Exception)}")

# ============================================================================
# TRY/EXCEPT/ELSE/FINALLY
# ============================================================================

print("\n\nTRY/EXCEPT/ELSE/FINALLY")
print("="*40)

def comprehensive_exception_handling(filename):
    """Demonstrate all parts of exception handling."""
    file_handle = None

    try:
        print(f"Attempting to open file: {filename}")
        file_handle = open(filename, 'r')
        content = file_handle.read()
        print(f"File content length: {len(content)} characters")

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        return None
    except PermissionError:
        print(f"Error: Permission denied for file '{filename}'")
        return None
    except Exception as e:
        print(f"Unexpected error reading file: {e}")
        return None
    else:
        # This runs only if no exception occurred
        print("File read successfully!")
        return content
    finally:
        # This always runs
        if file_handle and not file_handle.closed:
            file_handle.close()
            print("File handle closed")
        print("Cleanup completed")

# Test with non-existent file
print("Test 1 - Non-existent file:")
comprehensive_exception_handling("nonexistent.txt")

print("\nTest 2 - Create and read a file:")
# Create a test file
test_filename = "test_file.txt"
try:
    with open(test_filename, 'w') as f:
        f.write("Hello, World!")
    comprehensive_exception_handling(test_filename)
finally:
    # Clean up
    if os.path.exists(test_filename):
        os.remove(test_filename)

# ============================================================================
# RAISING EXCEPTIONS
# ============================================================================

print("\n\nRAISING EXCEPTIONS")
print("="*40)

def validate_age(age):
    """Demonstrate raising built-in exceptions."""
    if not isinstance(age, int):
        raise TypeError(f"Age must be an integer, got {type(age).__name__}")

    if age < 0:
        raise ValueError("Age cannot be negative")

    if age > 150:
        raise ValueError("Age cannot be greater than 150")

    return True

# Test exception raising
test_ages = [25, "25", -5, 200]
for age in test_ages:
    try:
        print(f"Validating age: {age}")
        validate_age(age)
        print("  ✓ Valid age")
    except (TypeError, ValueError) as e:
        print(f"  ✗ {type(e).__name__}: {e}")

# Re-raising exceptions
def process_data_with_context(data):
    """Demonstrate re-raising exceptions with context."""
    try:
        return json.loads(data)
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON data: {data[:50]}...")
        raise  # Re-raise the original exception

print(f"\nTesting re-raising:")
try:
    invalid_json = '{"name": "John", "age": 30,}'  # Invalid JSON
    process_data_with_context(invalid_json)
except json.JSONDecodeError as e:
    print(f"Caught re-raised exception: {e}")

# ============================================================================
# CUSTOM EXCEPTIONS
# ============================================================================

print("\n\nCUSTOM EXCEPTIONS")
print("="*40)

# Custom exception classes
class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass

class InsufficientFundsError(Exception):
    """Custom exception for banking operations."""
    def __init__(self, balance, amount):
        self.balance = balance
        self.amount = amount
        super().__init__(f"Insufficient funds: balance=${balance}, requested=${amount}")

class EmailValidationError(ValidationError):
    """Specific validation error for email addresses."""
    def __init__(self, email, reason):
        self.email = email
        self.reason = reason
        super().__init__(f"Invalid email '{email}': {reason}")

# Using custom exceptions
class BankAccount:
    """Bank account class demonstrating custom exceptions."""

    def __init__(self, initial_balance=0):
        self.balance = initial_balance

    def withdraw(self, amount):
        """Withdraw money with custom exception."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")

        if amount > self.balance:
            raise InsufficientFundsError(self.balance, amount)

        self.balance -= amount
        return self.balance

def validate_email(email):
    """Email validation with custom exceptions."""
    if not isinstance(email, str):
        raise EmailValidationError(email, "must be a string")

    if "@" not in email:
        raise EmailValidationError(email, "missing @ symbol")

    parts = email.split("@")
    if len(parts) != 2:
        raise EmailValidationError(email, "must have exactly one @ symbol")

    local, domain = parts
    if not local:
        raise EmailValidationError(email, "missing local part before @")

    if not domain:
        raise EmailValidationError(email, "missing domain part after @")

    if "." not in domain:
        raise EmailValidationError(email, "domain must contain a dot")

    return True

# Test custom exceptions
print("Testing BankAccount:")
account = BankAccount(100)
try:
    account.withdraw(150)
except InsufficientFundsError as e:
    print(f"  ✗ {e}")
    print(f"  Balance: ${e.balance}, Requested: ${e.amount}")

print("\nTesting email validation:")
test_emails = ["user@example.com", "invalid-email", "@example.com", "user@"]
for email in test_emails:
    try:
        validate_email(email)
        print(f"  ✓ '{email}' is valid")
    except EmailValidationError as e:
        print(f"  ✗ {e}")

# ============================================================================
# EXCEPTION CHAINING
# ============================================================================

print("\n\nEXCEPTION CHAINING")
print("="*40)

def process_user_data(user_data):
    """Demonstrate exception chaining."""
    try:
        # Try to parse JSON
        data = json.loads(user_data)

        # Try to access required field
        user_id = data["user_id"]

        # Try some operation that might fail
        if user_id <= 0:
            raise ValueError("User ID must be positive")

        return f"Processed user {user_id}"

    except json.JSONDecodeError as e:
        # Chain the exception with additional context
        raise ValueError("Failed to process user data: invalid JSON format") from e
    except KeyError as e:
        raise ValueError(f"Failed to process user data: missing required field {e}") from e

# Test exception chaining
invalid_data = '{"name": "John", "age": 30'  # Missing closing brace
try:
    process_user_data(invalid_data)
except ValueError as e:
    print(f"Main exception: {e}")
    print(f"Caused by: {e.__cause__}")
    print(f"Full traceback:")
    traceback.print_exc()

# ============================================================================
# CONTEXT MANAGERS FOR EXCEPTION SAFETY
# ============================================================================

print("\n\nCONTEXT MANAGERS")
print("="*40)

# Using built-in context managers
def safe_file_operations():
    """Demonstrate context managers for safe resource handling."""

    # File context manager
    try:
        with open("test_context.txt", "w") as f:
            f.write("Testing context manager")
            # File automatically closed even if exception occurs

        with open("test_context.txt", "r") as f:
            content = f.read()
            print(f"File content: {content}")

    except Exception as e:
        print(f"Error in file operations: {e}")
    finally:
        # Clean up
        if os.path.exists("test_context.txt"):
            os.remove("test_context.txt")

safe_file_operations()

# Custom context manager
class DatabaseConnection:
    """Custom context manager for database connections."""

    def __init__(self, db_name):
        self.db_name = db_name
        self.connection = None

    def __enter__(self):
        print(f"Connecting to database: {self.db_name}")
        self.connection = f"connection_to_{self.db_name}"
        return self.connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"Closing database connection: {self.db_name}")
        if exc_type:
            print(f"Exception occurred: {exc_type.__name__}: {exc_val}")
        self.connection = None
        # Return False to propagate exceptions
        return False

# Using custom context manager
try:
    with DatabaseConnection("my_database") as conn:
        print(f"Using connection: {conn}")
        # Simulate some work
        print("Executing database operations...")
        # Uncomment to test exception handling:
        # raise RuntimeError("Database operation failed!")
except Exception as e:
    print(f"Caught exception: {e}")

# ============================================================================
# LOGGING FOR ERROR TRACKING
# ============================================================================

print("\n\nLOGGING FOR ERROR TRACKING")
print("="*40)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
    ]
)

logger = logging.getLogger(__name__)

def process_data_with_logging(data):
    """Demonstrate proper error logging."""
    logger.info(f"Starting to process data: {len(data)} items")

    processed = 0
    errors = 0

    for i, item in enumerate(data):
        try:
            # Simulate processing
            if isinstance(item, str):
                result = len(item)
            elif isinstance(item, (int, float)):
                result = item * 2
            else:
                raise TypeError(f"Unsupported type: {type(item)}")

            processed += 1
            logger.debug(f"Processed item {i}: {item} -> {result}")

        except Exception as e:
            errors += 1
            logger.error(f"Error processing item {i} ({item}): {e}")
            # Continue processing other items

    logger.info(f"Processing complete: {processed} successful, {errors} errors")
    return processed, errors

# Test with mixed data
test_data = ["hello", 42, [1, 2, 3], "world", 3.14, None]
process_data_with_logging(test_data)

# ============================================================================
# DEFENSIVE PROGRAMMING PATTERNS
# ============================================================================

print("\n\nDEFENSIVE PROGRAMMING PATTERNS")
print("="*40)

def safe_divide(a, b, default=None):
    """Safe division with multiple fallback strategies."""
    try:
        if b == 0:
            if default is not None:
                logger.warning(f"Division by zero, returning default: {default}")
                return default
            else:
                raise ZeroDivisionError("Cannot divide by zero")
        return a / b
    except TypeError:
        logger.error(f"Invalid types for division: {type(a)}, {type(b)}")
        if default is not None:
            return default
        raise

def safe_get_nested(data, *keys, default=None):
    """Safely access nested dictionary/list data."""
    try:
        result = data
        for key in keys:
            result = result[key]
        return result
    except (KeyError, IndexError, TypeError) as e:
        logger.warning(f"Failed to access {keys} in data: {e}")
        return default

# Test defensive programming
print("Safe division tests:")
test_cases = [(10, 2), (10, 0), ("10", 2), (10, 0)]
for a, b in test_cases:
    try:
        result = safe_divide(a, b, default=0)
        print(f"  {a} / {b} = {result}")
    except Exception as e:
        print(f"  {a} / {b} failed: {e}")

print("\nSafe nested access tests:")
nested_data = {
    "users": [
        {"name": "Alice", "profile": {"age": 30, "city": "NYC"}},
        {"name": "Bob", "profile": {"age": 25}}
    ]
}

test_paths = [
    ("users", 0, "name"),
    ("users", 0, "profile", "age"),
    ("users", 1, "profile", "city"),  # Missing key
    ("users", 2, "name"),             # Index error
    ("admins", 0, "name")             # Missing key
]

for path in test_paths:
    result = safe_get_nested(nested_data, *path, default="Not found")
    print(f"  {path}: {result}")

# ============================================================================
# EXCEPTION HANDLING BEST PRACTICES
# ============================================================================

print("\n\nBEST PRACTICES SUMMARY")
print("="*40)

class UserManager:
    """Example class demonstrating exception handling best practices."""

    def __init__(self):
        self.users = {}

    def add_user(self, user_id, name, email):
        """Add user with comprehensive validation."""
        # Input validation
        if not isinstance(user_id, int) or user_id <= 0:
            raise ValueError("User ID must be a positive integer")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name must be a non-empty string")

        # Check for duplicates
        if user_id in self.users:
            raise ValueError(f"User with ID {user_id} already exists")

        # Validate email
        try:
            validate_email(email)
        except EmailValidationError:
            raise  # Re-raise with original context

        # Add user
        self.users[user_id] = {
            "name": name.strip(),
            "email": email.lower()
        }

        logger.info(f"Added user {user_id}: {name}")
        return user_id

    def get_user(self, user_id):
        """Get user with proper error handling."""
        if not isinstance(user_id, int):
            raise TypeError("User ID must be an integer")

        if user_id not in self.users:
            raise KeyError(f"User {user_id} not found")

        return self.users[user_id].copy()  # Return copy to prevent modification

# Test best practices
user_manager = UserManager()

test_operations = [
    ("add", 1, "Alice", "alice@example.com"),
    ("add", 2, "Bob", "bob@example.com"),
    ("add", 1, "Charlie", "charlie@example.com"),  # Duplicate ID
    ("add", 3, "", "invalid@example.com"),         # Empty name
    ("get", 1),
    ("get", 999),                                  # Non-existent user
]

for operation in test_operations:
    try:
        if operation[0] == "add":
            result = user_manager.add_user(*operation[1:])
            print(f"  ✓ Added user {result}")
        elif operation[0] == "get":
            result = user_manager.get_user(operation[1])
            print(f"  ✓ Found user: {result}")
    except Exception as e:
        print(f"  ✗ {type(e).__name__}: {e}")

print("\n" + "="*50)
print("EXCEPTION HANDLING BEST PRACTICES:")
print("="*50)
print("1. Catch specific exceptions, not general Exception")
print("2. Use try/except/else/finally appropriately")
print("3. Create custom exceptions for domain-specific errors")
print("4. Use context managers for resource management")
print("5. Log errors with appropriate detail level")
print("6. Fail fast - validate inputs early")
print("7. Don't silently ignore exceptions")
print("8. Use exception chaining to preserve context")
print("9. Clean up resources in finally blocks")
print("10. Document what exceptions your functions can raise")