#!/usr/bin/env python3
"""
Advanced Functions: Decorators, Generators, and More
====================================================

This file covers:
- Decorators (function and class decorators)
- Generators and yield
- Closures and lexical scoping
- Partial functions and functools
- Function caching and memoization
- Context managers
- Advanced patterns
"""

import functools
import time
from typing import Any, Callable, Iterator

# ============================================================================
# CLOSURES AND LEXICAL SCOPING
# ============================================================================

print("CLOSURES AND LEXICAL SCOPING")
print("="*40)

# Basic closure
def make_counter():
    """Create a counter function with enclosed state."""
    count = 0

    def counter():
        nonlocal count
        count += 1
        return count

    return counter

# Each call to make_counter creates a new closure
counter1 = make_counter()
counter2 = make_counter()

print(f"Counter1: {counter1()}, {counter1()}, {counter1()}")
print(f"Counter2: {counter2()}, {counter2()}")

# Closure with parameters
def make_multiplier(factor):
    """Create a multiplier function with enclosed factor."""
    def multiplier(number):
        return number * factor
    return multiplier

times_2 = make_multiplier(2)
times_10 = make_multiplier(10)

print(f"times_2(5): {times_2(5)}")
print(f"times_10(5): {times_10(5)}")

# More complex closure: configuration
def make_validator(min_length, max_length, required_chars=None):
    """Create a string validator with enclosed rules."""
    def validator(text):
        if len(text) < min_length:
            return False, f"Too short (minimum {min_length})"
        if len(text) > max_length:
            return False, f"Too long (maximum {max_length})"
        if required_chars:
            for char in required_chars:
                if char not in text:
                    return False, f"Must contain '{char}'"
        return True, "Valid"
    return validator

password_validator = make_validator(8, 20, required_chars=['@', '.'])
print(f"Validate 'short': {password_validator('short')}")
print(f"Validate 'longpassword@gmail.': {password_validator('longpassword@gmail.')}")

# ============================================================================
# DECORATORS
# ============================================================================

print("\n\nDECORATORS")
print("="*40)

# Basic decorator
def timing_decorator(func):
    """Decorator to measure function execution time."""
    @functools.wraps(func)  # Preserves original function metadata
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"{func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper

@timing_decorator
def slow_function():
    """A function that takes some time to execute."""
    time.sleep(0.1)
    return "Done!"

result = slow_function()
print(f"Result: {result}")

# Decorator with parameters
def repeat(times):
    """Decorator that repeats function execution."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(times):
                if i < times - 1:
                    func(*args, **kwargs)
                else:
                    return func(*args, **kwargs)  # Return result of last call
        return wrapper
    return decorator

@repeat(3)
def say_hello(name):
    print(f"Hello, {name}!")

say_hello("World")

# Multiple decorators
def bold_decorator(func):
    """Make output bold (simulated with asterisks)."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return f"**{result}**"
    return wrapper

def italic_decorator(func):
    """Make output italic (simulated with underscores)."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return f"_{result}_"
    return wrapper

@bold_decorator
@italic_decorator
def format_text(text):
    return text

formatted = format_text("Hello, World!")
print(f"Formatted text: {formatted}")

# Class-based decorator
class CountCalls:
    """Decorator to count function calls."""

    def __init__(self, func):
        self.func = func
        self.count = 0
        functools.update_wrapper(self, func)

    def __call__(self, *args, **kwargs):
        self.count += 1
        print(f"{self.func.__name__} has been called {self.count} times")
        return self.func(*args, **kwargs)

@CountCalls
def greet(name):
    return f"Hello, {name}!"

print(greet("Alice"))
print(greet("Bob"))
print(greet("Charlie"))

# Property decorator
class Temperature:
    """Class demonstrating property decorator."""

    def __init__(self, celsius=0):
        self._celsius = celsius

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("Temperature cannot be below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self):
        return (self._celsius * 9/5) + 32

    @fahrenheit.setter
    def fahrenheit(self, value):
        self.celsius = (value - 32) * 5/9

temp = Temperature(25)
print(f"Temperature: {temp.celsius}°C = {temp.fahrenheit}°F")
temp.fahrenheit = 86
print(f"After setting F: {temp.celsius}°C = {temp.fahrenheit}°F")

# ============================================================================
# GENERATORS AND YIELD
# ============================================================================

print("\n\nGENERATORS AND YIELD")
print("="*40)

# Basic generator
def count_up_to(max_count):
    """Generator that counts up to a maximum."""
    count = 1
    while count <= max_count:
        yield count
        count += 1

# Using the generator
print("Counting up to 5:")
for num in count_up_to(5):
    print(f"  {num}")

# Generator vs list - memory efficiency
def squares_generator(n):
    """Generate squares without storing them all."""
    for i in range(n):
        yield i ** 2

def squares_list(n):
    """Create list of squares (uses more memory)."""
    return [i ** 2 for i in range(n)]

# Compare memory usage
import sys

gen = squares_generator(1000)
lst = squares_list(1000)

print(f"Generator size: {sys.getsizeof(gen)} bytes")
print(f"List size: {sys.getsizeof(lst)} bytes")

# Infinite generator
def fibonacci_generator():
    """Generate Fibonacci numbers indefinitely."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

# Take first 10 Fibonacci numbers
fib_gen = fibonacci_generator()
fibonacci_numbers = [next(fib_gen) for _ in range(10)]
print(f"First 10 Fibonacci numbers: {fibonacci_numbers}")

# Generator with send() method
def echo_generator():
    """Generator that echoes sent values."""
    while True:
        received = yield
        if received is not None:
            print(f"Received: {received}")

echo = echo_generator()
next(echo)  # Prime the generator
echo.send("Hello")
echo.send("World")

# Generator expressions (compact form)
squares_gen = (x**2 for x in range(5))
print(f"Squares generator expression: {list(squares_gen)}")

# Using generators for file processing (memory efficient)
def process_large_file(filename):
    """Process a large file line by line (simulated)."""
    # Simulate file lines
    lines = [f"Line {i}: Some data here" for i in range(1, 11)]
    for line in lines:
        yield line.strip().upper()

processed_lines = list(process_large_file("dummy.txt"))
print(f"Processed lines: {processed_lines[:3]}...")  # Show first 3

# ============================================================================
# FUNCTOOLS MODULE
# ============================================================================

print("\n\nFUNCTOOLS MODULE")
print("="*40)

# partial - create new function with some arguments pre-filled
def multiply(x, y, z):
    return x * y * z

# Create specialized functions
double = functools.partial(multiply, 2)  # x=2, need y and z
triple_by_4 = functools.partial(multiply, 3, 4)  # x=3, y=4, need z

print(f"double(5, 6): {double(5, 6)}")  # 2 * 5 * 6
print(f"triple_by_4(7): {triple_by_4(7)}")  # 3 * 4 * 7

# reduce - apply function cumulatively to sequence items
def add(x, y):
    return x + y

numbers = [1, 2, 3, 4, 5]
sum_result = functools.reduce(add, numbers)
print(f"Sum using reduce: {sum_result}")

# Find maximum using reduce
def max_of_two(x, y):
    return x if x > y else y

max_result = functools.reduce(max_of_two, numbers)
print(f"Max using reduce: {max_result}")

# lru_cache - memoization decorator
@functools.lru_cache(maxsize=128)
def expensive_fibonacci(n):
    """Fibonacci with memoization."""
    if n <= 1:
        return n
    return expensive_fibonacci(n-1) + expensive_fibonacci(n-2)

# Compare performance
start_time = time.time()
result = expensive_fibonacci(30)
cached_time = time.time() - start_time

print(f"Cached fibonacci(30): {result} in {cached_time:.4f} seconds")

# Cache info
print(f"Cache info: {expensive_fibonacci.cache_info()}")

# singledispatch - function overloading based on type
@functools.singledispatch
def format_value(value):
    """Default formatter."""
    return str(value)

@format_value.register
def _(value: int):
    """Format integers."""
    return f"Integer: {value}"

@format_value.register
def _(value: float):
    """Format floats."""
    return f"Float: {value:.2f}"

@format_value.register
def _(value: list):
    """Format lists."""
    return f"List with {len(value)} items: {value}"

print(f"Format int: {format_value(42)}")
print(f"Format float: {format_value(3.14159)}")
print(f"Format list: {format_value([1, 2, 3])}")
print(f"Format string: {format_value('hello')}")

# ============================================================================
# ADVANCED FUNCTION PATTERNS
# ============================================================================

print("\n\nADVANCED PATTERNS")
print("="*40)

# Chain of responsibility pattern
def create_validation_chain(*validators):
    """Create a chain of validation functions."""
    def validate(value):
        for validator in validators:
            is_valid, message = validator(value)
            if not is_valid:
                return False, message
        return True, "All validations passed"
    return validate

# Individual validators
def length_validator(min_len, max_len):
    def validator(value):
        if not min_len <= len(value) <= max_len:
            return False, f"Length must be between {min_len} and {max_len}"
        return True, ""
    return validator

def contains_validator(required_chars):
    def validator(value):
        for char in required_chars:
            if char not in value:
                return False, f"Must contain '{char}'"
        return True, ""
    return validator

# Create validation chain
password_chain = create_validation_chain(
    length_validator(8, 20),
    contains_validator(['@', '.'])
)

print(f"Validate 'short': {password_chain('short')}")
print(f"Validate 'validpassword@domain.com': {password_chain('validpassword@domain.com')}")

# Function registry pattern
class FunctionRegistry:
    """Registry for functions."""

    def __init__(self):
        self._functions = {}

    def register(self, name):
        """Decorator to register a function."""
        def decorator(func):
            self._functions[name] = func
            return func
        return decorator

    def get(self, name):
        """Get a registered function."""
        return self._functions.get(name)

    def list_functions(self):
        """List all registered functions."""
        return list(self._functions.keys())

# Usage
math_registry = FunctionRegistry()

@math_registry.register("add")
def add(x, y):
    return x + y

@math_registry.register("multiply")
def multiply(x, y):
    return x * y

print(f"Registered functions: {math_registry.list_functions()}")
add_func = math_registry.get("add")
print(f"Using registered add: {add_func(5, 3)}")

# Fluent interface pattern
class Calculator:
    """Calculator with fluent interface."""

    def __init__(self, value=0):
        self._value = value

    def add(self, n):
        self._value += n
        return self  # Return self for chaining

    def multiply(self, n):
        self._value *= n
        return self

    def subtract(self, n):
        self._value -= n
        return self

    def divide(self, n):
        if n != 0:
            self._value /= n
        return self

    def value(self):
        return self._value

# Fluent usage
result = (Calculator(10)
          .add(5)
          .multiply(2)
          .subtract(10)
          .divide(2)
          .value())

print(f"Fluent calculation result: {result}")

# ============================================================================
# CONTEXT MANAGERS (BASIC)
# ============================================================================

print("\n\nCONTEXT MANAGERS")
print("="*40)

# Context manager using contextlib
from contextlib import contextmanager

@contextmanager
def timer_context(operation_name):
    """Context manager to time operations."""
    print(f"Starting {operation_name}...")
    start_time = time.time()
    try:
        yield
    finally:
        end_time = time.time()
        print(f"{operation_name} completed in {end_time - start_time:.4f} seconds")

# Usage
with timer_context("slow operation"):
    time.sleep(0.1)
    print("Doing work...")

# Custom context manager class
class DatabaseConnection:
    """Simulated database connection context manager."""

    def __enter__(self):
        print("Connecting to database...")
        self.connection = "Database connection object"
        return self.connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        print("Closing database connection...")
        if exc_type:
            print(f"Exception occurred: {exc_type.__name__}: {exc_val}")
        return False  # Don't suppress exceptions

# Usage
with DatabaseConnection() as conn:
    print(f"Using connection: {conn}")
    print("Executing queries...")

# ============================================================================
# PERFORMANCE CONSIDERATIONS
# ============================================================================

print("\n\nPERFORMANCE CONSIDERATIONS")
print("="*40)

# Memoization comparison
def fibonacci_naive(n):
    """Naive recursive Fibonacci (slow)."""
    if n <= 1:
        return n
    return fibonacci_naive(n-1) + fibonacci_naive(n-2)

@functools.lru_cache(maxsize=None)
def fibonacci_cached(n):
    """Cached recursive Fibonacci (fast)."""
    if n <= 1:
        return n
    return fibonacci_cached(n-1) + fibonacci_cached(n-2)

# Compare performance (small example to avoid long wait)
n = 20
start_time = time.time()
result_naive = fibonacci_naive(n)
naive_time = time.time() - start_time

start_time = time.time()
result_cached = fibonacci_cached(n)
cached_time = time.time() - start_time

print(f"Fibonacci({n}):")
print(f"  Naive: {result_naive} in {naive_time:.4f}s")
print(f"  Cached: {result_cached} in {cached_time:.4f}s")
print(f"  Speedup: {naive_time/cached_time:.1f}x")

print("\n" + "="*50)
print("ADVANCED FUNCTION BEST PRACTICES:")
print("="*50)
print("1. Use closures to encapsulate state")
print("2. Prefer generators for large datasets")
print("3. Use decorators for cross-cutting concerns")
print("4. Cache expensive computations with lru_cache")
print("5. Use functools.partial for specialized functions")
print("6. Implement context managers for resource management")
print("7. Consider singledispatch for type-based dispatch")
print("8. Use function registries for plugin systems")
print("9. Be mindful of closure variable capture")
print("10. Profile performance-critical code")