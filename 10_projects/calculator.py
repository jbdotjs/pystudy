#!/usr/bin/env python3
"""
Project: Advanced Calculator
============================

A comprehensive calculator that demonstrates:
- Basic arithmetic operations
- Advanced mathematical functions
- Error handling
- User input validation
- Command-line interface
- Expression parsing and evaluation
- Memory functions
- History tracking
"""

import math
import re
import operator
from typing import Union, List, Dict, Any
from collections import deque


class CalculatorError(Exception):
    """Custom exception for calculator errors."""
    pass


class Calculator:
    """Advanced calculator with memory and history."""

    def __init__(self):
        self.memory = 0
        self.history: deque = deque(maxlen=10)  # Keep last 10 calculations
        self.variables: Dict[str, float] = {}

        # Define supported operations
        self.operations = {
            '+': operator.add,
            '-': operator.sub,
            '*': operator.mul,
            '/': operator.truediv,
            '//': operator.floordiv,
            '%': operator.mod,
            '**': operator.pow,
            '^': operator.pow,  # Alternative power operator
        }

        # Define supported functions
        self.functions = {
            'sqrt': math.sqrt,
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'log': math.log10,
            'ln': math.log,
            'abs': abs,
            'ceil': math.ceil,
            'floor': math.floor,
            'round': round,
            'exp': math.exp,
            'factorial': math.factorial,
            'degrees': math.degrees,
            'radians': math.radians,
        }

        # Constants
        self.constants = {
            'pi': math.pi,
            'e': math.e,
            'tau': math.tau,
        }

    def add_to_history(self, expression: str, result: Union[float, str]) -> None:
        """Add calculation to history."""
        self.history.append(f"{expression} = {result}")

    def show_history(self) -> None:
        """Display calculation history."""
        if not self.history:
            print("No history available.")
            return

        print("\n📋 Calculation History:")
        print("-" * 40)
        for i, entry in enumerate(self.history, 1):
            print(f"{i:2d}. {entry}")

    def clear_history(self) -> None:
        """Clear calculation history."""
        self.history.clear()
        print("History cleared.")

    def store_memory(self, value: float) -> None:
        """Store value in memory."""
        self.memory = value
        print(f"Stored {value} in memory.")

    def recall_memory(self) -> float:
        """Recall value from memory."""
        return self.memory

    def clear_memory(self) -> None:
        """Clear memory."""
        self.memory = 0
        print("Memory cleared.")

    def add_to_memory(self, value: float) -> None:
        """Add value to memory."""
        self.memory += value
        print(f"Added {value} to memory. Memory now: {self.memory}")

    def subtract_from_memory(self, value: float) -> None:
        """Subtract value from memory."""
        self.memory -= value
        print(f"Subtracted {value} from memory. Memory now: {self.memory}")

    def set_variable(self, name: str, value: float) -> None:
        """Set a variable."""
        self.variables[name] = value
        print(f"Set {name} = {value}")

    def get_variable(self, name: str) -> float:
        """Get a variable value."""
        if name in self.variables:
            return self.variables[name]
        elif name in self.constants:
            return self.constants[name]
        else:
            raise CalculatorError(f"Unknown variable: {name}")

    def list_variables(self) -> None:
        """List all variables and constants."""
        print("\n📊 Variables:")
        if self.variables:
            for name, value in self.variables.items():
                print(f"  {name} = {value}")
        else:
            print("  No user variables defined.")

        print("\n📐 Constants:")
        for name, value in self.constants.items():
            print(f"  {name} = {value}")

    def tokenize(self, expression: str) -> List[str]:
        """Tokenize mathematical expression."""
        # Define token patterns
        patterns = [
            (r'\d+\.?\d*', 'NUMBER'),
            (r'[a-zA-Z_][a-zA-Z0-9_]*', 'IDENTIFIER'),
            (r'\*\*|//|[+\-*/%^()]', 'OPERATOR'),
            (r'\s+', 'WHITESPACE'),
        ]

        tokens = []
        i = 0
        while i < len(expression):
            matched = False
            for pattern, token_type in patterns:
                regex = re.compile(pattern)
                match = regex.match(expression, i)
                if match:
                    value = match.group(0)
                    if token_type != 'WHITESPACE':
                        tokens.append(value)
                    i = match.end()
                    matched = True
                    break

            if not matched:
                raise CalculatorError(f"Invalid character: {expression[i]}")

        return tokens

    def evaluate_simple(self, a: float, op: str, b: float) -> float:
        """Evaluate simple binary operation."""
        if op not in self.operations:
            raise CalculatorError(f"Unknown operator: {op}")

        try:
            if op == '/' and b == 0:
                raise CalculatorError("Division by zero")
            if op == '//' and b == 0:
                raise CalculatorError("Floor division by zero")
            if op == '%' and b == 0:
                raise CalculatorError("Modulo by zero")

            return self.operations[op](a, b)
        except Exception as e:
            raise CalculatorError(f"Calculation error: {str(e)}")

    def evaluate_function(self, func_name: str, arg: float) -> float:
        """Evaluate mathematical function."""
        if func_name not in self.functions:
            raise CalculatorError(f"Unknown function: {func_name}")

        try:
            func = self.functions[func_name]

            # Special case handling
            if func_name == 'factorial':
                if arg < 0 or arg != int(arg):
                    raise CalculatorError("Factorial requires non-negative integer")
                return float(func(int(arg)))
            elif func_name in ['sqrt'] and arg < 0:
                raise CalculatorError("Square root of negative number")
            elif func_name in ['log', 'ln'] and arg <= 0:
                raise CalculatorError("Logarithm of non-positive number")

            return func(arg)
        except Exception as e:
            raise CalculatorError(f"Function error: {str(e)}")

    def parse_and_evaluate(self, expression: str) -> float:
        """Parse and evaluate mathematical expression using shunting-yard algorithm."""
        tokens = self.tokenize(expression.replace(' ', ''))

        # Handle empty expression
        if not tokens:
            raise CalculatorError("Empty expression")

        # Convert to postfix notation (Reverse Polish Notation)
        output_queue = []
        operator_stack = []

        # Operator precedence
        precedence = {
            '+': 1, '-': 1,
            '*': 2, '/': 2, '//': 2, '%': 2,
            '^': 3, '**': 3,
        }

        # Right associative operators
        right_associative = {'^', '**'}

        i = 0
        while i < len(tokens):
            token = tokens[i]

            # Handle numbers
            if re.match(r'\d+\.?\d*', token):
                output_queue.append(float(token))

            # Handle identifiers (variables, constants, functions)
            elif re.match(r'[a-zA-Z_][a-zA-Z0-9_]*', token):
                # Check if it's a function
                if i + 1 < len(tokens) and tokens[i + 1] == '(':
                    operator_stack.append(token)
                else:
                    # It's a variable or constant
                    output_queue.append(self.get_variable(token))

            # Handle operators
            elif token in precedence:
                while (operator_stack and
                       operator_stack[-1] != '(' and
                       operator_stack[-1] in precedence and
                       (precedence[operator_stack[-1]] > precedence[token] or
                        (precedence[operator_stack[-1]] == precedence[token] and
                         token not in right_associative))):
                    output_queue.append(operator_stack.pop())
                operator_stack.append(token)

            # Handle opening parenthesis
            elif token == '(':
                operator_stack.append(token)

            # Handle closing parenthesis
            elif token == ')':
                while operator_stack and operator_stack[-1] != '(':
                    output_queue.append(operator_stack.pop())

                if not operator_stack:
                    raise CalculatorError("Mismatched parentheses")

                operator_stack.pop()  # Remove the '('

                # Check if there's a function to call
                if operator_stack and operator_stack[-1] in self.functions:
                    output_queue.append(operator_stack.pop())

            i += 1

        # Pop remaining operators
        while operator_stack:
            if operator_stack[-1] in ['(', ')']:
                raise CalculatorError("Mismatched parentheses")
            output_queue.append(operator_stack.pop())

        # Evaluate postfix expression
        stack = []

        for token in output_queue:
            if isinstance(token, float):
                stack.append(token)
            elif token in self.operations:
                if len(stack) < 2:
                    raise CalculatorError(f"Not enough operands for {token}")
                b = stack.pop()
                a = stack.pop()
                result = self.evaluate_simple(a, token, b)
                stack.append(result)
            elif token in self.functions:
                if len(stack) < 1:
                    raise CalculatorError(f"Not enough arguments for {token}")
                arg = stack.pop()
                result = self.evaluate_function(token, arg)
                stack.append(result)

        if len(stack) != 1:
            raise CalculatorError("Invalid expression")

        return stack[0]

    def calculate(self, expression: str) -> Union[float, str]:
        """Main calculation method."""
        try:
            # Handle special memory commands
            expression = expression.strip().lower()

            if expression == 'mr':
                return self.recall_memory()
            elif expression == 'mc':
                self.clear_memory()
                return "Memory cleared"
            elif expression.startswith('ms '):
                value = float(expression[3:])
                self.store_memory(value)
                return f"Stored {value} in memory"
            elif expression.startswith('m+ '):
                value = float(expression[3:])
                self.add_to_memory(value)
                return f"Added {value} to memory"
            elif expression.startswith('m- '):
                value = float(expression[3:])
                self.subtract_from_memory(value)
                return f"Subtracted {value} from memory"

            # Handle variable assignment
            if '=' in expression and not any(op in expression for op in ['==', '!=', '<=', '>=']):
                parts = expression.split('=', 1)
                if len(parts) == 2:
                    var_name = parts[0].strip()
                    var_expression = parts[1].strip()

                    if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', var_name):
                        value = self.parse_and_evaluate(var_expression)
                        self.set_variable(var_name, value)
                        return f"{var_name} = {value}"

            # Regular calculation
            result = self.parse_and_evaluate(expression)
            self.add_to_history(expression, result)
            return result

        except CalculatorError as e:
            error_msg = f"Error: {str(e)}"
            self.add_to_history(expression, error_msg)
            return error_msg
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            self.add_to_history(expression, error_msg)
            return error_msg

    def run_interactive(self) -> None:
        """Run interactive calculator session."""
        print("🧮 Advanced Python Calculator")
        print("=" * 50)
        print("Features:")
        print("  • Basic arithmetic: +, -, *, /, //, %, **")
        print("  • Functions: sqrt, sin, cos, tan, log, ln, abs, etc.")
        print("  • Constants: pi, e, tau")
        print("  • Memory: MS <value>, MR, MC, M+ <value>, M- <value>")
        print("  • Variables: x = 5, y = x * 2")
        print("  • History: type 'history' to view")
        print("  • Help: type 'help' for more commands")
        print("  • Quit: type 'quit' or 'exit'")
        print("=" * 50)

        while True:
            try:
                user_input = input("calc> ").strip()

                if not user_input:
                    continue

                # Handle special commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                elif user_input.lower() == 'history':
                    self.show_history()
                    continue
                elif user_input.lower() == 'clear history':
                    self.clear_history()
                    continue
                elif user_input.lower() == 'variables':
                    self.list_variables()
                    continue
                elif user_input.lower() == 'help':
                    self.show_help()
                    continue

                # Perform calculation
                result = self.calculate(user_input)
                print(f"  = {result}")

            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except EOFError:
                print("\n👋 Goodbye!")
                break

    def show_help(self) -> None:
        """Show help information."""
        help_text = """
📚 Calculator Help:

BASIC OPERATIONS:
  +, -, *, /          Basic arithmetic
  //, %               Floor division, modulo
  **, ^               Exponentiation
  ()                  Parentheses for grouping

FUNCTIONS:
  sqrt(x)             Square root
  sin(x), cos(x)      Trigonometric functions (radians)
  tan(x)              Tangent
  log(x), ln(x)       Logarithm (base 10, natural)
  abs(x)              Absolute value
  ceil(x), floor(x)   Ceiling, floor
  round(x)            Round to nearest integer
  factorial(x)        Factorial (non-negative integers)
  degrees(x)          Convert radians to degrees
  radians(x)          Convert degrees to radians

CONSTANTS:
  pi                  π ≈ 3.14159...
  e                   Euler's number ≈ 2.71828...
  tau                 τ = 2π ≈ 6.28318...

MEMORY COMMANDS:
  MS <value>          Store value in memory
  MR                  Recall memory value
  MC                  Clear memory
  M+ <value>          Add to memory
  M- <value>          Subtract from memory

VARIABLES:
  x = 10              Assign value to variable
  y = x * 2           Use variables in expressions

SPECIAL COMMANDS:
  history             Show calculation history
  clear history       Clear calculation history
  variables           List all variables and constants
  help                Show this help
  quit, exit, q       Exit calculator

EXAMPLES:
  2 + 3 * 4           Basic arithmetic: 14
  sqrt(16) + 2^3      Functions and powers: 12
  sin(pi/2)           Using constants: 1
  x = 5; x^2          Variables: 25
  MS 100; MR + 50     Memory operations: 150
"""
        print(help_text)


def main():
    """Main function to run the calculator."""
    calc = Calculator()

    # Demo calculations if run directly
    if __name__ == "__main__":
        print("🧮 Calculator Demo:")
        print("-" * 30)

        # Demo basic operations
        expressions = [
            "2 + 3 * 4",
            "sqrt(16) + 2^3",
            "sin(pi/2)",
            "log(100)",
            "factorial(5)",
            "x = 10",
            "y = x * 2 + 5",
            "x + y"
        ]

        for expr in expressions:
            result = calc.calculate(expr)
            print(f"{expr:15} = {result}")

        print("\n" + "-" * 30)
        print("Starting interactive mode...")
        print()

        # Start interactive mode
        calc.run_interactive()


if __name__ == "__main__":
    main()