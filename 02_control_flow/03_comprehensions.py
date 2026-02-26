#!/usr/bin/env python3
"""
Control Flow: Comprehensions
============================

This file covers:
- List comprehensions
- Dictionary comprehensions
- Set comprehensions
- Generator expressions
- Nested comprehensions
- Performance comparisons
- When to use comprehensions vs loops
"""

import time
import random

# ============================================================================
# LIST COMPREHENSIONS
# ============================================================================

print("LIST COMPREHENSIONS")
print("="*40)

# Basic syntax: [expression for item in iterable]
numbers = [1, 2, 3, 4, 5]
squares = [x**2 for x in numbers]
print(f"Numbers: {numbers}")
print(f"Squares: {squares}")

# With condition: [expression for item in iterable if condition]
even_squares = [x**2 for x in numbers if x % 2 == 0]
print(f"Even squares: {even_squares}")

# String operations
words = ["hello", "world", "python", "programming"]
uppercase_words = [word.upper() for word in words]
long_words = [word for word in words if len(word) > 5]

print(f"Original words: {words}")
print(f"Uppercase: {uppercase_words}")
print(f"Long words: {long_words}")

# Mathematical operations
celsius_temps = [0, 20, 30, 40, 100]
fahrenheit_temps = [(c * 9/5) + 32 for c in celsius_temps]

print(f"Celsius: {celsius_temps}")
print(f"Fahrenheit: {fahrenheit_temps}")

# Working with strings
sentence = "The quick brown fox jumps"
vowels = [char for char in sentence if char.lower() in 'aeiou']
consonants = [char for char in sentence if char.isalpha() and char.lower() not in 'aeiou']

print(f"Sentence: '{sentence}'")
print(f"Vowels: {vowels}")
print(f"Consonants: {consonants}")

# ============================================================================
# CONDITIONAL EXPRESSIONS IN COMPREHENSIONS
# ============================================================================

print("\n\nCONDITIONAL EXPRESSIONS")
print("="*40)

# Ternary operator in comprehensions
numbers = range(-5, 6)
absolute_values = [x if x >= 0 else -x for x in numbers]
print(f"Numbers: {list(numbers)}")
print(f"Absolute values: {absolute_values}")

# More complex conditional logic
grades = [85, 92, 78, 96, 73, 88]
letter_grades = [
    'A' if grade >= 90 else
    'B' if grade >= 80 else
    'C' if grade >= 70 else
    'D' if grade >= 60 else
    'F'
    for grade in grades
]

print(f"Numeric grades: {grades}")
print(f"Letter grades: {letter_grades}")

# Filtering with complex conditions
words = ["apple", "banana", "cherry", "date", "elderberry"]
filtered_words = [
    word.upper()
    for word in words
    if len(word) > 4 and 'a' in word
]
print(f"Words with length > 4 and containing 'a': {filtered_words}")

# ============================================================================
# DICTIONARY COMPREHENSIONS
# ============================================================================

print("\n\nDICTIONARY COMPREHENSIONS")
print("="*40)

# Basic syntax: {key_expr: value_expr for item in iterable}
numbers = [1, 2, 3, 4, 5]
square_dict = {x: x**2 for x in numbers}
print(f"Square dictionary: {square_dict}")

# Creating dictionary from two lists
names = ["Alice", "Bob", "Charlie"]
ages = [25, 30, 35]
name_age_dict = {name: age for name, age in zip(names, ages)}
print(f"Name-age mapping: {name_age_dict}")

# Dictionary comprehension with conditions
students = ["Alice", "Bob", "Charlie", "David", "Eve"]
student_grades = {student: random.randint(60, 100) for student in students}
passing_students = {name: grade for name, grade in student_grades.items() if grade >= 70}

print(f"All grades: {student_grades}")
print(f"Passing grades: {passing_students}")

# String operations in dictionary comprehensions
words = ["hello", "world", "python"]
word_lengths = {word: len(word) for word in words}
print(f"Word lengths: {word_lengths}")

# Inverting a dictionary
original_dict = {"a": 1, "b": 2, "c": 3}
inverted_dict = {value: key for key, value in original_dict.items()}
print(f"Original: {original_dict}")
print(f"Inverted: {inverted_dict}")

# Processing existing dictionary
prices = {"apple": 1.20, "banana": 0.50, "cherry": 2.00}
discounted_prices = {item: price * 0.9 for item, price in prices.items()}
expensive_items = {item: price for item, price in prices.items() if price > 1.00}

print(f"Original prices: {prices}")
print(f"Discounted (10% off): {discounted_prices}")
print(f"Expensive items: {expensive_items}")

# ============================================================================
# SET COMPREHENSIONS
# ============================================================================

print("\n\nSET COMPREHENSIONS")
print("="*40)

# Basic syntax: {expression for item in iterable}
numbers = [1, 2, 2, 3, 3, 4, 5, 5]
unique_squares = {x**2 for x in numbers}
print(f"Numbers with duplicates: {numbers}")
print(f"Unique squares: {unique_squares}")

# Finding unique characters
text = "hello world"
unique_chars = {char for char in text if char.isalpha()}
unique_vowels = {char for char in text if char.lower() in 'aeiou'}

print(f"Text: '{text}'")
print(f"Unique letters: {unique_chars}")
print(f"Unique vowels: {unique_vowels}")

# Set operations with comprehensions
list1 = [1, 2, 3, 4, 5]
list2 = [4, 5, 6, 7, 8]

# Common elements
common = {x for x in list1 if x in list2}
print(f"List 1: {list1}")
print(f"List 2: {list2}")
print(f"Common elements: {common}")

# Processing files (simulation)
filenames = ["doc.txt", "image.jpg", "data.csv", "photo.png", "script.py"]
extensions = {filename.split('.')[-1] for filename in filenames}
text_files = {filename for filename in filenames if filename.endswith('.txt')}

print(f"Filenames: {filenames}")
print(f"Unique extensions: {extensions}")
print(f"Text files: {text_files}")

# ============================================================================
# GENERATOR EXPRESSIONS
# ============================================================================

print("\n\nGENERATOR EXPRESSIONS")
print("="*40)

# Basic syntax: (expression for item in iterable)
# Note: parentheses instead of square brackets
numbers = range(1, 6)
squares_gen = (x**2 for x in numbers)

print(f"Generator object: {squares_gen}")
print(f"Generator values: {list(squares_gen)}")

# Memory efficiency demonstration
def memory_comparison():
    # List comprehension - creates entire list in memory
    list_comp = [x**2 for x in range(1000000)]

    # Generator expression - creates values on demand
    gen_expr = (x**2 for x in range(1000000))

    print(f"List comprehension created")
    print(f"Generator expression created")

    # Access first few values
    print(f"First 5 from generator: {[next(gen_expr) for _ in range(5)]}")

# memory_comparison()  # Uncomment to run

# Generator for processing large datasets
def process_large_file():
    # Simulate reading lines from a large file
    lines = (f"Line {i}: Some data here" for i in range(1000000))

    # Process only lines containing specific text
    filtered_lines = (line for line in lines if "50" in line)

    # Take first 5 matching lines
    first_five = [next(filtered_lines) for _ in range(5)]
    return first_five

result = process_large_file()
print(f"Filtered lines: {result}")

# Using generators with built-in functions
numbers = range(1, 11)
sum_of_squares = sum(x**2 for x in numbers)  # No need for extra parentheses
max_square = max(x**2 for x in numbers)

print(f"Sum of squares 1-10: {sum_of_squares}")
print(f"Max square 1-10: {max_square}")

# ============================================================================
# NESTED COMPREHENSIONS
# ============================================================================

print("\n\nNESTED COMPREHENSIONS")
print("="*40)

# Nested list comprehension
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
flattened = [item for row in matrix for item in row]
print(f"Matrix: {matrix}")
print(f"Flattened: {flattened}")

# Creating a multiplication table
multiplication_table = [[i * j for j in range(1, 4)] for i in range(1, 4)]
print(f"Multiplication table:")
for row in multiplication_table:
    print(f"  {row}")

# Nested with conditions
matrix = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
even_from_matrix = [item for row in matrix for item in row if item % 2 == 0]
print(f"Even numbers from matrix: {even_from_matrix}")

# Complex nested example: Cartesian product
colors = ["red", "green", "blue"]
sizes = ["S", "M", "L"]
products = [f"{color}-{size}" for color in colors for size in sizes]
print(f"Product combinations: {products}")

# Nested dictionary comprehension
students = ["Alice", "Bob", "Charlie"]
subjects = ["Math", "Science", "English"]
grades = {
    student: {subject: random.randint(70, 100) for subject in subjects}
    for student in students
}
print(f"Student grades:")
for student, subjects_grades in grades.items():
    print(f"  {student}: {subjects_grades}")

# ============================================================================
# PERFORMANCE COMPARISONS
# ============================================================================

print("\n\nPERFORMANCE COMPARISONS")
print("="*40)

def compare_performance():
    n = 100000

    # Method 1: Traditional for loop
    start_time = time.time()
    result1 = []
    for x in range(n):
        if x % 2 == 0:
            result1.append(x**2)
    loop_time = time.time() - start_time

    # Method 2: List comprehension
    start_time = time.time()
    result2 = [x**2 for x in range(n) if x % 2 == 0]
    comp_time = time.time() - start_time

    # Method 3: map and filter
    start_time = time.time()
    result3 = list(map(lambda x: x**2, filter(lambda x: x % 2 == 0, range(n))))
    map_time = time.time() - start_time

    print(f"Traditional loop: {loop_time:.4f}s")
    print(f"List comprehension: {comp_time:.4f}s")
    print(f"Map + filter: {map_time:.4f}s")
    print(f"Results equal: {result1 == result2 == result3}")
    print(f"List comprehension is {loop_time/comp_time:.1f}x faster than loop")

compare_performance()

# Memory usage comparison
import sys

def memory_comparison():
    n = 10000

    # List comprehension
    list_comp = [x**2 for x in range(n)]
    list_size = sys.getsizeof(list_comp)

    # Generator expression
    gen_expr = (x**2 for x in range(n))
    gen_size = sys.getsizeof(gen_expr)

    print(f"\nMemory usage:")
    print(f"List comprehension: {list_size} bytes")
    print(f"Generator expression: {gen_size} bytes")
    print(f"List uses {list_size / gen_size:.1f}x more memory")

memory_comparison()

# ============================================================================
# WHEN TO USE COMPREHENSIONS VS LOOPS
# ============================================================================

print("\n\nWHEN TO USE COMPREHENSIONS VS LOOPS")
print("="*40)

# Good use cases for comprehensions:
print("GOOD for comprehensions:")

# 1. Simple transformations
numbers = [1, 2, 3, 4, 5]
doubled = [x * 2 for x in numbers]
print(f"1. Simple transformation: {doubled}")

# 2. Filtering
positives = [x for x in [-2, -1, 0, 1, 2] if x > 0]
print(f"2. Filtering: {positives}")

# 3. Creating dictionaries/sets
word_lengths = {word: len(word) for word in ["hello", "world"]}
print(f"3. Dictionary creation: {word_lengths}")

print("\nBETTER to use loops:")

# 1. Complex logic
def process_complex_data(data):
    results = []
    for item in data:
        # Multiple operations, conditions, function calls
        if item > 0:
            processed = item ** 2
            if processed > 10:
                processed = processed / 2
            results.append(processed)
        else:
            results.append(0)
    return results

data = [-1, 2, 4, 6]
print(f"1. Complex logic: {process_complex_data(data)}")

# 2. Side effects (printing, file I/O, etc.)
print("2. Side effects (printing each item):")
items = ["apple", "banana", "cherry"]
for i, item in enumerate(items, 1):
    print(f"   Item {i}: {item}")

# 3. Multiple variables
print("3. Multiple variables:")
pairs = [(1, 2), (3, 4), (5, 6)]
for x, y in pairs:
    result = x + y
    print(f"   {x} + {y} = {result}")

# ============================================================================
# ADVANCED COMPREHENSION TECHNIQUES
# ============================================================================

print("\n\nADVANCED TECHNIQUES")
print("="*40)

# Using functions in comprehensions
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes = [x for x in range(2, 20) if is_prime(x)]
print(f"Prime numbers 2-19: {primes}")

# Conditional assignment in comprehensions
numbers = [-3, -1, 0, 2, 5]
processed = [x if x >= 0 else 0 for x in numbers]
print(f"Replace negatives with 0: {processed}")

# Multiple conditions
students = [
    {"name": "Alice", "grade": 85, "attendance": 95},
    {"name": "Bob", "grade": 75, "attendance": 80},
    {"name": "Charlie", "grade": 92, "attendance": 98},
    {"name": "David", "grade": 68, "attendance": 85}
]

honor_students = [
    student["name"]
    for student in students
    if student["grade"] >= 80 and student["attendance"] >= 90
]
print(f"Honor students: {honor_students}")

# Using enumerate in comprehensions
words = ["hello", "world", "python"]
indexed_words = [f"{i}: {word}" for i, word in enumerate(words)]
print(f"Indexed words: {indexed_words}")

# Comprehensions with zip
names = ["Alice", "Bob", "Charlie"]
scores = [85, 92, 78]
results = [f"{name}: {score}" for name, score in zip(names, scores)]
print(f"Name-score pairs: {results}")

# ============================================================================
# COMMON PITFALLS AND BEST PRACTICES
# ============================================================================

print("\n\nCOMMON PITFALLS")
print("="*40)

# Pitfall 1: Overly complex comprehensions
# Bad: Hard to read
complex_bad = [x**2 if x > 0 else -x**2 if x < 0 else 0 for x in range(-3, 4) if abs(x) != 2]
print(f"Complex (bad): {complex_bad}")

# Good: Break it down
def transform_number(x):
    if x > 0:
        return x**2
    elif x < 0:
        return -x**2
    else:
        return 0

complex_good = [transform_number(x) for x in range(-3, 4) if abs(x) != 2]
print(f"Complex (good): {complex_good}")

# Pitfall 2: Modifying variables inside comprehensions
# This doesn't work as expected
counter = 0
# This won't modify the outer counter variable
result = [counter := counter + 1 for _ in range(5)]  # Walrus operator (:=)
print(f"Counter after comprehension: {counter}")

# Pitfall 3: Late binding in comprehensions
# Be careful with lambda functions in comprehensions
funcs = [lambda x: x + i for i in range(3)]
results = [f(10) for f in funcs]
print(f"Late binding issue: {results}")  # All functions use i=2!

# Solution: Use default arguments
funcs_fixed = [lambda x, i=i: x + i for i in range(3)]
results_fixed = [f(10) for f in funcs_fixed]
print(f"Late binding fixed: {results_fixed}")

print("\n" + "="*50)
print("COMPREHENSION BEST PRACTICES:")
print("="*50)
print("1. Use comprehensions for simple transformations and filtering")
print("2. Prefer loops for complex logic or side effects")
print("3. Don't sacrifice readability for brevity")
print("4. Use generator expressions for large datasets")
print("5. Consider memory usage: lists vs generators")
print("6. Use descriptive variable names even in comprehensions")
print("7. Avoid deeply nested comprehensions")
print("8. Be aware of late binding with lambda functions")
print("9. Use conditional expressions judiciously")
print("10. Profile performance for critical code")