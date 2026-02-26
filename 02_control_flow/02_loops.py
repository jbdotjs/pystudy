#!/usr/bin/env python3
"""
Control Flow: Loops
===================

This file covers:
- for loops and iteration
- while loops
- Loop control statements (break, continue, pass)
- Loop else clauses
- Nested loops
- Common patterns and optimizations
"""

import time
import random

# ============================================================================
# FOR LOOPS - BASIC ITERATION
# ============================================================================

print("FOR LOOPS - BASIC ITERATION")
print("="*40)

# Iterating over sequences
fruits = ["apple", "banana", "cherry"]
print("Fruits:")
for fruit in fruits:
    print(f"  {fruit}")

# Iterating over strings
word = "Python"
print(f"\nLetters in '{word}':")
for letter in word:
    print(f"  {letter}")

# Iterating over dictionaries
person = {"name": "Alice", "age": 30, "city": "New York"}
print("\nDictionary iteration:")

# Keys only (default)
print("Keys:")
for key in person:
    print(f"  {key}")

# Key-value pairs
print("Key-value pairs:")
for key, value in person.items():
    print(f"  {key}: {value}")

# Values only
print("Values:")
for value in person.values():
    print(f"  {value}")

# ============================================================================
# RANGE FUNCTION
# ============================================================================

print("\n\nRANGE FUNCTION")
print("="*40)

# Basic range usage
print("range(5):")
for i in range(5):
    print(f"  {i}")

print("\nrange(2, 8):")
for i in range(2, 8):
    print(f"  {i}")

print("\nrange(0, 10, 2):")  # Start, stop, step
for i in range(0, 10, 2):
    print(f"  {i}")

print("\nrange(10, 0, -1):")  # Countdown
for i in range(10, 0, -1):
    print(f"  {i}")

# Using range with sequences
numbers = [10, 20, 30, 40, 50]
print(f"\nAccessing by index:")
for i in range(len(numbers)):
    print(f"  Index {i}: {numbers[i]}")

# Better: Use enumerate() instead
print(f"\nUsing enumerate (preferred):")
for i, number in enumerate(numbers):
    print(f"  Index {i}: {number}")

# enumerate with custom start
print(f"\nEnumerate with custom start:")
for i, number in enumerate(numbers, start=1):
    print(f"  Position {i}: {number}")

# ============================================================================
# WHILE LOOPS
# ============================================================================

print("\n\nWHILE LOOPS")
print("="*40)

# Basic while loop
count = 0
print("Counting to 5:")
while count < 5:
    print(f"  Count: {count}")
    count += 1

# While loop with user input simulation
attempts = 0
max_attempts = 3
password = "secret"

print(f"\nPassword attempt simulation:")
while attempts < max_attempts:
    # Simulate user input
    user_input = "wrong" if attempts < 2 else "secret"
    print(f"  Attempt {attempts + 1}: Trying password '{user_input}'")

    if user_input == password:
        print("  Access granted!")
        break
    else:
        attempts += 1
        remaining = max_attempts - attempts
        if remaining > 0:
            print(f"  Wrong password. {remaining} attempts remaining.")
        else:
            print("  Access denied. Too many failed attempts.")

# Infinite loop with break condition
print(f"\nInfinite loop example:")
counter = 0
while True:
    print(f"  Counter: {counter}")
    counter += 1
    if counter >= 3:
        print("  Breaking out of infinite loop")
        break

# ============================================================================
# LOOP CONTROL STATEMENTS
# ============================================================================

print("\n\nLOOP CONTROL STATEMENTS")
print("="*40)

# break statement
print("Using break to find first even number:")
numbers = [1, 3, 7, 4, 9, 2, 8]
for num in numbers:
    print(f"  Checking {num}")
    if num % 2 == 0:
        print(f"  Found first even number: {num}")
        break
else:
    print("  No even number found")

# continue statement
print(f"\nUsing continue to skip odd numbers:")
for num in range(1, 11):
    if num % 2 == 1:  # Skip odd numbers
        continue
    print(f"  Even number: {num}")

# pass statement (placeholder)
print(f"\nUsing pass as placeholder:")
for i in range(3):
    if i == 1:
        pass  # TODO: Implement special handling for i == 1
    else:
        print(f"  Processing {i}")

# ============================================================================
# LOOP ELSE CLAUSES
# ============================================================================

print("\n\nLOOP ELSE CLAUSES")
print("="*40)

# for-else: else runs if loop completes normally (no break)
print("Searching for a specific number:")
target = 7
numbers = [1, 3, 5, 9, 11]

for num in numbers:
    print(f"  Checking {num}")
    if num == target:
        print(f"  Found {target}!")
        break
else:
    print(f"  {target} not found in the list")

# while-else example
print(f"\nWhile-else example:")
countdown = 3
while countdown > 0:
    print(f"  Countdown: {countdown}")
    countdown -= 1
    # No break, so else will execute
else:
    print("  Liftoff!")

# while-else with break
print(f"\nWhile-else with break:")
attempts = 0
while attempts < 5:
    print(f"  Attempt {attempts + 1}")
    if attempts == 2:  # Simulate success
        print("  Success!")
        break
    attempts += 1
else:
    print("  Failed after all attempts")

# ============================================================================
# NESTED LOOPS
# ============================================================================

print("\n\nNESTED LOOPS")
print("="*40)

# Multiplication table
print("Multiplication table (3x3):")
for i in range(1, 4):
    for j in range(1, 4):
        product = i * j
        print(f"{i}x{j}={product:2d}", end="  ")
    print()  # New line after each row

# Matrix iteration
matrix = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
]

print(f"\nMatrix elements:")
for row_idx, row in enumerate(matrix):
    for col_idx, value in enumerate(row):
        print(f"  matrix[{row_idx}][{col_idx}] = {value}")

# Breaking out of nested loops
print(f"\nBreaking out of nested loops:")
found = False
for i in range(3):
    for j in range(3):
        print(f"  Checking ({i}, {j})")
        if i == 1 and j == 2:
            print(f"  Found target at ({i}, {j})")
            found = True
            break
    if found:
        break

# Alternative: Using function to break out of nested loops
def find_in_matrix(matrix, target):
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            if value == target:
                return (i, j)
    return None

position = find_in_matrix(matrix, 5)
print(f"Found 5 at position: {position}")

# ============================================================================
# ITERATING OVER MULTIPLE SEQUENCES
# ============================================================================

print("\n\nITERATING OVER MULTIPLE SEQUENCES")
print("="*40)

# zip() function
names = ["Alice", "Bob", "Charlie"]
ages = [25, 30, 35]
cities = ["New York", "London", "Tokyo"]

print("Using zip():")
for name, age, city in zip(names, ages, cities):
    print(f"  {name} ({age}) lives in {city}")

# zip() with different length sequences
numbers1 = [1, 2, 3, 4, 5]
numbers2 = [10, 20, 30]

print(f"\nZip with different lengths:")
for a, b in zip(numbers1, numbers2):  # Stops at shortest sequence
    print(f"  {a} + {b} = {a + b}")

# itertools.zip_longest for different behavior
from itertools import zip_longest

print(f"\nUsing zip_longest:")
for a, b in zip_longest(numbers1, numbers2, fillvalue=0):
    print(f"  {a} + {b} = {a + b}")

# ============================================================================
# COMMON PATTERNS AND IDIOMS
# ============================================================================

print("\n\nCOMMON PATTERNS")
print("="*40)

# Pattern 1: Processing items with index
items = ["apple", "banana", "cherry"]
print("Items with index:")
for i, item in enumerate(items):
    print(f"  {i}: {item}")

# Pattern 2: Parallel iteration
first_names = ["John", "Jane", "Bob"]
last_names = ["Doe", "Smith", "Johnson"]
print(f"\nFull names:")
for first, last in zip(first_names, last_names):
    print(f"  {first} {last}")

# Pattern 3: Filtering during iteration
numbers = range(1, 11)
print(f"\nEven numbers:")
for num in numbers:
    if num % 2 == 0:
        print(f"  {num}")

# Pattern 4: Accumulating results
numbers = [1, 2, 3, 4, 5]
total = 0
for num in numbers:
    total += num
print(f"Sum: {total}")

# Pattern 5: Finding min/max during iteration
numbers = [42, 17, 89, 3, 56]
min_val = float('inf')
max_val = float('-inf')

for num in numbers:
    if num < min_val:
        min_val = num
    if num > max_val:
        max_val = num

print(f"Min: {min_val}, Max: {max_val}")

# Pattern 6: Grouping consecutive items
from itertools import groupby

data = [1, 1, 2, 2, 2, 3, 1, 1]
print(f"\nGrouping consecutive items:")
for key, group in groupby(data):
    count = len(list(group))
    print(f"  {key} appears {count} times consecutively")

# ============================================================================
# PERFORMANCE CONSIDERATIONS
# ============================================================================

print("\n\nPERFORMANCE CONSIDERATIONS")
print("="*40)

# Avoid modifying list while iterating
numbers = [1, 2, 3, 4, 5]

# Don't do this (can cause issues):
# for i, num in enumerate(numbers):
#     if num % 2 == 0:
#         numbers.pop(i)  # Modifying while iterating!

# Do this instead:
numbers = [num for num in numbers if num % 2 == 1]  # List comprehension
print(f"Odd numbers only: {numbers}")

# Or use filter:
original = [1, 2, 3, 4, 5]
odd_numbers = list(filter(lambda x: x % 2 == 1, original))
print(f"Using filter: {odd_numbers}")

# Iterate backwards when removing items
numbers = [1, 2, 3, 4, 5]
for i in range(len(numbers) - 1, -1, -1):
    if numbers[i] % 2 == 0:
        numbers.pop(i)
print(f"After backward removal: {numbers}")

# ============================================================================
# LOOP OPTIMIZATION TIPS
# ============================================================================

print("\n\nOPTIMIZATION TIPS")
print("="*40)

# Tip 1: Use built-in functions when possible
numbers = range(1000000)

# Slow way
start_time = time.time()
total = 0
for num in range(1000):
    total += num
slow_time = time.time() - start_time

# Fast way
start_time = time.time()
total = sum(range(1000))
fast_time = time.time() - start_time

print(f"Manual sum time: {slow_time:.6f}s")
print(f"Built-in sum time: {fast_time:.6f}s")
print(f"Built-in is {slow_time / fast_time:.1f}x faster")

# Tip 2: Use membership testing efficiently
# Slow for large lists
large_list = list(range(10000))
target = 9999

start_time = time.time()
found = target in large_list
list_time = time.time() - start_time

# Fast for sets
large_set = set(range(10000))
start_time = time.time()
found = target in large_set
set_time = time.time() - start_time

print(f"List membership: {list_time:.6f}s")
print(f"Set membership: {set_time:.6f}s")

# ============================================================================
# COMMON PITFALLS
# ============================================================================

print("\n\nCOMMON PITFALLS")
print("="*40)

# Pitfall 1: Modifying sequence during iteration
original_list = [1, 2, 3, 4, 5]
print("Original list:", original_list)

# Wrong way (can skip elements or cause errors)
test_list = original_list.copy()
for item in test_list:
    if item % 2 == 0:
        test_list.remove(item)  # Dangerous!
print("After wrong removal:", test_list)  # May not remove all even numbers

# Correct way
correct_list = [item for item in original_list if item % 2 == 1]
print("Correct removal:", correct_list)

# Pitfall 2: Loop variable scope
print(f"\nLoop variable scope:")
for i in range(3):
    pass

print(f"i after loop: {i}")  # i is still accessible (value is 2)

# Pitfall 3: Nested loop variable confusion
for i in range(2):
    for i in range(3):  # Reusing same variable name
        pass
print(f"Final i value: {i}")  # Inner loop overwrites outer

# Better: Use different variable names
for outer in range(2):
    for inner in range(3):
        pass
print(f"Outer: {outer}, Inner: {inner}")

print("\n" + "="*50)
print("BEST PRACTICES:")
print("="*50)
print("1. Use for loops for known iterations, while for conditions")
print("2. Prefer enumerate() over range(len())")
print("3. Use zip() for parallel iteration")
print("4. Don't modify sequences while iterating over them")
print("5. Use list comprehensions for simple transformations")
print("6. Consider using built-in functions (sum, max, min, any, all)")
print("7. Use meaningful variable names in loops")
print("8. Use break and continue to control flow")
print("9. Remember that loop variables persist after the loop")
print("10. Use else clauses for 'no-break' logic")