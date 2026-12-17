
"""
program → declaration* EOF ;

declaration → varDecl
            | statement ;

statement → exprStmt
          | block
          | printStmt ;
"""

class VariableDecl:
    def __init__(self, identifier, expression):
        self.identifier = identifier
        self.expression = expression


class Stmt:
    def __init__(self, expression):
        self.expression = expression


class PrintStmt(Stmt):
    def __init__(self, expression):
        super().__init__(expression)


class ExpressionStmt(Stmt):
    def __init__(self, expression):
        super().__init__(expression)


class BlockStmt:
    def __init__(self, statements):
        self.statements = statements


class IfStmt:
    def __init__(self, expression, statement, else_statement=None):
        self.expression = expression
        self.statement = statement
        self.else_statement = else_statement


class WhileStmt:
    def __init__(self, expression, statement):
        self.expression = expression
        self.statement = statement


class Function:
    def __init__(self, name, params, statements):
        self.name = name
        self.params = params
        self.statements = statements

class ReturnStmt:
    def __init__(self, expression):
        self.expression = expression