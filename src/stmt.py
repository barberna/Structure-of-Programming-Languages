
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


