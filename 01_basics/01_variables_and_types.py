#!/usr/bin/env python3
"""
Python Basics: Variables and Data Types
========================================

This file covers fundamental Python concepts including:
- Variable assignment and naming conventions
- Built-in data types
- Type checking and conversion
- Common pitfalls and best practices
"""

# ============================================================================
# VARIABLE ASSIGNMENT AND NAMING
# ============================================================================

# Basic variable assignment
name = "Alice"
age = 25
height = 5.7
is_student = True

# Multiple assignment (tuple unpacking)
x, y, z = 1, 2, 3

# Chained assignment
a = b = c = 0

# Swapping variables (Pythonic way)
num1, num2 = 10, 20
num1, num2 = num2, num1  # Swaps values
print(f"After swap: num1={num1}, num2={num2}")

# NAMING CONVENTIONS:
# - Use snake_case for variables and functions
# - Use UPPER_CASE for constants
# - Use PascalCase for classes
# - Avoid reserved keywords (def, class, if, etc.)

# Good naming examples
user_name = "john_doe"
MAX_ATTEMPTS = 3
total_score = 0

# Bad naming examples (avoid these)
# n = "name"  # Too short, unclear
# 2name = "invalid"  # Can't start with number
# class = "student"  # Reserved keyword

# ============================================================================
# NUMERIC TYPES
# ============================================================================

# Integers
positive_int = 42
negative_int = -17
binary_int = 0b1010  # Binary: 10 in decimal
octal_int = 0o12     # Octal: 10 in decimal
hex_int = 0xa        # Hexadecimal: 10 in decimal

print(f"Binary {binary_int}, Octal {octal_int}, Hex {hex_int}")

# Floats
price = 19.99
scientific = 2.5e3  # 2500.0
tiny_number = 1e-10

# Complex numbers
complex_num = 3 + 4j
print(f"Complex: {complex_num}, Real: {complex_num.real}, Imaginary: {complex_num.imag}")

# COMMON PITFALL: Floating point precision
result = 0.1 + 0.2
print(f"0.1 + 0.2 = {result}")  # Not exactly 0.3!
print(f"Is 0.1 + 0.2 == 0.3? {result == 0.3}")  # False!

# Solution: Use decimal module for precise calculations
from decimal import Decimal
precise_result = Decimal('0.1') + Decimal('0.2')
print(f"Using Decimal: {precise_result}")

# ============================================================================
# STRING TYPES
# ============================================================================

# Different ways to create strings
single_quotes = 'Hello'
double_quotes = "World"
triple_quotes = """This is a
multi-line string"""

# Raw strings (useful for regex patterns)
path = r"C:\Users\name\file.txt"  # Backslashes not escaped

# F-strings (formatted string literals) - Python 3.6+
name = "Bob"
age = 30
greeting = f"Hello {name}, you are {age} years old"
print(greeting)

# Format with expressions
price = 42.567
formatted = f"Price: ${price:.2f}"  # Rounds to 2 decimal places
print(formatted)

# String methods (strings are immutable!)
text = "  Python Programming  "
print(f"Original: '{text}'")
print(f"Stripped: '{text.strip()}'")
print(f"Upper: '{text.upper()}'")
print(f"Lower: '{text.lower()}'")
print(f"Replaced: '{text.replace('Python', 'Java')}'")

# String concatenation methods
first_name = "John"
last_name = "Doe"

# Method 1: + operator
full_name1 = first_name + " " + last_name

# Method 2: join() - efficient for multiple strings
full_name2 = " ".join([first_name, last_name])

# Method 3: f-strings (recommended)
full_name3 = f"{first_name} {last_name}"

print(f"All methods produce: {full_name1}")

# ============================================================================
# BOOLEAN TYPE
# ============================================================================

# Boolean values
is_active = True
is_finished = False

# Boolean operations
print(f"AND: {True and False}")   # False
print(f"OR: {True or False}")     # True
print(f"NOT: {not True}")         # False

# Truthiness in Python
# Falsy values: False, None, 0, 0.0, "", [], {}, set()
# Everything else is truthy

empty_list = []
empty_string = ""
zero = 0

print(f"Empty list is falsy: {bool(empty_list)}")
print(f"Empty string is falsy: {bool(empty_string)}")
print(f"Zero is falsy: {bool(zero)}")

# Truthy examples
non_empty_list = [1, 2, 3]
non_empty_string = "hello"
non_zero = 42

print(f"Non-empty list is truthy: {bool(non_empty_list)}")
print(f"Non-empty string is truthy: {bool(non_empty_string)}")
print(f"Non-zero number is truthy: {bool(non_zero)}")

# ============================================================================
# NONE TYPE
# ============================================================================

# None represents absence of value
result = None
print(f"None type: {type(result)}")

# Check for None (use 'is', not '==')
if result is None:
    print("Result is None")

# COMMON PITFALL: Don't use == with None
# Good: if variable is None:
# Bad:  if variable == None:

# ============================================================================
# TYPE CHECKING AND CONVERSION
# ============================================================================

# Check types
number = 42
text = "hello"
items = [1, 2, 3]

print(f"Type of {number}: {type(number)}")
print(f"Type of '{text}': {type(text)}")
print(f"Type of {items}: {type(items)}")

# isinstance() is preferred over type()
print(f"Is number an int? {isinstance(number, int)}")
print(f"Is text a string? {isinstance(text, str)}")

# Type conversion
string_number = "123"
converted_int = int(string_number)
converted_float = float(string_number)

print(f"String '{string_number}' as int: {converted_int}")
print(f"String '{string_number}' as float: {converted_float}")

# COMMON PITFALL: Converting invalid strings
try:
    invalid_conversion = int("hello")  # This will raise ValueError
except ValueError as e:
    print(f"Conversion error: {e}")

# Safe conversion with error handling
def safe_int_conversion(value):
    try:
        return int(value)
    except ValueError:
        return None

print(f"Safe conversion of 'hello': {safe_int_conversion('hello')}")
print(f"Safe conversion of '456': {safe_int_conversion('456')}")

# ============================================================================
# OPERATORS
# ============================================================================

# Arithmetic operators
a, b = 10, 3

print(f"Addition: {a} + {b} = {a + b}")
print(f"Subtraction: {a} - {b} = {a - b}")
print(f"Multiplication: {a} * {b} = {a * b}")
print(f"Division: {a} / {b} = {a / b}")          # Float division
print(f"Floor division: {a} // {b} = {a // b}")  # Integer division
print(f"Modulus: {a} % {b} = {a % b}")           # Remainder
print(f"Exponentiation: {a} ** {b} = {a ** b}")  # Power

# Assignment operators
x = 5
x += 3   # x = x + 3
print(f"After +=: {x}")

x -= 2   # x = x - 2
print(f"After -=: {x}")

x *= 2   # x = x * 2
print(f"After *=: {x}")

x //= 3  # x = x // 3
print(f"After //=: {x}")

# Comparison operators
print(f"Equal: {5 == 5}")
print(f"Not equal: {5 != 3}")
print(f"Greater than: {5 > 3}")
print(f"Less than: {3 < 5}")
print(f"Greater or equal: {5 >= 5}")
print(f"Less or equal: {3 <= 5}")

# Logical operators
print(f"Logical AND: {True and True}")
print(f"Logical OR: {False or True}")
print(f"Logical NOT: {not False}")

# Identity operators
list1 = [1, 2, 3]
list2 = [1, 2, 3]
list3 = list1

print(f"list1 == list2: {list1 == list2}")    # True (same content)
print(f"list1 is list2: {list1 is list2}")    # False (different objects)
print(f"list1 is list3: {list1 is list3}")    # True (same object)

# Membership operators
fruits = ["apple", "banana", "orange"]
print(f"'apple' in fruits: {'apple' in fruits}")
print(f"'grape' not in fruits: {'grape' not in fruits}")

# ============================================================================
# CONSTANTS AND BEST PRACTICES
# ============================================================================

# Constants (by convention, use ALL_CAPS)
PI = 3.14159
MAX_USERS = 1000
DATABASE_URL = "postgresql://localhost:5432/mydb"

# Python doesn't have true constants, but convention is important
# Use modules like 'typing' for better type hints in larger projects

print("\n" + "="*50)
print("SUMMARY OF KEY CONCEPTS:")
print("="*50)
print("1. Variables are dynamically typed")
print("2. Use meaningful names with snake_case")
print("3. Be aware of floating-point precision issues")
print("4. Use 'is' for None comparisons")
print("5. Understand truthiness/falsiness")
print("6. Use f-strings for string formatting")
print("7. isinstance() is better than type() for type checking")
print("8. Handle type conversions safely with try/except")