#!/usr/bin/env python3
"""
Modules and Imports: Code Organization
=====================================

This file covers:
- Creating and importing modules
- Different import styles and their implications
- Package structure and __init__.py
- Module search path and sys.path
- Circular import problems and solutions
- Best practices for code organization
- Virtual environments and package management
"""

import sys
import os
from pathlib import Path
import importlib
import tempfile

# ============================================================================
# MODULE BASICS
# ============================================================================

print("MODULE BASICS")
print("="*40)

# Create a temporary directory for our module examples
temp_dir = tempfile.mkdtemp()
print(f"Working in temporary directory: {temp_dir}")

# Add our temp directory to Python path so we can import from it
if temp_dir not in sys.path:
    sys.path.insert(0, temp_dir)

# Create a simple module
math_utils_content = '''
"""
math_utils.py - A sample module demonstrating module concepts
"""

# Module-level variables
PI = 3.14159
VERSION = "1.0"

# Module-level functions
def add(a, b):
    """Add two numbers."""
    return a + b

def multiply(a, b):
    """Multiply two numbers."""
    return a * b

def factorial(n):
    """Calculate factorial."""
    if n <= 1:
        return 1
    return n * factorial(n - 1)

# Module-level class
class Calculator:
    """Simple calculator class."""

    def __init__(self):
        self.last_result = 0

    def calculate(self, a, b, operation):
        """Perform calculation."""
        if operation == '+':
            self.last_result = add(a, b)
        elif operation == '*':
            self.last_result = multiply(a, b)
        return self.last_result

# Code that runs when module is imported
print(f"math_utils module loaded (version {VERSION})")

# Code that runs only when module is executed directly
if __name__ == "__main__":
    print("math_utils.py is being run directly")
    print(f"Testing functions:")
    print(f"  add(2, 3) = {add(2, 3)}")
    print(f"  multiply(4, 5) = {multiply(4, 5)}")
    print(f"  factorial(5) = {factorial(5)}")
else:
    print("math_utils.py is being imported")
'''

# Write the module to file
math_utils_path = os.path.join(temp_dir, "math_utils.py")
with open(math_utils_path, 'w') as f:
    f.write(math_utils_content)

print(f"Created module: {math_utils_path}")

# ============================================================================
# DIFFERENT IMPORT STYLES
# ============================================================================

print("\n\nDIFFERENT IMPORT STYLES")
print("="*40)

# Style 1: Import entire module
import math_utils
print(f"Style 1 - import math_utils:")
print(f"  math_utils.add(2, 3) = {math_utils.add(2, 3)}")
print(f"  math_utils.PI = {math_utils.PI}")

# Style 2: Import specific functions/variables
from math_utils import add, multiply, PI
print(f"\nStyle 2 - from math_utils import add, multiply, PI:")
print(f"  add(4, 5) = {add(4, 5)}")
print(f"  multiply(3, 7) = {multiply(3, 7)}")
print(f"  PI = {PI}")

# Style 3: Import with alias
import math_utils as mu
print(f"\nStyle 3 - import math_utils as mu:")
print(f"  mu.factorial(4) = {mu.factorial(4)}")

# Style 4: Import specific items with alias
from math_utils import Calculator as Calc
print(f"\nStyle 4 - from math_utils import Calculator as Calc:")
calc = Calc()
result = calc.calculate(10, 5, '+')
print(f"  Calc().calculate(10, 5, '+') = {result}")

# Style 5: Import all (generally not recommended)
# from math_utils import *  # Imports everything
print(f"\nStyle 5 - from math_utils import * (not recommended):")
print("  This imports all public names into current namespace")
print("  Can cause namespace pollution and name conflicts")

# ============================================================================
# PACKAGE STRUCTURE
# ============================================================================

print("\n\nPACKAGE STRUCTURE")
print("="*40)

def create_package_example():
    """Create a sample package structure."""

    # Create package directory
    package_dir = os.path.join(temp_dir, "mypackage")
    os.makedirs(package_dir, exist_ok=True)

    # Create __init__.py (makes it a package)
    init_content = '''
"""
mypackage - A sample Python package
"""

# Package version
__version__ = "1.0.0"

# Import commonly used items to package level
from .calculator import Calculator
from .utilities import format_number, is_even

# Package-level variables
PACKAGE_NAME = "mypackage"

print(f"Initialized {PACKAGE_NAME} v{__version__}")
'''

    with open(os.path.join(package_dir, "__init__.py"), 'w') as f:
        f.write(init_content)

    # Create calculator submodule
    calculator_content = '''
"""
calculator.py - Calculator functionality
"""

class Calculator:
    """Advanced calculator class."""

    def __init__(self):
        self.history = []

    def add(self, a, b):
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result

    def get_history(self):
        return self.history.copy()
'''

    with open(os.path.join(package_dir, "calculator.py"), 'w') as f:
        f.write(calculator_content)

    # Create utilities submodule
    utilities_content = '''
"""
utilities.py - Utility functions
"""

def format_number(number, decimals=2):
    """Format number with specified decimal places."""
    return f"{number:.{decimals}f}"

def is_even(number):
    """Check if number is even."""
    return number % 2 == 0

def is_prime(n):
    """Check if number is prime."""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True
'''

    with open(os.path.join(package_dir, "utilities.py"), 'w') as f:
        f.write(utilities_content)

    # Create subpackage
    subpackage_dir = os.path.join(package_dir, "advanced")
    os.makedirs(subpackage_dir, exist_ok=True)

    with open(os.path.join(subpackage_dir, "__init__.py"), 'w') as f:
        f.write('"""Advanced functionality subpackage."""\n')

    stats_content = '''
"""
stats.py - Statistical functions
"""

def mean(numbers):
    """Calculate arithmetic mean."""
    return sum(numbers) / len(numbers) if numbers else 0

def median(numbers):
    """Calculate median."""
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    if n % 2 == 0:
        return (sorted_nums[n//2 - 1] + sorted_nums[n//2]) / 2
    return sorted_nums[n//2]
'''

    with open(os.path.join(subpackage_dir, "stats.py"), 'w') as f:
        f.write(stats_content)

    print(f"Created package structure:")
    print(f"  mypackage/")
    print(f"    __init__.py")
    print(f"    calculator.py")
    print(f"    utilities.py")
    print(f"    advanced/")
    print(f"      __init__.py")
    print(f"      stats.py")

create_package_example()

# Import from our created package
print(f"\nTesting package imports:")

# Import from package
import mypackage
print(f"Package version: {mypackage.__version__}")

# Import specific items that were exposed in __init__.py
from mypackage import Calculator, format_number, is_even

calc = Calculator()
result = calc.add(10, 5)
print(f"Calculator result: {result}")
print(f"History: {calc.get_history()}")
print(f"Format 3.14159: {format_number(3.14159, 3)}")
print(f"Is 42 even? {is_even(42)}")

# Import from subpackage
from mypackage.advanced import stats
numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
print(f"Mean of {numbers}: {stats.mean(numbers)}")
print(f"Median of {numbers}: {stats.median(numbers)}")

# Alternative import style for subpackages
from mypackage.advanced.stats import median
print(f"Direct median import: {median([1, 3, 5, 7])}")

# ============================================================================
# MODULE INTROSPECTION
# ============================================================================

print("\n\nMODULE INTROSPECTION")
print("="*40)

def explore_module(module):
    """Explore module contents."""
    print(f"Exploring module: {module.__name__}")

    # Module attributes
    if hasattr(module, '__version__'):
        print(f"  Version: {module.__version__}")
    if hasattr(module, '__doc__'):
        print(f"  Docstring: {module.__doc__[:50]}...")

    # List all attributes
    print(f"  Public attributes:")
    for attr_name in dir(module):
        if not attr_name.startswith('_'):
            attr = getattr(module, attr_name)
            attr_type = type(attr).__name__
            print(f"    {attr_name}: {attr_type}")

# Explore our custom module
explore_module(math_utils)

# Standard library module exploration
import datetime
print(f"\nExploring standard library module:")
explore_module(datetime)

# ============================================================================
# DYNAMIC IMPORTS
# ============================================================================

print("\n\nDYNAMIC IMPORTS")
print("="*40)

def dynamic_import_demo():
    """Demonstrate dynamic module importing."""

    # Import module by name
    module_name = "math_utils"
    try:
        module = importlib.import_module(module_name)
        print(f"Dynamically imported: {module.__name__}")

        # Get function by name
        func_name = "add"
        if hasattr(module, func_name):
            func = getattr(module, func_name)
            result = func(3, 4)
            print(f"  Dynamic function call: {func_name}(3, 4) = {result}")

    except ImportError as e:
        print(f"Failed to import {module_name}: {e}")

    # Reload module (useful during development)
    try:
        importlib.reload(math_utils)
        print("Module reloaded successfully")
    except Exception as e:
        print(f"Failed to reload module: {e}")

dynamic_import_demo()

# ============================================================================
# COMMON IMPORT PATTERNS AND PITFALLS
# ============================================================================

print("\n\nCOMMON PATTERNS AND PITFALLS")
print("="*40)

# Pattern 1: Conditional imports
def conditional_import_example():
    """Demonstrate conditional imports."""
    try:
        import requests  # External library
        print("requests library is available")
        HAS_REQUESTS = True
    except ImportError:
        print("requests library not available")
        HAS_REQUESTS = False

    # Use different implementations based on availability
    if HAS_REQUESTS:
        def fetch_data(url):
            # return requests.get(url)
            return "Would use requests library"
    else:
        def fetch_data(url):
            import urllib.request
            return urllib.request.urlopen(url)

    return fetch_data

# Pattern 2: Lazy imports
class DataProcessor:
    """Example of lazy importing for optional dependencies."""

    def __init__(self):
        self._pandas = None
        self._numpy = None

    @property
    def pandas(self):
        """Lazy import pandas."""
        if self._pandas is None:
            try:
                import pandas as pd
                self._pandas = pd
            except ImportError:
                raise ImportError("pandas is required for this functionality")
        return self._pandas

    def process_csv(self, filename):
        """Process CSV using pandas (lazy import)."""
        pd = self.pandas  # This will trigger import
        # df = pd.read_csv(filename)
        return f"Would process {filename} with pandas"

# Common pitfalls demonstration
print("Common import pitfalls:")

# Pitfall 1: Circular imports
print("1. Circular imports:")
print("   - module_a imports module_b")
print("   - module_b imports module_a")
print("   Solution: Use local imports or restructure code")

# Pitfall 2: Import * pollution
print("2. Import * namespace pollution:")
print("   - from module import * brings all names")
print("   - Can overwrite existing names")
print("   - Makes code harder to debug")

# Pitfall 3: Modifying sys.path carelessly
print("3. sys.path modification:")
print(f"   Current sys.path has {len(sys.path)} entries")
print("   Be careful when modifying - prefer proper package installation")

conditional_import_example()

# ============================================================================
# MODULE SEARCH PATH
# ============================================================================

print("\n\nMODULE SEARCH PATH")
print("="*40)

def explore_import_system():
    """Explore Python's import system."""

    print("Python searches for modules in this order:")
    for i, path in enumerate(sys.path, 1):
        print(f"  {i}. {path}")

    # Show where standard modules are located
    import os
    print(f"\nStandard library location examples:")
    print(f"  os module: {os.__file__}")

    import json
    print(f"  json module: {json.__file__}")

    # Show built-in modules
    print(f"\nBuilt-in modules (partial list):")
    builtin_modules = [name for name in sys.builtin_module_names[:10]]
    print(f"  {builtin_modules}")

explore_import_system()

# ============================================================================
# BEST PRACTICES FOR MODULE ORGANIZATION
# ============================================================================

print("\n\nBEST PRACTICES FOR MODULE ORGANIZATION")
print("="*40)

# Create example of well-organized package
def create_well_organized_package():
    """Create example of well-organized package structure."""

    # Create main package
    app_dir = os.path.join(temp_dir, "webapp")
    os.makedirs(app_dir, exist_ok=True)

    # Package structure
    structure = {
        "__init__.py": '''
"""
webapp - A well-organized web application package
"""

__version__ = "1.0.0"
__author__ = "Your Name"

# Import main classes for easy access
from .core.app import Application
from .utils.helpers import format_response
from .config import settings

# Package-level constants
DEFAULT_PORT = 8000
''',
        "config.py": '''
"""
Configuration management
"""

import os

class Settings:
    """Application settings."""

    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    HOST = os.getenv("HOST", "localhost")
    PORT = int(os.getenv("PORT", "8000"))
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///app.db")

settings = Settings()
''',
        "core/__init__.py": '"""Core application logic."""',
        "core/app.py": '''
"""
Main application class
"""

from ..config import settings
from ..utils.helpers import format_response

class Application:
    """Main application class."""

    def __init__(self):
        self.host = settings.HOST
        self.port = settings.PORT

    def run(self):
        return f"Running on {self.host}:{self.port}"
''',
        "utils/__init__.py": '"""Utility functions."""',
        "utils/helpers.py": '''
"""
Helper functions
"""

def format_response(data, status_code=200):
    """Format API response."""
    return {
        "status": status_code,
        "data": data
    }

def validate_input(data, required_fields):
    """Validate input data."""
    missing = [field for field in required_fields if field not in data]
    if missing:
        raise ValueError(f"Missing required fields: {missing}")
    return True
'''
    }

    # Create all files
    for filepath, content in structure.items():
        full_path = os.path.join(app_dir, filepath)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'w') as f:
            f.write(content)

    print("Created well-organized package structure:")
    for filepath in structure.keys():
        print(f"  webapp/{filepath}")

create_well_organized_package()

# Import from our well-organized package
try:
    import webapp
    print(f"\nTesting well-organized package:")
    print(f"  Version: {webapp.__version__}")

    app = webapp.Application()
    print(f"  App: {app.run()}")

    response = webapp.format_response({"message": "Hello"})
    print(f"  Response: {response}")

except ImportError as e:
    print(f"Import error: {e}")

# ============================================================================
# AVOIDING COMMON IMPORT PROBLEMS
# ============================================================================

print("\n\nAVOIDING COMMON IMPORT PROBLEMS")
print("="*40)

# Problem 1: Circular imports
print("Circular import solutions:")

# Create two modules that would have circular imports
module_a_content = '''
"""Module A - demonstrates circular import solution"""

# Instead of importing B at module level, import locally
def function_a():
    from . import module_b  # Local import
    return f"A calls B: {module_b.function_b()}"

def helper_a():
    return "Helper from A"
'''

module_b_content = '''
"""Module B - demonstrates circular import solution"""

def function_b():
    from . import module_a  # Local import
    return f"B calls A: {module_a.helper_a()}"

def helper_b():
    return "Helper from B"
'''

# Create a package to test circular imports
circular_test_dir = os.path.join(temp_dir, "circular_test")
os.makedirs(circular_test_dir, exist_ok=True)

with open(os.path.join(circular_test_dir, "__init__.py"), 'w') as f:
    f.write("")

with open(os.path.join(circular_test_dir, "module_a.py"), 'w') as f:
    f.write(module_a_content)

with open(os.path.join(circular_test_dir, "module_b.py"), 'w') as f:
    f.write(module_b_content)

print("  ✓ Created modules with local imports to avoid circular dependency")

# Problem 2: Import order matters
print("\nImport order best practices:")
print("  1. Standard library imports")
print("  2. Third-party library imports")
print("  3. Local application imports")
print("  4. Separate groups with blank lines")

example_imports = '''
# Standard library
import os
import sys
import json
from pathlib import Path

# Third-party
import requests
import pandas as pd

# Local application
from myapp.core import Application
from myapp.utils import helpers
'''

print("Example proper import order:")
print(example_imports)

# ============================================================================
# CLEANUP
# ============================================================================

print("\nCLEANUP")
print("="*40)

# Remove our temp directory from sys.path
if temp_dir in sys.path:
    sys.path.remove(temp_dir)

# Clean up temporary files
try:
    import shutil
    shutil.rmtree(temp_dir)
    print(f"Cleaned up temporary directory: {temp_dir}")
except Exception as e:
    print(f"Error cleaning up: {e}")

print("\n" + "="*50)
print("MODULE AND IMPORT BEST PRACTICES:")
print("="*50)
print("1. Use descriptive module names (lowercase with underscores)")
print("2. Include __init__.py in packages")
print("3. Use relative imports within packages")
print("4. Import specific items rather than entire modules when possible")
print("5. Avoid 'import *' except in special cases")
print("6. Group imports: stdlib, third-party, local")
print("7. Use local imports to avoid circular dependencies")
print("8. Document your modules with docstrings")
print("9. Keep modules focused on a single responsibility")
print("10. Consider using __all__ to control what gets exported")