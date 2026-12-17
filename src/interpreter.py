from tkinter import N

from expr import Literal, Grouping, Unary, Binary, VariableExpression, Assignment, LogicalExpression, Call
from token import TokenType
from function import PloxFunction, ReturnSignal
from stmt import ExpressionStmt, PrintStmt, VariableDecl, BlockStmt, IfStmt, WhileStmt, Function, ReturnStmt

# --- start AI code ---
class EvaluationError(Exception):
    def __init__(self, token, message):
        super().__init__(message)
        self.token = token
 # --- end AI code ---


class Interpreter:
    def __init__(self):
        self.variables = [{}]

    # --- start AI code ---
    def is_truthy(self, value):
        if value is None:
            return False
        if type(value) is bool:
            return value
        return True
    # --- end AI code ---

        # --- start AI code ---
    def is_equal(self, left, right):
        if type(left) in (bool, float) and type(right) in (bool, float):
            return float(left) == float(right)
        if type(left) is not type(right):
            return False
        return left == right
    # --- end AI code ---

        # --- start AI code ---
    def to_number(self, value, operator):
        if value is True:
            return 1.0
        if value is False:
            return 0.0
        if type(value) is float:
            return value

        raise EvaluationError(operator, "Operand must be a number or boolean.")
    # --- end AI code ---

    def evaluate(self, expression):
        # --- start AI code ---
        match expression:
            case Call():
                callee = self.evaluate(expression.expression)
                arguments = [self.evaluate(arg) for arg in expression.arguments]

                if not isinstance(callee, PloxFunction):
                    raise EvaluationError(expression.paren, "Can only call functions and classes.")

                expected = callee.arity()
                if len(arguments) != expected:
                    raise EvaluationError(
                        expression.paren,
                        f"Expected {expected} arguments but got {len(arguments)}.",
                    )

                return callee.call(self, arguments)
            
            case Assignment():
                token = expression.identifier
                name = token.lexeme
                value = self.evaluate(expression.value)

                for scope in reversed(self.variables):
                    if name in scope:
                        scope[name] = value
                        return value

                raise EvaluationError(token, f"Undefined variable '{name}'.")

            case LogicalExpression():
                left = self.evaluate(expression.left)
                operator = expression.operator.type

                if operator == TokenType.OR:
                    if self.is_truthy(left):
                        return left

                elif operator == TokenType.AND:
                    if not self.is_truthy(left):
                        return left

                return self.evaluate(expression.right)
            
            case VariableExpression():
                token = expression.identifier
                name = token.lexeme

                for scope in reversed(self.variables):
                    if name in scope:
                        return scope[name]

                raise EvaluationError(token, f"Undefined variable '{name}'.")
            case Literal():
                return expression.literal
            case Grouping():
                return self.evaluate(expression.expression)
        # --- end AI code ---
            case Unary():
                right = self.evaluate(expression.right)
                if expression.operator.type == TokenType.MINUS:
                    '''if type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operand must be a number"
                        )'''
                    return -self.to_number(right, expression.operator)
                
                if expression.operator.type == TokenType.BANG:
                    return not self.is_truthy(right)

                
            case Binary():
                left = self.evaluate(expression.left)
                right = self.evaluate(expression.right)

                if expression.operator.type == TokenType.MINUS:
                    """if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )"""
                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)

                    return left_number - right_number
                
                if expression.operator.type == TokenType.PLUS:
                    """if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )"""
                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)

                    return left_number + right_number
                
                if expression.operator.type == TokenType.STAR:
                    """if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )"""

                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)

                    return left_number * right_number
                
                if expression.operator.type == TokenType.SLASH:
                    """if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )"""
                    

                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)

                    if right_number == 0:
                        raise EvaluationError(
                            expression.operator,
                            "No Divison by Zero"
                        )
                    return left_number / right_number
                
                if expression.operator.type == TokenType.GREATER:
                    '''if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )'''
                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)

                    return left_number > right_number
                
                if expression.operator.type == TokenType.GREATER_EQUAL:
                    """if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )"""

                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)
                    return left_number >= right_number
                
                if expression.operator.type == TokenType.LESS:
                    '''if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )'''
                    
                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)
                    return left_number < right_number
                
                if expression.operator.type == TokenType.LESS_EQUAL:
                    """if type(left) is not float or type(right) is not float:
                        raise EvaluationError(
                            expression.operator,
                            "Operands must be numbers"
                        )"""

                    left_number = self.to_number(left, expression.operator)
                    right_number = self.to_number(right, expression.operator)

                    return left_number <= right_number
                
                if expression.operator.type == TokenType.EQUAL_EQUAL:
                    return self.is_equal(left, right)
                if expression.operator.type == TokenType.BANG_EQUAL:
                    return not self.is_equal(left, right)

    def execute(self, statement):
        match statement:
            case Function():
                self.variables[-1][statement.name.lexeme] = PloxFunction(statement, self.variables)
            case ReturnStmt():
                value = None
                if statement.expression is not None:
                    value  = self.evaluate(statement.expression)

                raise ReturnSignal(value)
            case IfStmt():
                condition = self.evaluate(statement.expression)
                if self.is_truthy(condition):
                    self.execute(statement.statement)
        
                elif statement.else_statement is not None:
                    self.execute(statement.else_statement)

            case WhileStmt():
                while self.is_truthy(self.evaluate(statement.expression)):
                    self.execute(statement.statement)

            # --- start AI code ---
            case BlockStmt():
                self.variables.append({})
                try:
                    for child in statement.statements:
                        self.execute(child)
                finally:
                    self.variables.pop()
            # --- end AI code ---

            case VariableDecl():
                identifier = statement.identifier.lexeme
                if statement.expression == None:
                    value = None
                else:
                    value = self.evaluate(statement.expression)

                self.variables[-1][identifier] = value

            case ExpressionStmt():
                self.evaluate(statement.expression)

            case PrintStmt():
                value = self.evaluate(statement.expression)
                match value:
                    case None:
                        print("nil")
                    case True:
                        print("true")
                    case False:
                        print("false")
                    case _:
                        print(value)
        
            