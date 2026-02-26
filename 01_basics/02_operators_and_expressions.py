#!/usr/bin/env python3
"""
Python Basics: Operators and Expressions
=========================================

This file covers:
- All Python operators in detail
- Operator precedence and associativity
- Expression evaluation
- Bitwise operations
- Common operator pitfalls
"""

# ============================================================================
# ARITHMETIC OPERATORS
# ============================================================================

print("ARITHMETIC OPERATORS")
print("="*30)

a, b = 17, 5

print(f"a = {a}, b = {b}")
print(f"Addition:       a + b = {a + b}")
print(f"Subtraction:    a - b = {a - b}")
print(f"Multiplication: a * b = {a * b}")
print(f"Division:       a / b = {a / b}")        # Always returns float
print(f"Floor division: a // b = {a // b}")      # Returns integer part
print(f"Modulus:        a % b = {a % b}")        # Remainder
print(f"Exponentiation: a ** b = {a ** b}")      # Power

# Special cases and edge cases
print(f"\nSpecial division cases:")
print(f"17 / 5 = {17 / 5}")     # 3.4 (float)
print(f"17 // 5 = {17 // 5}")   # 3 (floor division)
print(f"-17 // 5 = {-17 // 5}") # -4 (floors towards negative infinity)
print(f"17 % 5 = {17 % 5}")     # 2 (remainder)
print(f"-17 % 5 = {-17 % 5}")   # 3 (sign follows divisor in Python)

# Modulus with floats
print(f"17.5 % 5 = {17.5 % 5}")

# Large number support (Python handles big integers automatically)
large_num = 2 ** 100
print(f"2^100 = {large_num}")

# ============================================================================
# COMPARISON OPERATORS
# ============================================================================

print("\n\nCOMPARISON OPERATORS")
print("="*30)

x, y = 10, 20

print(f"x = {x}, y = {y}")
print(f"Equal:              x == y  → {x == y}")
print(f"Not equal:          x != y  → {x != y}")
print(f"Less than:          x < y   → {x < y}")
print(f"Greater than:       x > y   → {x > y}")
print(f"Less or equal:      x <= y  → {x <= y}")
print(f"Greater or equal:   x >= y  → {x >= y}")

# Chained comparisons (very Pythonic!)
age = 25
print(f"\nChained comparisons:")
print(f"18 <= age <= 65: {18 <= age <= 65}")
print(f"0 < age < 100: {0 < age < 100}")

# String comparisons (lexicographic order)
print(f"\nString comparisons:")
print(f"'apple' < 'banana': {'apple' < 'banana'}")
print(f"'A' < 'a': {'A' < 'a'}")  # ASCII values: A=65, a=97

# PITFALL: Comparing different types
try:
    result = "5" > 3  # This will raise TypeError in Python 3
except TypeError as e:
    print(f"Type comparison error: {e}")

# ============================================================================
# LOGICAL OPERATORS
# ============================================================================

print("\n\nLOGICAL OPERATORS")
print("="*30)

# Basic logical operations
print(f"True and True:   {True and True}")
print(f"True and False:  {True and False}")
print(f"False or True:   {False or True}")
print(f"False or False:  {False or False}")
print(f"not True:        {not True}")
print(f"not False:       {not False}")

# Short-circuit evaluation
print(f"\nShort-circuit evaluation:")
def func_true():
    print("  func_true() called")
    return True

def func_false():
    print("  func_false() called")
    return False

print("Testing 'and' short-circuit:")
result = func_false() and func_true()  # func_true() not called
print(f"Result: {result}")

print("\nTesting 'or' short-circuit:")
result = func_true() or func_false()   # func_false() not called
print(f"Result: {result}")

# Logical operators with non-boolean values
print(f"\nLogical operators return values, not just True/False:")
print(f"'hello' and 'world': {'hello' and 'world'}")  # Returns 'world'
print(f"'' and 'world': {'' and 'world'}")            # Returns ''
print(f"'hello' or 'world': {'hello' or 'world'}")    # Returns 'hello'
print(f"'' or 'world': {'' or 'world'}")              # Returns 'world'

# ============================================================================
# BITWISE OPERATORS
# ============================================================================

print("\n\nBITWISE OPERATORS")
print("="*30)

a, b = 60, 13  # 60 = 0011 1100, 13 = 0000 1101

print(f"a = {a} (binary: {bin(a)})")
print(f"b = {b} (binary: {bin(b)})")
print(f"AND:  a & b  = {a & b} (binary: {bin(a & b)})")
print(f"OR:   a | b  = {a | b} (binary: {bin(a | b)})")
print(f"XOR:  a ^ b  = {a ^ b} (binary: {bin(a ^ b)})")
print(f"NOT:  ~a     = {~a} (binary: {bin(~a & 0xFF)})")  # Show only 8 bits
print(f"Left shift:  a << 2 = {a << 2} (binary: {bin(a << 2)})")
print(f"Right shift: a >> 2 = {a >> 2} (binary: {bin(a >> 2)})")

# Practical uses of bitwise operators
print(f"\nPractical uses:")
# Check if number is even/odd
num = 42
print(f"{num} is {'even' if num & 1 == 0 else 'odd'}")

# Set/clear specific bits (flags)
flags = 0b00000000
FLAG_READ = 0b00000001
FLAG_WRITE = 0b00000010
FLAG_EXECUTE = 0b00000100

# Set flags
flags |= FLAG_READ | FLAG_WRITE
print(f"Flags after setting READ and WRITE: {bin(flags)}")

# Check if flag is set
has_read = bool(flags & FLAG_READ)
print(f"Has READ permission: {has_read}")

# ============================================================================
# ASSIGNMENT OPERATORS
# ============================================================================

print("\n\nASSIGNMENT OPERATORS")
print("="*30)

x = 10
print(f"Initial x = {x}")

x += 5    # x = x + 5
print(f"After x += 5: {x}")

x -= 3    # x = x - 3
print(f"After x -= 3: {x}")

x *= 2    # x = x * 2
print(f"After x *= 2: {x}")

x /= 4    # x = x / 4
print(f"After x /= 4: {x}")

x = 25
x //= 3   # x = x // 3
print(f"After x //= 3: {x}")

x %= 5    # x = x % 5
print(f"After x %= 5: {x}")

x = 3
x **= 2   # x = x ** 2
print(f"After x **= 2: {x}")

# Bitwise assignment operators
x = 12
x &= 7    # x = x & 7
print(f"After x &= 7: {x}")

x = 12
x |= 7    # x = x | 7
print(f"After x |= 7: {x}")

x = 12
x ^= 7    # x = x ^ 7
print(f"After x ^= 7: {x}")

x = 12
x <<= 2   # x = x << 2
print(f"After x <<= 2: {x}")

x >>= 1   # x = x >> 1
print(f"After x >>= 1: {x}")

# ============================================================================
# IDENTITY AND MEMBERSHIP OPERATORS
# ============================================================================

print("\n\nIDENTITY AND MEMBERSHIP OPERATORS")
print("="*30)

# Identity operators (is, is not)
a = [1, 2, 3]
b = [1, 2, 3]
c = a

print(f"a = {a}")
print(f"b = {b}")
print(f"c = a")
print(f"a == b: {a == b}")      # True (same content)
print(f"a is b: {a is b}")      # False (different objects)
print(f"a is c: {a is c}")      # True (same object)
print(f"id(a): {id(a)}")
print(f"id(b): {id(b)}")
print(f"id(c): {id(c)}")

# Special case with small integers and strings (interning)
x = 5
y = 5
print(f"x is y (both 5): {x is y}")  # True (small ints are cached)

x = 1000
y = 1000
print(f"x is y (both 1000): {x is y}")  # May be False (not cached)

# None comparisons (always use 'is')
value = None
print(f"value is None: {value is None}")        # Correct
print(f"value == None: {value == None}")        # Works but not recommended

# Membership operators (in, not in)
fruits = ['apple', 'banana', 'cherry']
print(f"'apple' in fruits: {'apple' in fruits}")
print(f"'grape' not in fruits: {'grape' not in fruits}")

# With strings
text = "Hello, World!"
print(f"'World' in text: {'World' in text}")
print(f"'world' in text: {'world' in text}")  # Case sensitive!

# With dictionaries (checks keys)
person = {'name': 'Alice', 'age': 30}
print(f"'name' in person: {'name' in person}")
print(f"'Alice' in person: {'Alice' in person}")  # False (not a key)

# ============================================================================
# OPERATOR PRECEDENCE AND ASSOCIATIVITY
# ============================================================================

print("\n\nOPERATOR PRECEDENCE")
print("="*30)

# Operator precedence from highest to lowest:
# 1. Parentheses ()
# 2. Exponentiation **
# 3. Unary +, -, not
# 4. Multiplication *, Division /, Floor division //, Modulus %
# 5. Addition +, Subtraction -
# 6. Bitwise shifts <<, >>
# 7. Bitwise AND &
# 8. Bitwise XOR ^
# 9. Bitwise OR |
# 10. Comparisons ==, !=, <, >, <=, >=, is, is not, in, not in
# 11. Boolean NOT not
# 12. Boolean AND and
# 13. Boolean OR or

result1 = 2 + 3 * 4        # 14, not 20
result2 = (2 + 3) * 4      # 20
print(f"2 + 3 * 4 = {result1}")
print(f"(2 + 3) * 4 = {result2}")

result3 = 2 ** 3 ** 2      # 512, not 64 (right associative)
result4 = (2 ** 3) ** 2    # 64
print(f"2 ** 3 ** 2 = {result3}")
print(f"(2 ** 3) ** 2 = {result4}")

result5 = True or False and False  # True (and has higher precedence)
result6 = (True or False) and False  # False
print(f"True or False and False = {result5}")
print(f"(True or False) and False = {result6}")

# ============================================================================
# COMMON PITFALLS AND BEST PRACTICES
# ============================================================================

print("\n\nCOMMON PITFALLS AND BEST PRACTICES")
print("="*30)

# Pitfall 1: Floating point comparison
a = 0.1 + 0.2
b = 0.3
print(f"0.1 + 0.2 == 0.3: {a == b}")  # False!
print(f"Difference: {abs(a - b)}")

# Solution: Use tolerance for float comparison
tolerance = 1e-9
print(f"Close enough: {abs(a - b) < tolerance}")

# Pitfall 2: Chained assignment with mutable objects
list1 = list2 = []  # Both point to same list!
list1.append(1)
print(f"list1: {list1}, list2: {list2}")  # Both show [1]

# Solution: Create separate objects
list3 = []
list4 = []
list3.append(1)
print(f"list3: {list3}, list4: {list4}")  # Only list3 shows [1]

# Pitfall 3: Boolean evaluation of empty containers
empty_list = []
if not empty_list:  # Correct way
    print("List is empty")

# Don't do: if empty_list == []  (less efficient)

# Best Practice: Use parentheses for clarity
complex_condition = True and False or True  # Confusing
clear_condition = (True and False) or True  # Clear
print(f"Complex vs clear: {complex_condition} == {clear_condition}")

print("\n" + "="*50)
print("KEY TAKEAWAYS:")
print("="*50)
print("1. Python has rich operator support including bitwise operations")
print("2. Logical operators return values, not just True/False")
print("3. Use 'is' for identity comparison, '==' for value comparison")
print("4. Understand operator precedence or use parentheses")
print("5. Be careful with floating-point comparisons")
print("6. Chained comparisons are Pythonic: 0 < x < 100")
print("7. Short-circuit evaluation can prevent errors and improve performance")