#!/usr/bin/env python3
"""
Data Structures: Built-in Collections
=====================================

This file covers:
- Lists: creation, manipulation, methods
- Tuples: immutable sequences, use cases
- Dictionaries: key-value pairs, methods, performance
- Sets: unique elements, operations
- Performance characteristics
- When to use each data structure
- Common patterns and pitfalls
"""

import time
import sys
from collections import defaultdict, Counter, deque

# ============================================================================
# LISTS - DYNAMIC ARRAYS
# ============================================================================

print("LISTS - DYNAMIC ARRAYS")
print("="*40)

# List creation
empty_list = []
numbers = [1, 2, 3, 4, 5]
mixed_list = [1, "hello", 3.14, True, [1, 2, 3]]
list_from_range = list(range(1, 6))

print(f"Empty list: {empty_list}")
print(f"Numbers: {numbers}")
print(f"Mixed types: {mixed_list}")
print(f"From range: {list_from_range}")

# List comprehensions
squares = [x**2 for x in range(1, 6)]
even_squares = [x**2 for x in range(1, 11) if x % 2 == 0]

print(f"Squares: {squares}")
print(f"Even squares: {even_squares}")

# List methods
fruits = ["apple", "banana", "cherry"]
print(f"Original fruits: {fruits}")

# Adding elements
fruits.append("date")                    # Add to end
fruits.insert(1, "blueberry")           # Insert at index
fruits.extend(["elderberry", "fig"])    # Add multiple

print(f"After additions: {fruits}")

# Removing elements
removed = fruits.pop()                   # Remove and return last
print(f"Removed: {removed}, List: {fruits}")

fruits.remove("banana")                  # Remove first occurrence
print(f"After removing banana: {fruits}")

# Finding elements
try:
    index = fruits.index("cherry")
    print(f"Cherry is at index: {index}")
except ValueError:
    print("Cherry not found")

print(f"Count of apple: {fruits.count('apple')}")

# Sorting and reversing
numbers = [3, 1, 4, 1, 5, 9, 2, 6]
print(f"Original numbers: {numbers}")

sorted_numbers = sorted(numbers)         # Returns new list
print(f"Sorted (new list): {sorted_numbers}")
print(f"Original unchanged: {numbers}")

numbers.sort()                           # Modifies in place
print(f"After sort(): {numbers}")

numbers.reverse()                        # Reverse in place
print(f"After reverse(): {numbers}")

# List slicing
data = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
print(f"Original: {data}")
print(f"data[2:7]: {data[2:7]}")       # Elements 2 to 6
print(f"data[:5]: {data[:5]}")         # First 5 elements
print(f"data[5:]: {data[5:]}")         # From index 5 to end
print(f"data[::2]: {data[::2]}")       # Every second element
print(f"data[::-1]: {data[::-1]}")     # Reverse using slicing

# List as stack (LIFO)
stack = []
stack.append(1)
stack.append(2)
stack.append(3)
print(f"Stack: {stack}")
print(f"Pop: {stack.pop()}")           # Returns 3
print(f"Stack after pop: {stack}")

# ============================================================================
# TUPLES - IMMUTABLE SEQUENCES
# ============================================================================

print("\n\nTUPLES - IMMUTABLE SEQUENCES")
print("="*40)

# Tuple creation
empty_tuple = ()
single_item = (42,)                     # Note the comma!
coordinates = (10, 20)
rgb_color = (255, 128, 0)
mixed_tuple = (1, "hello", 3.14, True)

print(f"Empty tuple: {empty_tuple}")
print(f"Single item: {single_item}")
print(f"Coordinates: {coordinates}")
print(f"RGB color: {rgb_color}")

# Tuple unpacking
x, y = coordinates
print(f"Unpacked coordinates: x={x}, y={y}")

r, g, b = rgb_color
print(f"Unpacked RGB: r={r}, g={g}, b={b}")

# Swapping variables using tuples
a, b = 10, 20
print(f"Before swap: a={a}, b={b}")
a, b = b, a
print(f"After swap: a={a}, b={b}")

# Multiple assignment
name, age, city = "Alice", 30, "New York"
print(f"Person: {name}, {age}, {city}")

# Tuple methods
numbers_tuple = (1, 2, 3, 2, 4, 2, 5)
print(f"Numbers tuple: {numbers_tuple}")
print(f"Count of 2: {numbers_tuple.count(2)}")
print(f"Index of first 3: {numbers_tuple.index(3)}")

# Named tuples
from collections import namedtuple

Point = namedtuple('Point', ['x', 'y'])
person_tuple = namedtuple('Person', ['name', 'age', 'city'])

p1 = Point(10, 20)
p2 = Point(x=30, y=40)

person = person_tuple("Bob", 25, "Boston")

print(f"Point 1: {p1}, x={p1.x}, y={p1.y}")
print(f"Point 2: {p2}")
print(f"Person: {person.name}, {person.age}, {person.city}")

# ============================================================================
# DICTIONARIES - KEY-VALUE PAIRS
# ============================================================================

print("\n\nDICTIONARIES - KEY-VALUE PAIRS")
print("="*40)

# Dictionary creation
empty_dict = {}
student = {
    "name": "Alice",
    "age": 20,
    "major": "Computer Science",
    "gpa": 3.8
}

# Dictionary from sequences
keys = ["apple", "banana", "cherry"]
values = [1.20, 0.50, 2.00]
prices = dict(zip(keys, values))

print(f"Student: {student}")
print(f"Prices: {prices}")

# Dictionary comprehensions
squares_dict = {x: x**2 for x in range(1, 6)}
even_squares_dict = {x: x**2 for x in range(1, 11) if x % 2 == 0}

print(f"Squares dict: {squares_dict}")
print(f"Even squares dict: {even_squares_dict}")

# Accessing and modifying
print(f"Student name: {student['name']}")
print(f"Student GPA: {student.get('gpa', 'N/A')}")
print(f"Student height: {student.get('height', 'Unknown')}")

student['graduation_year'] = 2024      # Add new key
student['gpa'] = 3.9                   # Update existing key

print(f"Updated student: {student}")

# Dictionary methods
print(f"Keys: {list(student.keys())}")
print(f"Values: {list(student.values())}")
print(f"Items: {list(student.items())}")

# Iterating over dictionaries
print("Iterating over student:")
for key in student:
    print(f"  {key}: {student[key]}")

print("Using items():")
for key, value in student.items():
    print(f"  {key}: {value}")

# Dictionary operations
dict1 = {"a": 1, "b": 2}
dict2 = {"c": 3, "d": 4}
dict3 = {"b": 20, "e": 5}

# Merging dictionaries (Python 3.9+)
merged = dict1 | dict2
print(f"Merged dict1 | dict2: {merged}")

# Update with another dictionary
dict1_copy = dict1.copy()
dict1_copy.update(dict3)
print(f"dict1 updated with dict3: {dict1_copy}")

# Default dictionaries
word_count = defaultdict(int)
text = "hello world hello python"

for word in text.split():
    word_count[word] += 1

print(f"Word count: {dict(word_count)}")

# Counter for counting
from collections import Counter
letter_count = Counter("hello world")
print(f"Letter count: {letter_count}")
print(f"Most common letters: {letter_count.most_common(3)}")

# ============================================================================
# SETS - UNIQUE ELEMENTS
# ============================================================================

print("\n\nSETS - UNIQUE ELEMENTS")
print("="*40)

# Set creation
empty_set = set()                       # Note: {} creates empty dict
numbers_set = {1, 2, 3, 4, 5}
from_list = set([1, 2, 2, 3, 3, 4])    # Duplicates removed

print(f"Empty set: {empty_set}")
print(f"Numbers set: {numbers_set}")
print(f"From list (duplicates removed): {from_list}")

# Set comprehensions
even_set = {x for x in range(1, 11) if x % 2 == 0}
print(f"Even numbers set: {even_set}")

# Set operations
set1 = {1, 2, 3, 4, 5}
set2 = {4, 5, 6, 7, 8}

print(f"Set 1: {set1}")
print(f"Set 2: {set2}")
print(f"Union (|): {set1 | set2}")
print(f"Intersection (&): {set1 & set2}")
print(f"Difference (-): {set1 - set2}")
print(f"Symmetric difference (^): {set1 ^ set2}")

# Set methods
fruits_set = {"apple", "banana", "cherry"}
print(f"Original fruits set: {fruits_set}")

fruits_set.add("date")
print(f"After add: {fruits_set}")

fruits_set.update(["elderberry", "fig"])
print(f"After update: {fruits_set}")

fruits_set.discard("banana")            # Safe removal
fruits_set.discard("grape")             # Won't raise error if not found

print(f"After discard: {fruits_set}")

# Set membership testing
print(f"'apple' in fruits_set: {'apple' in fruits_set}")
print(f"'grape' in fruits_set: {'grape' in fruits_set}")

# Removing duplicates from list
numbers_with_duplicates = [1, 2, 2, 3, 3, 3, 4, 4, 5]
unique_numbers = list(set(numbers_with_duplicates))
print(f"Original with duplicates: {numbers_with_duplicates}")
print(f"Unique numbers: {unique_numbers}")

# ============================================================================
# FROZENSETS - IMMUTABLE SETS
# ============================================================================

print("\n\nFROZENSETS - IMMUTABLE SETS")
print("="*40)

# Frozenset creation
fs1 = frozenset([1, 2, 3, 4])
fs2 = frozenset([3, 4, 5, 6])

print(f"Frozenset 1: {fs1}")
print(f"Frozenset 2: {fs2}")
print(f"Union: {fs1 | fs2}")
print(f"Intersection: {fs1 & fs2}")

# Frozensets as dictionary keys (since they're hashable)
set_dict = {
    frozenset([1, 2]): "small numbers",
    frozenset([10, 20, 30]): "bigger numbers"
}

print(f"Dictionary with frozenset keys: {set_dict}")

# ============================================================================
# PERFORMANCE CHARACTERISTICS
# ============================================================================

print("\n\nPERFORMANCE CHARACTERISTICS")
print("="*40)

def performance_test():
    """Compare performance of different data structures."""
    n = 100000

    # List operations
    test_list = list(range(n))
    start_time = time.time()
    50000 in test_list  # Linear search
    list_search_time = time.time() - start_time

    # Set operations
    test_set = set(range(n))
    start_time = time.time()
    50000 in test_set  # Hash lookup
    set_search_time = time.time() - start_time

    # Dictionary operations
    test_dict = {i: f"value_{i}" for i in range(n)}
    start_time = time.time()
    value = test_dict.get(50000)  # Hash lookup
    dict_search_time = time.time() - start_time

    print(f"Search performance for {n} items:")
    print(f"  List search: {list_search_time:.6f} seconds")
    print(f"  Set search: {set_search_time:.6f} seconds")
    print(f"  Dict search: {dict_search_time:.6f} seconds")

    if list_search_time > 0:
        print(f"  Set is {list_search_time / set_search_time:.0f}x faster than list")

performance_test()

# Memory usage comparison
def memory_comparison():
    """Compare memory usage of different structures."""
    data = list(range(1000))

    list_size = sys.getsizeof(data)
    tuple_size = sys.getsizeof(tuple(data))
    set_size = sys.getsizeof(set(data))
    dict_size = sys.getsizeof({i: i for i in data})

    print(f"\nMemory usage for 1000 integers:")
    print(f"  List: {list_size} bytes")
    print(f"  Tuple: {tuple_size} bytes")
    print(f"  Set: {set_size} bytes")
    print(f"  Dict: {dict_size} bytes")

memory_comparison()

# ============================================================================
# WHEN TO USE EACH DATA STRUCTURE
# ============================================================================

print("\n\nWHEN TO USE EACH DATA STRUCTURE")
print("="*40)

print("LISTS:")
print("  ✓ Ordered collection with duplicates allowed")
print("  ✓ Need to access elements by index")
print("  ✓ Frequent append/extend operations")
print("  ✓ Need to maintain insertion order")
print("  ✗ Frequent membership testing (use set instead)")
print("  ✗ Need fast lookup by key (use dict instead)")

print("\nTUPLES:")
print("  ✓ Immutable ordered collection")
print("  ✓ Multiple return values from functions")
print("  ✓ Dictionary keys (if hashable)")
print("  ✓ Coordinates, RGB values, database records")
print("  ✗ Need to modify contents (use list instead)")

print("\nDICTIONARIES:")
print("  ✓ Key-value mapping")
print("  ✓ Fast lookup by key")
print("  ✓ Counting occurrences")
print("  ✓ Caching/memoization")
print("  ✗ Need ordered collection (use list/tuple)")
print("  ✗ Keys must be hashable")

print("\nSETS:")
print("  ✓ Unique elements only")
print("  ✓ Fast membership testing")
print("  ✓ Set operations (union, intersection, etc.)")
print("  ✓ Removing duplicates")
print("  ✗ Need to maintain order")
print("  ✗ Need to access by index")

# ============================================================================
# COMMON PATTERNS AND IDIOMS
# ============================================================================

print("\n\nCOMMON PATTERNS")
print("="*40)

# Pattern 1: Using dict for switch-like behavior
def handle_operation(operation, x, y):
    """Handle mathematical operations using dict."""
    operations = {
        'add': lambda a, b: a + b,
        'subtract': lambda a, b: a - b,
        'multiply': lambda a, b: a * b,
        'divide': lambda a, b: a / b if b != 0 else "Cannot divide by zero"
    }
    return operations.get(operation, lambda a, b: "Unknown operation")(x, y)

print(f"Dict switch - add: {handle_operation('add', 10, 5)}")
print(f"Dict switch - multiply: {handle_operation('multiply', 10, 5)}")

# Pattern 2: Using sets for filtering
allowed_users = {"alice", "bob", "charlie"}
current_user = "alice"

if current_user in allowed_users:
    print(f"Access granted for {current_user}")

# Pattern 3: Using defaultdict for grouping
from collections import defaultdict

students = [
    ("Alice", "Math"),
    ("Bob", "Physics"),
    ("Charlie", "Math"),
    ("Diana", "Physics"),
    ("Eve", "Chemistry")
]

grouped = defaultdict(list)
for name, subject in students:
    grouped[subject].append(name)

print(f"Students by subject: {dict(grouped)}")

# Pattern 4: Using Counter for analysis
text = "the quick brown fox jumps over the lazy dog"
word_freq = Counter(text.split())
print(f"Word frequency: {word_freq}")
print(f"Most common word: {word_freq.most_common(1)[0]}")

# ============================================================================
# COMMON PITFALLS
# ============================================================================

print("\n\nCOMMON PITFALLS")
print("="*40)

# Pitfall 1: Modifying list while iterating
numbers = [1, 2, 3, 4, 5, 6]
print(f"Original numbers: {numbers}")

# Wrong way - can skip elements
numbers_copy = numbers.copy()
for num in numbers_copy:
    if num % 2 == 0:
        numbers.remove(num)  # Modifying original while iterating copy
print(f"After wrong removal: {numbers}")

# Correct way - iterate backwards or use list comprehension
numbers = [1, 2, 3, 4, 5, 6]
numbers = [num for num in numbers if num % 2 == 1]
print(f"After correct removal: {numbers}")

# Pitfall 2: Using mutable objects as default arguments
def bad_function(item, target_list=[]):
    target_list.append(item)
    return target_list

result1 = bad_function("first")
result2 = bad_function("second")
print(f"Bad function result1: {result1}")
print(f"Bad function result2: {result2}")  # Contains both items!

# Correct way
def good_function(item, target_list=None):
    if target_list is None:
        target_list = []
    target_list.append(item)
    return target_list

result3 = good_function("first")
result4 = good_function("second")
print(f"Good function result3: {result3}")
print(f"Good function result4: {result4}")

# Pitfall 3: Dictionary key errors
student_grades = {"Alice": 85, "Bob": 92}

# Wrong way - KeyError if key doesn't exist
try:
    grade = student_grades["Charlie"]
except KeyError:
    print("Charlie not found in grades")

# Better ways
grade = student_grades.get("Charlie", "Not found")
print(f"Charlie's grade: {grade}")

# Or check first
if "Charlie" in student_grades:
    grade = student_grades["Charlie"]
else:
    print("Charlie not in grades")

print("\n" + "="*50)
print("DATA STRUCTURE BEST PRACTICES:")
print("="*50)
print("1. Choose the right data structure for your use case")
print("2. Use sets for membership testing and unique elements")
print("3. Use dicts for key-value mapping and fast lookups")
print("4. Use tuples for immutable sequences and multiple returns")
print("5. Use lists for ordered, mutable sequences")
print("6. Don't modify collections while iterating over them")
print("7. Use dict.get() instead of dict[key] when key might not exist")
print("8. Consider defaultdict and Counter for common patterns")
print("9. Use list/dict/set comprehensions for simple transformations")
print("10. Be aware of performance characteristics for large datasets")