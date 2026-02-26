#!/usr/bin/env python3
"""
Algorithms: Sorting and Searching
=================================

This file covers:
- Built-in sorting functions
- Custom sorting with key functions
- Search algorithms (linear, binary)
- Algorithm complexity analysis
- Implementation of classic algorithms
- Performance comparisons
- When to use different approaches
"""

import random
import time
import bisect
from typing import List, Optional, Callable, Any

# ============================================================================
# BUILT-IN SORTING
# ============================================================================

print("BUILT-IN SORTING")
print("="*40)

# Basic sorting
numbers = [64, 34, 25, 12, 22, 11, 90]
print(f"Original: {numbers}")

# sorted() - returns new list
sorted_numbers = sorted(numbers)
print(f"sorted(): {sorted_numbers}")
print(f"Original unchanged: {numbers}")

# list.sort() - modifies in place
numbers_copy = numbers.copy()
numbers_copy.sort()
print(f"After .sort(): {numbers_copy}")

# Reverse sorting
reverse_sorted = sorted(numbers, reverse=True)
print(f"Reverse sorted: {reverse_sorted}")

# Sorting strings
words = ["banana", "apple", "cherry", "date"]
print(f"Words: {words}")
print(f"Alphabetical: {sorted(words)}")
print(f"By length: {sorted(words, key=len)}")
print(f"By length (reverse): {sorted(words, key=len, reverse=True)}")

# Custom key functions
students = [
    ("Alice", 85, 20),
    ("Bob", 90, 19),
    ("Charlie", 78, 21),
    ("Diana", 92, 18)
]

print(f"\nStudents (name, grade, age): {students}")
print(f"By grade: {sorted(students, key=lambda x: x[1])}")
print(f"By age: {sorted(students, key=lambda x: x[2])}")
print(f"By name: {sorted(students, key=lambda x: x[0])}")

# Multiple sorting criteria
from operator import itemgetter

# Sort by grade (descending), then by age (ascending)
multi_sorted = sorted(students, key=lambda x: (-x[1], x[2]))
print(f"By grade desc, then age asc: {multi_sorted}")

# Using itemgetter for cleaner code
grade_sorted = sorted(students, key=itemgetter(1), reverse=True)
print(f"By grade (itemgetter): {grade_sorted}")

# ============================================================================
# CUSTOM SORTING EXAMPLES
# ============================================================================

print("\n\nCUSTOM SORTING EXAMPLES")
print("="*40)

# Sorting dictionaries
people = [
    {"name": "Alice", "age": 30, "salary": 70000},
    {"name": "Bob", "age": 25, "salary": 80000},
    {"name": "Charlie", "age": 35, "salary": 75000}
]

print("People by salary:")
for person in sorted(people, key=lambda p: p["salary"], reverse=True):
    print(f"  {person['name']}: ${person['salary']}")

# Sorting with complex criteria
def sort_priority(person):
    """Custom sorting: high salary first, then younger age."""
    return (-person["salary"], person["age"])

print("\nBy salary (desc) then age (asc):")
for person in sorted(people, key=sort_priority):
    print(f"  {person['name']}: ${person['salary']}, age {person['age']}")

# Stable sorting demonstration
data = [("A", 1), ("B", 2), ("A", 3), ("C", 1), ("B", 4)]
print(f"\nOriginal: {data}")
print(f"Sort by second element: {sorted(data, key=lambda x: x[1])}")
# Note: elements with same key maintain relative order (stable sort)

# ============================================================================
# SEARCH ALGORITHMS
# ============================================================================

print("\n\nSEARCH ALGORITHMS")
print("="*40)

# Linear search
def linear_search(arr: List[Any], target: Any) -> Optional[int]:
    """Find target in array using linear search. O(n) time."""
    for i, item in enumerate(arr):
        if item == target:
            return i
    return None

numbers = [64, 34, 25, 12, 22, 11, 90]
target = 22
result = linear_search(numbers, target)
print(f"Linear search for {target} in {numbers}: index {result}")

# Binary search (requires sorted array)
def binary_search(arr: List[Any], target: Any) -> Optional[int]:
    """Find target in sorted array using binary search. O(log n) time."""
    left, right = 0, len(arr) - 1

    while left <= right:
        mid = (left + right) // 2
        mid_val = arr[mid]

        if mid_val == target:
            return mid
        elif mid_val < target:
            left = mid + 1
        else:
            right = mid - 1

    return None

sorted_numbers = sorted(numbers)
result = binary_search(sorted_numbers, target)
print(f"Binary search for {target} in {sorted_numbers}: index {result}")

# Binary search with bisect module
import bisect

sorted_list = [1, 3, 5, 7, 9, 11, 13, 15]
target = 7

# Find insertion point
insertion_point = bisect.bisect_left(sorted_list, target)
if insertion_point < len(sorted_list) and sorted_list[insertion_point] == target:
    print(f"Found {target} at index {insertion_point} using bisect")
else:
    print(f"{target} not found, would insert at index {insertion_point}")

# ============================================================================
# SORTING ALGORITHM IMPLEMENTATIONS
# ============================================================================

print("\n\nSORTING ALGORITHM IMPLEMENTATIONS")
print("="*40)

# Bubble Sort - O(n²) time, O(1) space
def bubble_sort(arr: List[int]) -> List[int]:
    """Bubble sort implementation."""
    arr = arr.copy()  # Don't modify original
    n = len(arr)

    for i in range(n):
        # Flag to optimize - if no swaps, array is sorted
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break

    return arr

# Selection Sort - O(n²) time, O(1) space
def selection_sort(arr: List[int]) -> List[int]:
    """Selection sort implementation."""
    arr = arr.copy()
    n = len(arr)

    for i in range(n):
        # Find minimum element in remaining array
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j

        # Swap minimum with first element
        arr[i], arr[min_idx] = arr[min_idx], arr[i]

    return arr

# Insertion Sort - O(n²) time, O(1) space, but good for small/nearly sorted arrays
def insertion_sort(arr: List[int]) -> List[int]:
    """Insertion sort implementation."""
    arr = arr.copy()

    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1

        # Move elements greater than key one position ahead
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1

        arr[j + 1] = key

    return arr

# Merge Sort - O(n log n) time, O(n) space
def merge_sort(arr: List[int]) -> List[int]:
    """Merge sort implementation."""
    if len(arr) <= 1:
        return arr.copy()

    # Divide
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    # Conquer (merge)
    return merge(left, right)

def merge(left: List[int], right: List[int]) -> List[int]:
    """Merge two sorted arrays."""
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # Add remaining elements
    result.extend(left[i:])
    result.extend(right[j:])
    return result

# Quick Sort - O(n log n) average, O(n²) worst case, O(log n) space
def quick_sort(arr: List[int]) -> List[int]:
    """Quick sort implementation."""
    if len(arr) <= 1:
        return arr.copy()

    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    return quick_sort(left) + middle + quick_sort(right)

# Test all sorting algorithms
test_data = [64, 34, 25, 12, 22, 11, 90, 5, 77, 30]
print(f"Original data: {test_data}")

algorithms = [
    ("Bubble Sort", bubble_sort),
    ("Selection Sort", selection_sort),
    ("Insertion Sort", insertion_sort),
    ("Merge Sort", merge_sort),
    ("Quick Sort", quick_sort),
    ("Python sorted()", sorted)
]

for name, func in algorithms:
    result = func(test_data)
    print(f"{name:15}: {result}")

# ============================================================================
# PERFORMANCE COMPARISON
# ============================================================================

print("\n\nPERFORMANCE COMPARISON")
print("="*40)

def time_algorithm(func: Callable, data: List[int]) -> float:
    """Time how long an algorithm takes."""
    start_time = time.time()
    func(data)
    return time.time() - start_time

def performance_test():
    """Compare sorting algorithm performance."""
    sizes = [100, 500, 1000]

    # Test different algorithms on different sizes
    algorithms = [
        ("Insertion Sort", insertion_sort),
        ("Merge Sort", merge_sort),
        ("Quick Sort", quick_sort),
        ("Python sorted()", sorted)
    ]

    for size in sizes:
        print(f"\nArray size: {size}")
        test_data = [random.randint(1, 1000) for _ in range(size)]

        for name, func in algorithms:
            time_taken = time_algorithm(func, test_data)
            print(f"  {name:15}: {time_taken:.4f} seconds")

# Run performance test (comment out if too slow)
# performance_test()

# ============================================================================
# ADVANCED SEARCHING
# ============================================================================

print("\n\nADVANCED SEARCHING")
print("="*40)

# Binary search variations
def binary_search_leftmost(arr: List[int], target: int) -> int:
    """Find leftmost position where target could be inserted."""
    left, right = 0, len(arr)

    while left < right:
        mid = (left + right) // 2
        if arr[mid] < target:
            left = mid + 1
        else:
            right = mid

    return left

def binary_search_rightmost(arr: List[int], target: int) -> int:
    """Find rightmost position where target could be inserted."""
    left, right = 0, len(arr)

    while left < right:
        mid = (left + right) // 2
        if arr[mid] <= target:
            left = mid + 1
        else:
            right = mid

    return left

# Test with duplicates
data_with_dupes = [1, 2, 2, 2, 3, 4, 4, 5]
target = 2

left_pos = binary_search_leftmost(data_with_dupes, target)
right_pos = binary_search_rightmost(data_with_dupes, target)

print(f"Data: {data_with_dupes}")
print(f"Target {target}: leftmost insert position: {left_pos}")
print(f"Target {target}: rightmost insert position: {right_pos}")
print(f"All occurrences at indices: {list(range(left_pos, right_pos))}")

# Jump search - O(√n) time
def jump_search(arr: List[int], target: int) -> Optional[int]:
    """Jump search algorithm."""
    import math

    n = len(arr)
    step = int(math.sqrt(n))
    prev = 0

    # Jump through blocks
    while arr[min(step, n) - 1] < target:
        prev = step
        step += int(math.sqrt(n))
        if prev >= n:
            return None

    # Linear search in the identified block
    while arr[prev] < target:
        prev += 1
        if prev == min(step, n):
            return None

    if arr[prev] == target:
        return prev

    return None

# Test jump search
large_sorted = list(range(0, 100, 2))  # [0, 2, 4, 6, ..., 98]
target = 42
result = jump_search(large_sorted, target)
print(f"Jump search for {target}: index {result}")

# ============================================================================
# PRACTICAL APPLICATIONS
# ============================================================================

print("\n\nPRACTICAL APPLICATIONS")
print("="*40)

# Finding top K elements
def find_top_k(arr: List[int], k: int) -> List[int]:
    """Find top k largest elements."""
    import heapq
    return heapq.nlargest(k, arr)

def find_bottom_k(arr: List[int], k: int) -> List[int]:
    """Find bottom k smallest elements."""
    import heapq
    return heapq.nsmallest(k, arr)

data = [23, 45, 12, 67, 34, 89, 56, 78, 90, 43]
k = 3

print(f"Data: {data}")
print(f"Top {k} elements: {find_top_k(data, k)}")
print(f"Bottom {k} elements: {find_bottom_k(data, k)}")

# Median finding
def find_median(arr: List[int]) -> float:
    """Find median of array."""
    sorted_arr = sorted(arr)
    n = len(sorted_arr)

    if n % 2 == 0:
        return (sorted_arr[n//2 - 1] + sorted_arr[n//2]) / 2
    else:
        return sorted_arr[n//2]

print(f"Median of {data}: {find_median(data)}")

# Two Sum problem using sorting
def two_sum_sorted(arr: List[int], target: int) -> Optional[tuple]:
    """Find two numbers that sum to target using two pointers."""
    # Create list of (value, original_index) pairs
    indexed_arr = [(val, i) for i, val in enumerate(arr)]
    indexed_arr.sort()  # Sort by value

    left, right = 0, len(indexed_arr) - 1

    while left < right:
        current_sum = indexed_arr[left][0] + indexed_arr[right][0]

        if current_sum == target:
            return (indexed_arr[left][1], indexed_arr[right][1])
        elif current_sum < target:
            left += 1
        else:
            right -= 1

    return None

numbers = [2, 7, 11, 15]
target_sum = 9
result = two_sum_sorted(numbers, target_sum)
print(f"Two sum in {numbers} for target {target_sum}: indices {result}")

# ============================================================================
# ALGORITHM COMPLEXITY ANALYSIS
# ============================================================================

print("\n\nALGORITHM COMPLEXITY ANALYSIS")
print("="*40)

print("TIME COMPLEXITY COMPARISON:")
print("Algorithm        | Best Case  | Average    | Worst Case | Space")
print("-" * 65)
print("Bubble Sort      | O(n)       | O(n²)      | O(n²)      | O(1)")
print("Selection Sort   | O(n²)      | O(n²)      | O(n²)      | O(1)")
print("Insertion Sort   | O(n)       | O(n²)      | O(n²)      | O(1)")
print("Merge Sort       | O(n log n) | O(n log n) | O(n log n) | O(n)")
print("Quick Sort       | O(n log n) | O(n log n) | O(n²)      | O(log n)")
print("Python sorted()  | O(n)       | O(n log n) | O(n log n) | O(n)")
print()
print("SEARCH COMPLEXITY:")
print("Linear Search    | O(1)       | O(n)       | O(n)       | O(1)")
print("Binary Search    | O(1)       | O(log n)   | O(log n)   | O(1)")
print("Jump Search      | O(1)       | O(√n)      | O(√n)      | O(1)")

# ============================================================================
# BEST PRACTICES AND RECOMMENDATIONS
# ============================================================================

print("\n\nBEST PRACTICES AND RECOMMENDATIONS")
print("="*40)

print("WHEN TO USE DIFFERENT SORTING ALGORITHMS:")
print()
print("Use Python's built-in sorted() or list.sort() for:")
print("  ✓ Most general-purpose sorting needs")
print("  ✓ Production code (highly optimized)")
print("  ✓ Complex objects with custom key functions")
print()
print("Use Insertion Sort for:")
print("  ✓ Small datasets (< 50 elements)")
print("  ✓ Nearly sorted data")
print("  ✓ Online algorithms (processing data as it arrives)")
print()
print("Use Merge Sort for:")
print("  ✓ Guaranteed O(n log n) performance")
print("  ✓ Stable sorting required")
print("  ✓ Large datasets where worst-case matters")
print()
print("Use Quick Sort for:")
print("  ✓ Average case performance is most important")
print("  ✓ Memory is limited")
print("  ✓ Simple implementation needed")

print("\nWHEN TO USE DIFFERENT SEARCH ALGORITHMS:")
print()
print("Use Linear Search for:")
print("  ✓ Unsorted data")
print("  ✓ Small datasets")
print("  ✓ Finding all occurrences")
print()
print("Use Binary Search for:")
print("  ✓ Sorted data")
print("  ✓ Large datasets")
print("  ✓ Repeated searches")
print()
print("Use Python's 'in' operator for:")
print("  ✓ Lists (automatically uses appropriate search)")
print("  ✓ Sets/dicts (O(1) average case)")

print("\n" + "="*50)
print("ALGORITHM BEST PRACTICES:")
print("="*50)
print("1. Use built-in functions when possible (sorted, min, max)")
print("2. Choose the right algorithm for your data size and characteristics")
print("3. Consider whether you need stable sorting")
print("4. Profile your code if performance is critical")
print("5. Understand time/space complexity trade-offs")
print("6. Use appropriate data structures (sets for membership testing)")
print("7. Consider preprocessing data (sorting once, searching many times)")
print("8. Be aware of worst-case scenarios")
print("9. Test with realistic data sizes")
print("10. Document complexity assumptions in your code")