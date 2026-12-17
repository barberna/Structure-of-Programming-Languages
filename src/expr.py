

class Expr:
    pass


class Literal(Expr):
    def __init__(self, literal):
        self.literal = literal


class Unary(Expr):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right


class Binary(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class Call(Expr):
    def __init__(self, expression, paren, arguments):
        self.expression = expression
        self.paren = paren
        self.arguments = arguments


class Grouping(Expr):
    def __init__(self, expression):
        self.expression = expression


class VariableExpression(Expr):
    def __init__(self, identifier):
        self.identifier = identifier


class LogicalExpression(Expr):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
        

class Assignment(Expr):
    def __init__(self, identifier, value):
        self.identifier = identifier
        self.value = value


