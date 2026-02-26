#!/usr/bin/env python3
"""
Functions: Basics and Parameters
================================

This file covers:
- Function definition and calling
- Parameters and arguments
- Return values
- Variable scope (local, global, nonlocal)
- Default parameters and keyword arguments
- *args and **kwargs
- Function annotations
- Common patterns and pitfalls
"""

# ============================================================================
# BASIC FUNCTION DEFINITION
# ============================================================================

print("BASIC FUNCTION DEFINITION")
print("="*40)

# Simple function with no parameters
def greet():
    """Simple greeting function."""
    print("Hello, World!")

greet()

# Function with parameters
def greet_person(name):
    """Greet a specific person."""
    print(f"Hello, {name}!")

greet_person("Alice")

# Function with return value
def add_numbers(a, b):
    """Add two numbers and return the result."""
    return a + b

result = add_numbers(5, 3)
print(f"5 + 3 = {result}")

# Function with multiple return values (tuple unpacking)
def get_name_age():
    """Return name and age as a tuple."""
    return "Bob", 25

name, age = get_name_age()
print(f"Name: {name}, Age: {age}")

# Function that returns multiple values explicitly
def divide_with_remainder(dividend, divisor):
    """Return quotient and remainder."""
    quotient = dividend // divisor
    remainder = dividend % divisor
    return quotient, remainder

q, r = divide_with_remainder(17, 5)
print(f"17 ÷ 5 = {q} remainder {r}")

# ============================================================================
# PARAMETERS AND ARGUMENTS
# ============================================================================

print("\n\nPARAMETERS AND ARGUMENTS")
print("="*40)

# Positional arguments
def describe_pet(animal_type, pet_name):
    """Describe a pet."""
    print(f"I have a {animal_type} named {pet_name}")

describe_pet("dog", "Buddy")        # Positional arguments
describe_pet("cat", "Whiskers")

# Keyword arguments
describe_pet(pet_name="Max", animal_type="bird")  # Order doesn't matter

# Default parameters
def greet_with_title(name, title="Mr."):
    """Greet someone with a title."""
    print(f"Hello, {title} {name}!")

greet_with_title("Smith")           # Uses default title
greet_with_title("Johnson", "Dr.")  # Override default title

# Multiple default parameters
def create_profile(name, age=25, city="Unknown", country="USA"):
    """Create a user profile with defaults."""
    return {
        "name": name,
        "age": age,
        "city": city,
        "country": country
    }

profile1 = create_profile("Alice")
profile2 = create_profile("Bob", age=30)
profile3 = create_profile("Charlie", city="London", country="UK")

print(f"Profile 1: {profile1}")
print(f"Profile 2: {profile2}")
print(f"Profile 3: {profile3}")

# ============================================================================
# VARIABLE SCOPE
# ============================================================================

print("\n\nVARIABLE SCOPE")
print("="*40)

# Global scope
global_var = "I'm global"

def scope_demo():
    # Local scope
    local_var = "I'm local"
    print(f"Inside function - Global: {global_var}")
    print(f"Inside function - Local: {local_var}")

scope_demo()
print(f"Outside function - Global: {global_var}")
# print(f"Outside function - Local: {local_var}")  # This would cause NameError

# Modifying global variables
counter = 0

def increment_global():
    global counter  # Declare that we want to modify the global variable
    counter += 1
    print(f"Counter incremented to: {counter}")

def try_increment_without_global():
    # This would create a local variable, not modify the global one
    counter = 10  # Local variable
    print(f"Local counter: {counter}")

print(f"Initial counter: {counter}")
increment_global()
try_increment_without_global()
print(f"Global counter after functions: {counter}")

# Nonlocal scope (nested functions)
def outer_function():
    outer_var = "I'm in outer function"

    def inner_function():
        nonlocal outer_var  # Access outer function's variable
        outer_var = "Modified by inner function"
        print(f"Inner function: {outer_var}")

    print(f"Before inner: {outer_var}")
    inner_function()
    print(f"After inner: {outer_var}")

outer_function()

# ============================================================================
# *ARGS AND **KWARGS
# ============================================================================

print("\n\n*ARGS AND **KWARGS")
print("="*40)

# *args - variable number of positional arguments
def sum_all(*args):
    """Sum all provided arguments."""
    total = 0
    for arg in args:
        total += arg
    return total

print(f"sum_all(1, 2, 3): {sum_all(1, 2, 3)}")
print(f"sum_all(1, 2, 3, 4, 5): {sum_all(1, 2, 3, 4, 5)}")

# **kwargs - variable number of keyword arguments
def print_info(**kwargs):
    """Print all keyword arguments."""
    for key, value in kwargs.items():
        print(f"  {key}: {value}")

print("print_info with various arguments:")
print_info(name="Alice", age=30, city="New York")

# Combining regular parameters, *args, and **kwargs
def flexible_function(required_arg, default_arg="default", *args, **kwargs):
    """Demonstrate all parameter types."""
    print(f"Required: {required_arg}")
    print(f"Default: {default_arg}")
    print(f"Args: {args}")
    print(f"Kwargs: {kwargs}")

print("\nFlexible function call:")
flexible_function("must_provide", "custom_default", 1, 2, 3, name="Bob", age=25)

# Unpacking arguments
def multiply(a, b, c):
    """Multiply three numbers."""
    return a * b * c

numbers = [2, 3, 4]
result = multiply(*numbers)  # Unpack list as arguments
print(f"multiply(*{numbers}): {result}")

# Unpacking keyword arguments
def create_person(name, age, city):
    """Create a person dictionary."""
    return {"name": name, "age": age, "city": city}

person_data = {"name": "Alice", "age": 30, "city": "Boston"}
person = create_person(**person_data)  # Unpack dict as keyword arguments
print(f"Person: {person}")

# ============================================================================
# FUNCTION ANNOTATIONS
# ============================================================================

print("\n\nFUNCTION ANNOTATIONS")
print("="*40)

# Type hints (Python 3.5+)
def calculate_area(length: float, width: float) -> float:
    """Calculate area of a rectangle."""
    return length * width

area = calculate_area(5.0, 3.0)
print(f"Area: {area}")

# More complex type hints
from typing import List, Dict, Optional

def process_names(names: List[str]) -> Dict[str, int]:
    """Return a dictionary with name lengths."""
    return {name: len(name) for name in names}

name_list = ["Alice", "Bob", "Charlie"]
name_lengths = process_names(name_list)
print(f"Name lengths: {name_lengths}")

def find_user(user_id: int) -> Optional[Dict[str, str]]:
    """Find user by ID, return None if not found."""
    users = {1: {"name": "Alice", "email": "alice@example.com"}}
    return users.get(user_id)

user = find_user(1)
print(f"Found user: {user}")

# ============================================================================
# LAMBDA FUNCTIONS
# ============================================================================

print("\n\nLAMBDA FUNCTIONS")
print("="*40)

# Basic lambda
square = lambda x: x**2
print(f"Lambda square(5): {square(5)}")

# Lambda with multiple arguments
multiply = lambda x, y: x * y
print(f"Lambda multiply(3, 4): {multiply(3, 4)}")

# Using lambda with built-in functions
numbers = [1, 2, 3, 4, 5]
squared_numbers = list(map(lambda x: x**2, numbers))
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))

print(f"Original: {numbers}")
print(f"Squared: {squared_numbers}")
print(f"Even: {even_numbers}")

# Lambda for sorting
students = [("Alice", 85), ("Bob", 92), ("Charlie", 78)]
# Sort by grade (second element)
students_by_grade = sorted(students, key=lambda student: student[1])
print(f"Students by grade: {students_by_grade}")

# When to use lambda vs def
# Lambda: short, simple functions used once
# def: complex logic, reusable functions, documentation needed

# ============================================================================
# HIGHER-ORDER FUNCTIONS
# ============================================================================

print("\n\nHIGHER-ORDER FUNCTIONS")
print("="*40)

# Functions that take other functions as arguments
def apply_operation(numbers, operation):
    """Apply an operation to all numbers."""
    return [operation(num) for num in numbers]

def double(x):
    return x * 2

def square(x):
    return x ** 2

numbers = [1, 2, 3, 4, 5]
doubled = apply_operation(numbers, double)
squared = apply_operation(numbers, square)

print(f"Original: {numbers}")
print(f"Doubled: {doubled}")
print(f"Squared: {squared}")

# Functions that return other functions
def create_multiplier(factor):
    """Return a function that multiplies by factor."""
    def multiplier(x):
        return x * factor
    return multiplier

times_3 = create_multiplier(3)
times_5 = create_multiplier(5)

print(f"times_3(4): {times_3(4)}")
print(f"times_5(4): {times_5(4)}")

# Decorator pattern (simplified)
def simple_decorator(func):
    """A simple decorator that prints before and after."""
    def wrapper(*args, **kwargs):
        print(f"Before calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"After calling {func.__name__}")
        return result
    return wrapper

@simple_decorator
def say_hello(name):
    print(f"Hello, {name}!")

say_hello("World")

# ============================================================================
# RECURSION
# ============================================================================

print("\n\nRECURSION")
print("="*40)

# Basic recursion: factorial
def factorial(n):
    """Calculate factorial recursively."""
    if n <= 1:  # Base case
        return 1
    else:       # Recursive case
        return n * factorial(n - 1)

print(f"Factorial of 5: {factorial(5)}")

# Fibonacci sequence
def fibonacci(n):
    """Calculate nth Fibonacci number."""
    if n <= 1:
        return n
    else:
        return fibonacci(n - 1) + fibonacci(n - 2)

print("Fibonacci sequence:")
for i in range(8):
    print(f"  fib({i}) = {fibonacci(i)}")

# Tail recursion (Python doesn't optimize this, but good to understand)
def factorial_tail_recursive(n, accumulator=1):
    """Factorial with tail recursion."""
    if n <= 1:
        return accumulator
    else:
        return factorial_tail_recursive(n - 1, n * accumulator)

print(f"Tail recursive factorial of 5: {factorial_tail_recursive(5)}")

# ============================================================================
# COMMON PATTERNS AND IDIOMS
# ============================================================================

print("\n\nCOMMON PATTERNS")
print("="*40)

# Pattern 1: Function with validation
def divide_safe(a, b):
    """Safely divide two numbers."""
    if b == 0:
        return None  # or raise an exception
    return a / b

result = divide_safe(10, 2)
print(f"10 / 2 = {result}")

result = divide_safe(10, 0)
print(f"10 / 0 = {result}")

# Pattern 2: Function that modifies vs returns new data
def modify_list(lst):
    """Modify the list in place."""
    lst.append("modified")

def create_new_list(lst):
    """Return a new list with added element."""
    return lst + ["new"]

original = [1, 2, 3]
modify_list(original)
print(f"After modify_list: {original}")

original2 = [1, 2, 3]
new_list = create_new_list(original2)
print(f"Original: {original2}")
print(f"New: {new_list}")

# Pattern 3: Early return for cleaner code
def process_data(data):
    """Process data with early returns."""
    if not data:
        return "No data provided"

    if len(data) < 2:
        return "Insufficient data"

    # Main processing logic
    return f"Processed {len(data)} items"

print(f"Process empty: {process_data([])}")
print(f"Process small: {process_data([1])}")
print(f"Process normal: {process_data([1, 2, 3, 4])}")

# ============================================================================
# COMMON PITFALLS
# ============================================================================

print("\n\nCOMMON PITFALLS")
print("="*40)

# Pitfall 1: Mutable default arguments
def bad_append(item, target_list=[]):
    """DON'T DO THIS - mutable default argument."""
    target_list.append(item)
    return target_list

# This behaves unexpectedly!
list1 = bad_append("first")
list2 = bad_append("second")
print(f"Bad append - list1: {list1}")  # ['first', 'second']
print(f"Bad append - list2: {list2}")  # ['first', 'second'] - Same object!

# Correct way:
def good_append(item, target_list=None):
    """Correct way - use None as default."""
    if target_list is None:
        target_list = []
    target_list.append(item)
    return target_list

list3 = good_append("first")
list4 = good_append("second")
print(f"Good append - list3: {list3}")  # ['first']
print(f"Good append - list4: {list4}")  # ['second']

# Pitfall 2: Late binding in closures
def create_functions_bad():
    """DON'T DO THIS - late binding issue."""
    functions = []
    for i in range(3):
        functions.append(lambda x: x + i)  # i is bound late!
    return functions

funcs_bad = create_functions_bad()
print("Bad closure binding:")
for j, func in enumerate(funcs_bad):
    print(f"  Function {j}: 10 + i = {func(10)}")  # All use i=2!

# Correct way:
def create_functions_good():
    """Correct way - capture value immediately."""
    functions = []
    for i in range(3):
        functions.append(lambda x, i=i: x + i)  # Capture i as default
    return functions

funcs_good = create_functions_good()
print("Good closure binding:")
for j, func in enumerate(funcs_good):
    print(f"  Function {j}: 10 + i = {func(10)}")

# Pitfall 3: Forgetting to return a value
def calculate_average(numbers):
    """Calculate average - but forgot to return!"""
    if not numbers:
        return 0
    total = sum(numbers)
    average = total / len(numbers)
    # Forgot to return average!

result = calculate_average([1, 2, 3, 4, 5])
print(f"Forgot return: {result}")  # None

print("\n" + "="*50)
print("FUNCTION BEST PRACTICES:")
print("="*50)
print("1. Use descriptive function names and docstrings")
print("2. Keep functions small and focused (single responsibility)")
print("3. Avoid mutable default arguments")
print("4. Use type hints for better code documentation")
print("5. Handle edge cases (empty inputs, None values)")
print("6. Use early returns to reduce nesting")
print("7. Be consistent with return types")
print("8. Consider whether to modify in-place or return new data")
print("9. Use *args and **kwargs judiciously")
print("10. Watch out for late binding in closures")