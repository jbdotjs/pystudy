#!/usr/bin/env python3
"""
Object-Oriented Programming: Classes and Objects
===============================================

This file covers:
- Class definition and instantiation
- Instance and class attributes
- Methods (instance, class, static)
- Constructor (__init__) and other special methods
- Inheritance and method overriding
- Polymorphism
- Encapsulation and property decorators
- Common OOP patterns and pitfalls
"""

# ============================================================================
# BASIC CLASS DEFINITION
# ============================================================================

print("BASIC CLASS DEFINITION")
print("="*40)

class Dog:
    """A simple Dog class."""

    # Class attribute (shared by all instances)
    species = "Canis familiaris"

    def __init__(self, name, age):
        """Constructor method."""
        # Instance attributes (unique to each instance)
        self.name = name
        self.age = age

    def bark(self):
        """Instance method."""
        return f"{self.name} says Woof!"

    def get_info(self):
        """Get dog information."""
        return f"{self.name} is {self.age} years old"

# Creating instances
dog1 = Dog("Buddy", 3)
dog2 = Dog("Lucy", 5)

print(f"Dog 1: {dog1.get_info()}")
print(f"Dog 2: {dog2.get_info()}")
print(f"Dog 1 bark: {dog1.bark()}")
print(f"Species (class attribute): {Dog.species}")

# ============================================================================
# DIFFERENT TYPES OF METHODS
# ============================================================================

print("\n\nDIFFERENT TYPES OF METHODS")
print("="*40)

class MathUtils:
    """Class demonstrating different method types."""

    class_variable = "I'm a class variable"

    def __init__(self, value):
        self.value = value

    def instance_method(self):
        """Instance method - can access instance and class attributes."""
        return f"Instance method called with value: {self.value}"

    @classmethod
    def class_method(cls):
        """Class method - can access class attributes, not instance attributes."""
        return f"Class method called. Class variable: {cls.class_variable}"

    @staticmethod
    def static_method(x, y):
        """Static method - independent of class and instance."""
        return f"Static method: {x} + {y} = {x + y}"

    @classmethod
    def create_with_default(cls):
        """Factory method using class method."""
        return cls(0)  # Create instance with default value

# Usage examples
math_obj = MathUtils(42)
print(f"Instance method: {math_obj.instance_method()}")
print(f"Class method: {MathUtils.class_method()}")
print(f"Static method: {MathUtils.static_method(10, 20)}")

# Factory method
default_obj = MathUtils.create_with_default()
print(f"Factory created object: {default_obj.value}")

# ============================================================================
# SPECIAL METHODS (MAGIC METHODS)
# ============================================================================

print("\n\nSPECIAL METHODS")
print("="*40)

class Book:
    """Book class with special methods."""

    def __init__(self, title, author, pages):
        self.title = title
        self.author = author
        self.pages = pages

    def __str__(self):
        """String representation for users."""
        return f"'{self.title}' by {self.author}"

    def __repr__(self):
        """String representation for developers."""
        return f"Book('{self.title}', '{self.author}', {self.pages})"

    def __len__(self):
        """Length of the book (number of pages)."""
        return self.pages

    def __eq__(self, other):
        """Equality comparison."""
        if isinstance(other, Book):
            return (self.title == other.title and
                    self.author == other.author)
        return False

    def __lt__(self, other):
        """Less than comparison (for sorting)."""
        if isinstance(other, Book):
            return self.pages < other.pages
        return NotImplemented

    def __add__(self, other):
        """Addition - combine page counts."""
        if isinstance(other, Book):
            return self.pages + other.pages
        return NotImplemented

book1 = Book("1984", "George Orwell", 328)
book2 = Book("Animal Farm", "George Orwell", 112)
book3 = Book("1984", "George Orwell", 328)

print(f"str(book1): {str(book1)}")
print(f"repr(book1): {repr(book1)}")
print(f"len(book1): {len(book1)}")
print(f"book1 == book2: {book1 == book2}")
print(f"book1 == book3: {book1 == book3}")
print(f"book1 < book2: {book1 < book2}")
print(f"book1 + book2: {book1 + book2} pages")

# ============================================================================
# INHERITANCE
# ============================================================================

print("\n\nINHERITANCE")
print("="*40)

class Animal:
    """Base class for all animals."""

    def __init__(self, name, species):
        self.name = name
        self.species = species
        self.is_alive = True

    def make_sound(self):
        """Generic sound method (to be overridden)."""
        return "Some generic animal sound"

    def eat(self, food):
        """Common behavior for all animals."""
        return f"{self.name} is eating {food}"

    def sleep(self):
        """Common behavior for all animals."""
        return f"{self.name} is sleeping"

class Dog(Animal):
    """Dog class inheriting from Animal."""

    def __init__(self, name, breed):
        super().__init__(name, "Canis familiaris")  # Call parent constructor
        self.breed = breed
        self.is_trained = False

    def make_sound(self):
        """Override parent method."""
        return f"{self.name} barks: Woof! Woof!"

    def fetch(self, item):
        """Dog-specific behavior."""
        return f"{self.name} fetches the {item}"

    def train(self):
        """Dog-specific behavior."""
        self.is_trained = True
        return f"{self.name} has been trained!"

class Cat(Animal):
    """Cat class inheriting from Animal."""

    def __init__(self, name, indoor=True):
        super().__init__(name, "Felis catus")
        self.indoor = indoor
        self.lives_left = 9

    def make_sound(self):
        """Override parent method."""
        return f"{self.name} meows: Meow!"

    def climb(self, object_name):
        """Cat-specific behavior."""
        return f"{self.name} climbs the {object_name}"

# Using inheritance
dog = Dog("Rex", "German Shepherd")
cat = Cat("Whiskers", indoor=True)

print(f"Dog info: {dog.name}, {dog.species}, {dog.breed}")
print(f"Cat info: {cat.name}, {cat.species}, Indoor: {cat.indoor}")

print(f"Dog sound: {dog.make_sound()}")
print(f"Cat sound: {cat.make_sound()}")

print(f"Dog eating: {dog.eat('dog food')}")
print(f"Cat eating: {cat.eat('fish')}")

print(f"Dog fetch: {dog.fetch('ball')}")
print(f"Cat climb: {cat.climb('tree')}")

# ============================================================================
# MULTIPLE INHERITANCE
# ============================================================================

print("\n\nMULTIPLE INHERITANCE")
print("="*40)

class Walker:
    """Mixin for walking behavior."""

    def walk(self):
        return f"{self.name} is walking"

class Swimmer:
    """Mixin for swimming behavior."""

    def swim(self):
        return f"{self.name} is swimming"

class Flyer:
    """Mixin for flying behavior."""

    def fly(self):
        return f"{self.name} is flying"

class Duck(Animal, Walker, Swimmer, Flyer):
    """Duck class with multiple inheritance."""

    def __init__(self, name):
        super().__init__(name, "Anas platyrhynchos")

    def make_sound(self):
        return f"{self.name} quacks: Quack!"

class Penguin(Animal, Walker, Swimmer):
    """Penguin class - walks and swims but doesn't fly."""

    def __init__(self, name):
        super().__init__(name, "Spheniscidae")

    def make_sound(self):
        return f"{self.name} makes penguin sounds"

duck = Duck("Donald")
penguin = Penguin("Pingu")

print(f"Duck: {duck.walk()}, {duck.swim()}, {duck.fly()}")
print(f"Penguin: {penguin.walk()}, {penguin.swim()}")
# print(f"Penguin fly: {penguin.fly()}")  # This would cause AttributeError

# Method Resolution Order (MRO)
print(f"Duck MRO: {Duck.__mro__}")

# ============================================================================
# ENCAPSULATION AND PROPERTIES
# ============================================================================

print("\n\nENCAPSULATION AND PROPERTIES")
print("="*40)

class BankAccount:
    """Bank account demonstrating encapsulation."""

    def __init__(self, account_number, initial_balance=0):
        self.account_number = account_number
        self._balance = initial_balance  # Protected attribute
        self.__transactions = []         # Private attribute

    @property
    def balance(self):
        """Getter for balance."""
        return self._balance

    @balance.setter
    def balance(self, amount):
        """Setter for balance with validation."""
        if amount < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = amount

    def deposit(self, amount):
        """Deposit money."""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount
        self.__transactions.append(f"Deposited ${amount}")
        return f"Deposited ${amount}. New balance: ${self._balance}"

    def withdraw(self, amount):
        """Withdraw money."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        self._balance -= amount
        self.__transactions.append(f"Withdrew ${amount}")
        return f"Withdrew ${amount}. New balance: ${self._balance}"

    def get_transaction_history(self):
        """Get transaction history (controlled access to private data)."""
        return self.__transactions.copy()  # Return copy to prevent modification

    def __str__(self):
        return f"Account {self.account_number}: ${self._balance}"

# Using the bank account
account = BankAccount("12345", 1000)
print(f"Initial: {account}")
print(account.deposit(500))
print(account.withdraw(200))

print(f"Balance via property: ${account.balance}")
print(f"Transactions: {account.get_transaction_history()}")

# Try to access private attributes (name mangling)
print(f"Private attribute access: {account._BankAccount__transactions}")

# ============================================================================
# POLYMORPHISM
# ============================================================================

print("\n\nPOLYMORPHISM")
print("="*40)

class Shape:
    """Base shape class."""

    def __init__(self, name):
        self.name = name

    def area(self):
        """Calculate area (to be overridden)."""
        raise NotImplementedError("Subclasses must implement area method")

    def perimeter(self):
        """Calculate perimeter (to be overridden)."""
        raise NotImplementedError("Subclasses must implement perimeter method")

class Rectangle(Shape):
    """Rectangle shape."""

    def __init__(self, width, height):
        super().__init__("Rectangle")
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)

class Circle(Shape):
    """Circle shape."""

    def __init__(self, radius):
        super().__init__("Circle")
        self.radius = radius

    def area(self):
        return 3.14159 * self.radius ** 2

    def perimeter(self):
        return 2 * 3.14159 * self.radius

# Polymorphism in action
shapes = [
    Rectangle(5, 4),
    Circle(3),
    Rectangle(2, 8)
]

print("Shape calculations:")
for shape in shapes:
    print(f"{shape.name}: Area = {shape.area():.2f}, Perimeter = {shape.perimeter():.2f}")

# Duck typing example
class Duck:
    def speak(self):
        return "Quack!"

class Dog:
    def speak(self):
        return "Woof!"

class Person:
    def speak(self):
        return "Hello!"

def make_it_speak(thing):
    """If it has a speak method, it can speak (duck typing)."""
    return thing.speak()

speakers = [Duck(), Dog(), Person()]
print("\nDuck typing:")
for speaker in speakers:
    print(f"{speaker.__class__.__name__}: {make_it_speak(speaker)}")

# ============================================================================
# CLASS COMPOSITION
# ============================================================================

print("\n\nCLASS COMPOSITION")
print("="*40)

class Engine:
    """Engine class for composition example."""

    def __init__(self, horsepower, fuel_type):
        self.horsepower = horsepower
        self.fuel_type = fuel_type
        self.is_running = False

    def start(self):
        self.is_running = True
        return f"Engine started! {self.horsepower}HP {self.fuel_type} engine running."

    def stop(self):
        self.is_running = False
        return "Engine stopped."

class Car:
    """Car class using composition."""

    def __init__(self, make, model, engine):
        self.make = make
        self.model = model
        self.engine = engine  # Composition: Car HAS AN engine
        self.speed = 0

    def start_car(self):
        return self.engine.start()

    def stop_car(self):
        self.speed = 0
        return self.engine.stop()

    def accelerate(self, amount):
        if self.engine.is_running:
            self.speed += amount
            return f"Accelerating... Current speed: {self.speed} mph"
        else:
            return "Cannot accelerate. Engine is not running."

# Using composition
v8_engine = Engine(400, "gasoline")
sports_car = Car("Ferrari", "488", v8_engine)

print(f"Car: {sports_car.make} {sports_car.model}")
print(sports_car.start_car())
print(sports_car.accelerate(30))
print(sports_car.accelerate(20))
print(sports_car.stop_car())

# ============================================================================
# DESIGN PATTERNS
# ============================================================================

print("\n\nDESIGN PATTERNS")
print("="*40)

# Singleton pattern
class DatabaseConnection:
    """Singleton database connection."""

    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.connection_string = "database://localhost:5432"
            self.is_connected = False
            DatabaseConnection._initialized = True

    def connect(self):
        self.is_connected = True
        return "Connected to database"

# Test singleton
db1 = DatabaseConnection()
db2 = DatabaseConnection()

print(f"Same instance? {db1 is db2}")
print(f"DB1 connection: {db1.connect()}")
print(f"DB2 connected: {db2.is_connected}")

# Observer pattern (simplified)
class Subject:
    """Subject in observer pattern."""

    def __init__(self):
        self._observers = []
        self._state = None

    def attach(self, observer):
        self._observers.append(observer)

    def detach(self, observer):
        self._observers.remove(observer)

    def notify(self):
        for observer in self._observers:
            observer.update(self._state)

    def set_state(self, state):
        self._state = state
        self.notify()

class Observer:
    """Observer in observer pattern."""

    def __init__(self, name):
        self.name = name

    def update(self, state):
        print(f"Observer {self.name} received update: {state}")

# Using observer pattern
subject = Subject()
observer1 = Observer("Observer1")
observer2 = Observer("Observer2")

subject.attach(observer1)
subject.attach(observer2)

subject.set_state("Important News!")

# ============================================================================
# COMMON PITFALLS
# ============================================================================

print("\n\nCOMMON PITFALLS")
print("="*40)

# Pitfall 1: Mutable class attributes
class BadStudent:
    grades = []  # This is shared among ALL instances!

    def __init__(self, name):
        self.name = name

    def add_grade(self, grade):
        self.grades.append(grade)

# This causes problems
student1 = BadStudent("Alice")
student2 = BadStudent("Bob")

student1.add_grade(90)
student2.add_grade(85)

print(f"Student1 grades: {student1.grades}")  # Both students have both grades!
print(f"Student2 grades: {student2.grades}")

# Correct way
class GoodStudent:
    def __init__(self, name):
        self.name = name
        self.grades = []  # Instance attribute

    def add_grade(self, grade):
        self.grades.append(grade)

student3 = GoodStudent("Charlie")
student4 = GoodStudent("Diana")

student3.add_grade(95)
student4.add_grade(88)

print(f"Student3 grades: {student3.grades}")
print(f"Student4 grades: {student4.grades}")

print("\n" + "="*50)
print("OOP BEST PRACTICES:")
print("="*50)
print("1. Use meaningful class and method names")
print("2. Keep classes focused (single responsibility principle)")
print("3. Favor composition over inheritance when possible")
print("4. Use properties for controlled attribute access")
print("5. Implement __str__ and __repr__ for better debugging")
print("6. Be careful with mutable class attributes")
print("7. Use super() in inheritance hierarchies")
print("8. Follow the principle of least privilege (encapsulation)")
print("9. Consider using abstract base classes for contracts")
print("10. Document your classes and methods thoroughly")