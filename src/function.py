from multiprocessing import Value
from token import TokenType
from parse_error import ParseError
from token_stream import TokenStream

"""
class Function:
    def __init__(self, name, params, statements):
        self.name = name
        self.params = params
        self.statements = statements
"""

class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class PloxFunction:
    def __init__(self, declaration, scopes):
        self.declaration = declaration
        self.closure = scopes.copy()

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpretor, arguments):
        local_scope = {}

        for param, value in zip(self.declaration.params, arguments):
            local_scope[param.lexeme] = value

        caller_scopes = interpretor.variables
        interpretor.variables = [*self.closure, local_scope]

        try:
            for statement in self.declaration.statements:
                interpretor.execute(statement)
        except ReturnSignal as returned:
            return returned.value
        finally:
            interpretor.variables = caller_scopes

        return None

    
        




