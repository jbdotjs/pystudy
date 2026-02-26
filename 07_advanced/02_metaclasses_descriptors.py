#!/usr/bin/env python3
"""
Advanced Features: Metaclasses and Descriptors
==============================================

This file covers:
- Understanding metaclasses and class creation
- Creating custom metaclasses
- Descriptor protocol (__get__, __set__, __delete__)
- Property decorators and custom descriptors
- Validation descriptors
- Method descriptors and decorators
- Advanced OOP patterns
- When and when not to use these features
"""

import functools
import weakref
from typing import Any, Optional, Callable, Type

# ============================================================================
# UNDERSTANDING METACLASSES
# ============================================================================

print("UNDERSTANDING METACLASSES")
print("="*40)

def demonstrate_class_creation():
    """Show how classes are created and the role of metaclasses."""

    # Every class is an instance of its metaclass
    class MyClass:
        def __init__(self, value):
            self.value = value

    print(f"MyClass is an instance of: {type(MyClass)}")
    print(f"type is an instance of: {type(type)}")

    # type() can create classes dynamically
    def init_method(self, name):
        self.name = name

    def say_hello(self):
        return f"Hello, I'm {self.name}"

    # Create class using type()
    DynamicClass = type(
        'DynamicClass',           # Class name
        (object,),                # Base classes
        {                         # Class dictionary
            '__init__': init_method,
            'say_hello': say_hello,
            'class_variable': 'I am dynamic'
        }
    )

    # Use the dynamically created class
    obj = DynamicClass("Dynamic Object")
    print(f"Dynamic class: {obj.say_hello()}")
    print(f"Class variable: {DynamicClass.class_variable}")

demonstrate_class_creation()

# ============================================================================
# SIMPLE METACLASS EXAMPLE
# ============================================================================

print("\n\nSIMPLE METACLASS EXAMPLE")
print("="*40)

class DebugMeta(type):
    """Metaclass that adds debugging information to classes."""

    def __new__(mcs, name, bases, namespace, **kwargs):
        """Called when creating a new class."""
        print(f"Creating class '{name}' with bases {bases}")

        # Add debugging method to all classes
        def debug_info(self):
            return f"Instance of {self.__class__.__name__} at {id(self)}"

        namespace['debug_info'] = debug_info
        namespace['_created_by'] = 'DebugMeta'

        # Create the class
        cls = super().__new__(mcs, name, bases, namespace)
        print(f"Class '{name}' created successfully")
        return cls

    def __init__(cls, name, bases, namespace, **kwargs):
        """Called after class creation."""
        super().__init__(name, bases, namespace)
        print(f"Initialized class '{name}'")

# Using the metaclass
class Person(metaclass=DebugMeta):
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def introduce(self):
        return f"Hi, I'm {self.name}, {self.age} years old"

class Employee(Person):
    def __init__(self, name, age, job_title):
        super().__init__(name, age)
        self.job_title = job_title

# Test the metaclass
person = Person("Alice", 30)
print(f"Person debug: {person.debug_info()}")
print(f"Created by: {person._created_by}")

employee = Employee("Bob", 25, "Developer")
print(f"Employee debug: {employee.debug_info()}")

# ============================================================================
# SINGLETON METACLASS
# ============================================================================

print("\n\nSINGLETON METACLASS")
print("="*40)

class SingletonMeta(type):
    """Metaclass that implements the Singleton pattern."""

    _instances = {}

    def __call__(cls, *args, **kwargs):
        """Control instance creation."""
        if cls not in cls._instances:
            print(f"Creating first instance of {cls.__name__}")
            cls._instances[cls] = super().__call__(*args, **kwargs)
        else:
            print(f"Returning existing instance of {cls.__name__}")
        return cls._instances[cls]

class DatabaseConnection(metaclass=SingletonMeta):
    """Database connection using singleton pattern."""

    def __init__(self, connection_string="default"):
        if hasattr(self, 'initialized'):
            return
        self.connection_string = connection_string
        self.is_connected = False
        self.initialized = True
        print(f"Database connection initialized: {connection_string}")

    def connect(self):
        self.is_connected = True
        return f"Connected to {self.connection_string}"

# Test singleton behavior
db1 = DatabaseConnection("postgres://localhost")
db2 = DatabaseConnection("mysql://localhost")  # Same instance!

print(f"db1 is db2: {db1 is db2}")
print(f"Connection string: {db1.connection_string}")

# ============================================================================
# VALIDATION METACLASS
# ============================================================================

print("\n\nVALIDATION METACLASS")
print("="*40)

class ValidatedMeta(type):
    """Metaclass that adds validation to class attributes."""

    def __new__(mcs, name, bases, namespace, **kwargs):
        """Add validation to class creation."""

        # Find validation rules
        validators = {}
        for key, value in list(namespace.items()):
            if key.startswith('validate_'):
                field_name = key[9:]  # Remove 'validate_' prefix
                validators[field_name] = value
                del namespace[key]  # Remove from class namespace

        # Store validators
        namespace['_validators'] = validators

        # Override __setattr__ to use validators
        original_setattr = namespace.get('__setattr__', None)

        def validated_setattr(self, name, value):
            if name in self._validators:
                # Apply validation
                validator = self._validators[name]
                if not validator(value):
                    raise ValueError(f"Validation failed for {name}: {value}")

            if original_setattr:
                original_setattr(self, name, value)
            else:
                super(self.__class__, self).__setattr__(name, value)

        namespace['__setattr__'] = validated_setattr

        return super().__new__(mcs, name, bases, namespace)

class User(metaclass=ValidatedMeta):
    """User class with validation."""

    def __init__(self, name, email, age):
        self.name = name
        self.email = email
        self.age = age

    # Validation methods (will be processed by metaclass)
    @staticmethod
    def validate_name(value):
        return isinstance(value, str) and len(value) > 0

    @staticmethod
    def validate_email(value):
        return isinstance(value, str) and '@' in value

    @staticmethod
    def validate_age(value):
        return isinstance(value, int) and 0 <= value <= 150

# Test validation
try:
    user = User("Alice", "alice@example.com", 30)
    print(f"Valid user created: {user.name}")

    # This should work
    user.age = 25
    print(f"Age updated to: {user.age}")

    # This should fail
    user.age = -5
except ValueError as e:
    print(f"Validation error: {e}")

# ============================================================================
# DESCRIPTOR BASICS
# ============================================================================

print("\n\nDESCRIPTOR BASICS")
print("="*40)

class LoggedAttribute:
    """Descriptor that logs access to an attribute."""

    def __init__(self, name):
        self.name = name
        self.private_name = f'_{name}'

    def __get__(self, obj, objtype=None):
        """Called when attribute is accessed."""
        if obj is None:
            return self
        value = getattr(obj, self.private_name, None)
        print(f"Getting {self.name}: {value}")
        return value

    def __set__(self, obj, value):
        """Called when attribute is set."""
        print(f"Setting {self.name}: {value}")
        setattr(obj, self.private_name, value)

    def __delete__(self, obj):
        """Called when attribute is deleted."""
        print(f"Deleting {self.name}")
        delattr(obj, self.private_name)

class Product:
    """Product class using logged attributes."""

    name = LoggedAttribute('name')
    price = LoggedAttribute('price')

    def __init__(self, name, price):
        self.name = name
        self.price = price

# Test descriptor
print("Testing LoggedAttribute descriptor:")
product = Product("Laptop", 999.99)
print(f"Product name: {product.name}")
product.price = 899.99
print(f"Updated price: {product.price}")

# ============================================================================
# VALIDATION DESCRIPTORS
# ============================================================================

print("\n\nVALIDATION DESCRIPTORS")
print("="*40)

class ValidatedAttribute:
    """Descriptor with validation."""

    def __init__(self, validator, default=None):
        self.validator = validator
        self.default = default

    def __set_name__(self, owner, name):
        """Called when descriptor is assigned to class attribute."""
        self.name = name
        self.private_name = f'_{name}'

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.private_name, self.default)

    def __set__(self, obj, value):
        if not self.validator(value):
            raise ValueError(f"Invalid value for {self.name}: {value}")
        setattr(obj, self.private_name, value)

# Validation functions
def positive_number(value):
    return isinstance(value, (int, float)) and value > 0

def non_empty_string(value):
    return isinstance(value, str) and len(value.strip()) > 0

def valid_email(value):
    return isinstance(value, str) and '@' in value and '.' in value

class Customer:
    """Customer class with validated attributes."""

    name = ValidatedAttribute(non_empty_string)
    email = ValidatedAttribute(valid_email)
    balance = ValidatedAttribute(positive_number, default=0.0)

    def __init__(self, name, email, balance=0.0):
        self.name = name
        self.email = email
        self.balance = balance

    def __repr__(self):
        return f"Customer(name='{self.name}', email='{self.email}', balance={self.balance})"

# Test validation descriptors
print("Testing ValidatedAttribute descriptor:")
try:
    customer = Customer("John Doe", "john@example.com", 100.0)
    print(f"Valid customer: {customer}")

    # Valid update
    customer.balance = 150.0
    print(f"Updated balance: {customer.balance}")

    # Invalid update
    customer.balance = -50.0
except ValueError as e:
    print(f"Validation error: {e}")

# ============================================================================
# COMPUTED PROPERTIES
# ============================================================================

print("\n\nCOMPUTED PROPERTIES")
print("="*40)

class ComputedProperty:
    """Descriptor for computed properties with caching."""

    def __init__(self, func):
        self.func = func
        self.name = func.__name__
        self.cache_name = f'_cached_{self.name}'

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self

        # Check cache
        if hasattr(obj, self.cache_name):
            print(f"Returning cached {self.name}")
            return getattr(obj, self.cache_name)

        # Compute value
        print(f"Computing {self.name}")
        value = self.func(obj)
        setattr(obj, self.cache_name, value)
        return value

    def __set__(self, obj, value):
        raise AttributeError(f"Cannot set computed property {self.name}")

    def __delete__(self, obj):
        # Clear cache
        if hasattr(obj, self.cache_name):
            delattr(obj, self.cache_name)

class Rectangle:
    """Rectangle class with computed properties."""

    def __init__(self, width, height):
        self.width = width
        self.height = height

    @ComputedProperty
    def area(self):
        """Computed area property."""
        return self.width * self.height

    @ComputedProperty
    def perimeter(self):
        """Computed perimeter property."""
        return 2 * (self.width + self.height)

    @ComputedProperty
    def diagonal(self):
        """Computed diagonal property."""
        return (self.width ** 2 + self.height ** 2) ** 0.5

# Test computed properties
print("Testing ComputedProperty descriptor:")
rect = Rectangle(5, 3)

print(f"Area: {rect.area}")          # Computed
print(f"Area again: {rect.area}")    # Cached
print(f"Perimeter: {rect.perimeter}")

# Clear cache and recompute
del rect.area
print(f"Area after cache clear: {rect.area}")

# ============================================================================
# METHOD DESCRIPTORS
# ============================================================================

print("\n\nMETHOD DESCRIPTORS")
print("="*40)

class BoundMethod:
    """Custom method descriptor."""

    def __init__(self, func):
        self.func = func

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        # Return bound method
        return functools.partial(self.func, obj)

class LoggedMethod:
    """Method descriptor that logs method calls."""

    def __init__(self, func):
        self.func = func
        self.name = func.__name__

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self

        def logged_wrapper(*args, **kwargs):
            print(f"Calling {self.name} on {obj.__class__.__name__} instance")
            result = self.func(obj, *args, **kwargs)
            print(f"Method {self.name} returned: {result}")
            return result

        return logged_wrapper

class Calculator:
    """Calculator with logged methods."""

    def __init__(self, name="Calculator"):
        self.name = name

    @LoggedMethod
    def add(self, a, b):
        return a + b

    @LoggedMethod
    def multiply(self, a, b):
        return a * b

# Test method descriptors
print("Testing LoggedMethod descriptor:")
calc = Calculator("MyCalc")
result = calc.add(5, 3)
result = calc.multiply(4, 6)

# ============================================================================
# ADVANCED DESCRIPTOR PATTERNS
# ============================================================================

print("\n\nADVANCED DESCRIPTOR PATTERNS")
print("="*40)

class TypedProperty:
    """Descriptor that enforces type checking."""

    def __init__(self, expected_type, default=None):
        self.expected_type = expected_type
        self.default = default

    def __set_name__(self, owner, name):
        self.name = name
        self.private_name = f'_{name}'

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.private_name, self.default)

    def __set__(self, obj, value):
        if not isinstance(value, self.expected_type):
            raise TypeError(
                f"{self.name} must be of type {self.expected_type.__name__}, "
                f"got {type(value).__name__}"
            )
        setattr(obj, self.private_name, value)

class RangeProperty:
    """Descriptor that enforces value ranges."""

    def __init__(self, min_value=None, max_value=None, default=None):
        self.min_value = min_value
        self.max_value = max_value
        self.default = default

    def __set_name__(self, owner, name):
        self.name = name
        self.private_name = f'_{name}'

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return getattr(obj, self.private_name, self.default)

    def __set__(self, obj, value):
        if self.min_value is not None and value < self.min_value:
            raise ValueError(f"{self.name} must be >= {self.min_value}")
        if self.max_value is not None and value > self.max_value:
            raise ValueError(f"{self.name} must be <= {self.max_value}")
        setattr(obj, self.private_name, value)

class Person:
    """Person class with typed and ranged properties."""

    name = TypedProperty(str)
    age = RangeProperty(min_value=0, max_value=150, default=0)
    height = RangeProperty(min_value=0.0, max_value=3.0, default=1.7)

    def __init__(self, name, age=0, height=1.7):
        self.name = name
        self.age = age
        self.height = height

    def __repr__(self):
        return f"Person(name='{self.name}', age={self.age}, height={self.height})"

# Test advanced descriptors
print("Testing TypedProperty and RangeProperty:")
try:
    person = Person("Alice", 30, 1.65)
    print(f"Valid person: {person}")

    # Valid updates
    person.age = 31
    person.height = 1.70

    # Invalid type
    person.name = 123
except (TypeError, ValueError) as e:
    print(f"Error: {e}")

try:
    # Invalid range
    person2 = Person("Bob", 200)  # Age too high
except ValueError as e:
    print(f"Range error: {e}")

# ============================================================================
# WEAK REFERENCE DESCRIPTORS
# ============================================================================

print("\n\nWEAK REFERENCE DESCRIPTORS")
print("="*40)

class WeakProperty:
    """Descriptor using weak references to avoid circular references."""

    def __init__(self, default=None):
        self.default = default
        self.data = weakref.WeakKeyDictionary()

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        return self.data.get(obj, self.default)

    def __set__(self, obj, value):
        self.data[obj] = value

    def __delete__(self, obj):
        if obj in self.data:
            del self.data[obj]

class Node:
    """Tree node using weak references for parent relationship."""

    parent = WeakProperty()

    def __init__(self, value, parent=None):
        self.value = value
        self.children = []
        if parent:
            self.parent = parent
            parent.children.append(self)

    def __repr__(self):
        parent_value = self.parent.value if self.parent else None
        return f"Node({self.value}, parent={parent_value})"

# Test weak reference descriptors
print("Testing WeakProperty descriptor:")
root = Node("root")
child1 = Node("child1", root)
child2 = Node("child2", root)

print(f"Root: {root}")
print(f"Child1: {child1}")
print(f"Child2: {child2}")

# Verify weak references work
print(f"Root has {len(root.children)} children")

# ============================================================================
# WHEN TO USE METACLASSES AND DESCRIPTORS
# ============================================================================

print("\n\nWHEN TO USE METACLASSES AND DESCRIPTORS")
print("="*40)

print("METACLASSES:")
print("✓ Good for:")
print("  - Framework development (ORM, web frameworks)")
print("  - Code generation and class modification")
print("  - Enforcing coding standards across classes")
print("  - Singleton and factory patterns")
print("  - API creation and DSL development")

print("\n✗ Avoid for:")
print("  - Simple inheritance can solve the problem")
print("  - Adding methods that could be functions")
print("  - One-off customizations")
print("  - When decorators would work")

print("\nDESCRIPTORS:")
print("✓ Good for:")
print("  - Attribute validation and type checking")
print("  - Computed properties with caching")
print("  - Logging and debugging attribute access")
print("  - Implementing properties across multiple classes")
print("  - Resource management")

print("\n✗ Avoid for:")
print("  - Simple getter/setter methods")
print("  - One-time attribute customization")
print("  - When @property decorator is sufficient")

# Example of simpler alternatives
print("\nSimpler alternatives:")

# Instead of metaclass for singleton, use decorator:
def singleton(cls):
    instances = {}
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    return get_instance

@singleton
class SimpleDatabase:
    def __init__(self, name="default"):
        self.name = name

# Instead of descriptor for simple validation, use property:
class SimpleProduct:
    def __init__(self, price):
        self._price = price

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value

print("\n" + "="*50)
print("METACLASS AND DESCRIPTOR BEST PRACTICES:")
print("="*50)
print("1. Use metaclasses sparingly - they're powerful but complex")
print("2. Consider simpler alternatives first (decorators, inheritance)")
print("3. Use descriptors for reusable attribute behavior")
print("4. Implement __set_name__ in descriptors when needed")
print("5. Handle edge cases (obj=None in __get__)")
print("6. Use weak references when appropriate to avoid memory leaks")
print("7. Document metaclasses and descriptors thoroughly")
print("8. Test both success and failure scenarios")
print("9. Consider using typing for better IDE support")
print("10. Remember: 'Explicit is better than implicit'")