#!/usr/bin/env python3
"""
Control Flow: Conditional Statements
=====================================

This file covers:
- if, elif, else statements
- Conditional expressions (ternary operator)
- Match statements (Python 3.10+)
- Truthiness and boolean contexts
- Common patterns and pitfalls
"""

# ============================================================================
# BASIC IF STATEMENTS
# ============================================================================

print("BASIC IF STATEMENTS")
print("="*30)

# Simple if statement
age = 18
if age >= 18:
    print("You are an adult")

# if-else statement
temperature = 25
if temperature > 30:
    print("It's hot outside")
else:
    print("It's not too hot")

# if-elif-else chain
score = 85
if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
elif score >= 60:
    grade = "D"
else:
    grade = "F"

print(f"Score: {score}, Grade: {grade}")

# ============================================================================
# TRUTHINESS AND BOOLEAN CONTEXT
# ============================================================================

print("\n\nTRUTHINESS IN PYTHON")
print("="*30)

# Falsy values in Python
falsy_values = [False, None, 0, 0.0, "", [], {}, set()]

print("Falsy values:")
for value in falsy_values:
    print(f"  {repr(value):10} → {bool(value)}")

# Truthy values (everything else)
truthy_values = [True, 1, -1, "hello", " ", [1], {"a": 1}, {1, 2}]

print("\nTruthy values:")
for value in truthy_values:
    print(f"  {repr(value):10} → {bool(value)}")

# Practical use of truthiness
user_input = input("Enter your name (or press Enter): ").strip()
if user_input:  # Pythonic way to check for non-empty string
    print(f"Hello, {user_input}!")
else:
    print("Hello, anonymous user!")

# Checking list contents
shopping_list = []  # Empty list
if shopping_list:
    print("You have items to buy")
else:
    print("Your shopping list is empty")

# ============================================================================
# COMPLEX CONDITIONS
# ============================================================================

print("\n\nCOMPLEX CONDITIONS")
print("="*30)

# Combining conditions with logical operators
username = "alice"
password = "secret123"
is_admin = True

if username and password and len(password) >= 8:
    if is_admin:
        print("Admin access granted")
    else:
        print("User access granted")
else:
    print("Access denied")

# Using 'and' and 'or' effectively
age = 25
has_license = True
has_car = False

# Can drive if has license AND (has car OR can rent one)
can_rent = age >= 21
if has_license and (has_car or can_rent):
    print("Can drive")
else:
    print("Cannot drive")

# Chained comparisons (very Pythonic!)
test_score = 85
if 80 <= test_score <= 100:
    print("Excellent score!")

# Multiple chained comparisons
x = 15
if 0 < x < 20 < 30:  # Equivalent to: 0 < x and x < 20 and 20 < 30
    print("x is between 0 and 20, and 20 is less than 30")

# ============================================================================
# MEMBERSHIP AND IDENTITY TESTING
# ============================================================================

print("\n\nMEMBERSHIP AND IDENTITY TESTING")
print("="*30)

# Using 'in' operator
fruits = ["apple", "banana", "cherry"]
user_choice = "apple"

if user_choice in fruits:
    print(f"{user_choice} is available")
else:
    print(f"{user_choice} is not available")

# Using 'not in'
forbidden_words = ["spam", "hack", "virus"]
message = "This is a normal message"

if not any(word in message.lower() for word in forbidden_words):
    print("Message is clean")
else:
    print("Message contains forbidden words")

# Identity testing with 'is'
result = None
if result is None:
    print("No result available")

# Common pattern: checking for None
def get_user_data(user_id):
    # Simulate database lookup
    if user_id == 1:
        return {"name": "Alice", "age": 30}
    else:
        return None

user_data = get_user_data(2)
if user_data is not None:
    print(f"User: {user_data['name']}")
else:
    print("User not found")

# ============================================================================
# CONDITIONAL EXPRESSIONS (TERNARY OPERATOR)
# ============================================================================

print("\n\nCONDITIONAL EXPRESSIONS")
print("="*30)

# Basic ternary operator: value_if_true if condition else value_if_false
age = 17
status = "adult" if age >= 18 else "minor"
print(f"Age {age}: {status}")

# Nested conditional expressions (use sparingly!)
score = 95
grade = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "F"
print(f"Score {score}: Grade {grade}")

# More readable alternative to nested ternary
def get_grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    else:
        return "F"

print(f"Score {score}: Grade {get_grade(score)}")

# Conditional expressions in data structures
numbers = [1, 2, 3, 4, 5]
even_odd = ["even" if n % 2 == 0 else "odd" for n in numbers]
print(f"Numbers: {numbers}")
print(f"Even/Odd: {even_odd}")

# Using conditional expressions for default values
name = None
display_name = name if name else "Anonymous"
print(f"Display name: {display_name}")

# Alternative using 'or' (more Pythonic for this case)
display_name2 = name or "Anonymous"
print(f"Display name 2: {display_name2}")

# ============================================================================
# MATCH STATEMENTS (Python 3.10+)
# ============================================================================

print("\n\nMATCH STATEMENTS (Python 3.10+)")
print("="*30)

import sys
if sys.version_info >= (3, 10):
    # Basic match statement
    def handle_http_status(status):
        match status:
            case 200:
                return "OK"
            case 404:
                return "Not Found"
            case 500:
                return "Internal Server Error"
            case _:  # Default case
                return "Unknown Status"

    print(f"HTTP 200: {handle_http_status(200)}")
    print(f"HTTP 404: {handle_http_status(404)}")
    print(f"HTTP 999: {handle_http_status(999)}")

    # Match with multiple values
    def categorize_day(day):
        match day:
            case "Monday" | "Tuesday" | "Wednesday" | "Thursday" | "Friday":
                return "Weekday"
            case "Saturday" | "Sunday":
                return "Weekend"
            case _:
                return "Invalid day"

    print(f"Monday: {categorize_day('Monday')}")
    print(f"Saturday: {categorize_day('Saturday')}")

    # Match with conditions (guards)
    def categorize_number(x):
        match x:
            case n if n < 0:
                return "Negative"
            case 0:
                return "Zero"
            case n if n > 100:
                return "Large positive"
            case n:
                return "Small positive"

    for num in [-5, 0, 50, 150]:
        print(f"{num}: {categorize_number(num)}")

    # Match with data structures
    def process_point(point):
        match point:
            case (0, 0):
                return "Origin"
            case (0, y):
                return f"On Y-axis at {y}"
            case (x, 0):
                return f"On X-axis at {x}"
            case (x, y):
                return f"Point at ({x}, {y})"

    points = [(0, 0), (0, 5), (3, 0), (2, 4)]
    for point in points:
        print(f"{point}: {process_point(point)}")

else:
    print("Match statements require Python 3.10+")
    print(f"Current version: {sys.version}")

# ============================================================================
# COMMON PATTERNS AND IDIOMS
# ============================================================================

print("\n\nCOMMON PATTERNS")
print("="*30)

# Guard clauses (early returns)
def process_user(user_data):
    # Instead of deeply nested if statements, use guard clauses
    if not user_data:
        return "No user data provided"

    if "email" not in user_data:
        return "Email is required"

    if "@" not in user_data["email"]:
        return "Invalid email format"

    # Main logic here
    return f"Processing user: {user_data['email']}"

# Test guard clauses
print(process_user(None))
print(process_user({}))
print(process_user({"email": "invalid-email"}))
print(process_user({"email": "user@example.com"}))

# Using any() and all() for multiple conditions
numbers = [2, 4, 6, 8]
if all(n % 2 == 0 for n in numbers):
    print("All numbers are even")

grades = [85, 92, 78, 96, 88]
if any(grade >= 90 for grade in grades):
    print("At least one A grade")

# Dictionary-based dispatch (alternative to long if-elif chains)
def calculate_area(shape, **kwargs):
    calculators = {
        "rectangle": lambda: kwargs["width"] * kwargs["height"],
        "circle": lambda: 3.14159 * kwargs["radius"] ** 2,
        "triangle": lambda: 0.5 * kwargs["base"] * kwargs["height"]
    }

    if shape in calculators:
        return calculators[shape]()
    else:
        return "Unknown shape"

print(f"Rectangle area: {calculate_area('rectangle', width=5, height=3)}")
print(f"Circle area: {calculate_area('circle', radius=2):.2f}")

# ============================================================================
# COMMON PITFALLS AND BEST PRACTICES
# ============================================================================

print("\n\nCOMMON PITFALLS")
print("="*30)

# Pitfall 1: Assignment in conditions (not allowed in Python)
# This would be a syntax error:
# if x = 5:  # SyntaxError!

# Use comparison instead:
x = 5
if x == 5:
    print("x equals 5")

# Pitfall 2: Comparing with True/False explicitly
is_valid = True
# Don't do this:
if is_valid == True:
    print("Valid")

# Do this instead:
if is_valid:
    print("Valid")

# For False:
if not is_valid:
    print("Invalid")

# Pitfall 3: Using mutable default arguments in conditions
def process_items(items=None):
    if items is None:  # Correct way
        items = []
    # Process items...
    return len(items)

# Pitfall 4: Float comparison
price = 0.1 + 0.2
# Don't do this:
if price == 0.3:  # May fail due to floating point precision
    print("Price is 30 cents")

# Do this instead:
if abs(price - 0.3) < 1e-9:
    print("Price is approximately 30 cents")

print("\n" + "="*50)
print("BEST PRACTICES:")
print("="*50)
print("1. Use truthiness instead of explicit comparisons")
print("2. Prefer guard clauses over deep nesting")
print("3. Use 'is' for None comparisons")
print("4. Leverage any() and all() for multiple conditions")
print("5. Use chained comparisons: 0 < x < 100")
print("6. Consider match statements for complex branching (Python 3.10+)")
print("7. Use conditional expressions for simple cases")
print("8. Be careful with floating point comparisons")