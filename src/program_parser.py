from operator import eq
from token import TokenType
from print_parser import PrintParser
from expression_parser import ExpressionParser
from stmt import ExpressionStmt, BlockStmt
from parse_error import ParseError
from variable_parser import VariableParser
from token_stream import TokenStream


"""
OLD:
program → statement* EOF ;

statement → exprStmt
    | printStmt ;

exprStmt → expression ";" ;
printStmt → "print" expression ";" 


NEW:
program → declaration* EOF ;

declaration → varDecl
    | statement ;

statement → exprStmt
    | printStmt ;
"""



"""
TokenStream gives all parsers acces to current parsing indexing

ProgramParser then takes current stream and indexing and facilicates what parser to use
    - current is only print and expression parsing
"""

# Directs parsing to correct parser node
class ProgramParser:
    def __init__(self, tokens, lox):
        self.lox = lox
        # --- start AI code ---
        self.stream = TokenStream(tokens, lox)
        # --- end AI code ---
        self.expression_parser = ExpressionParser(self.stream, lox)
        self.print_parser = PrintParser(self.stream, self.expression_parser, lox)
        self.variable_parser = VariableParser(self.stream, self.expression_parser, lox)

    def parse(self):
        statements = []

        # While not end of file loop through the token list and add statments
        while not self.stream.is_at_end():
            try:
                if self.stream.peek().type == TokenType.VAR:
                    node = self.parse_variable()
                else:
                    node = self.parse_statement()

                statements.append(node)

            # if a Parese error so not pause execution, simply keep advacing to safe point and continue parsing
            except ParseError:
                while not self.stream.is_at_end():
                    if self.stream.peek().type == TokenType.PRINT:
                        break  # Leave 'print' for the next statement.

                    if self.stream.peek().type == TokenType.SEMICOLON:
                        self.stream.advance()  # Consume the boundary.
                        break

                    if self.stream.peek().type == TokenType.VAR:
                        break

                    self.stream.advance()  # Skip an unwanted token

        return statements

    def parse_declaration(self):
        try:
            if self.stream.peek().type == TokenType.VAR:
                node = self.parse_variable()
            else:
                node = self.parse_statement()

        # if a Parese error so not pause execution, simply keep advacing to safe point and continue parsing
        except ParseError:
            while not self.stream.is_at_end():
                if self.stream.peek().type == TokenType.PRINT:
                    break  # Leave 'print' for the next statement.

                if self.stream.peek().type == TokenType.SEMICOLON:
                    self.stream.advance()  # Consume the boundary.
                    break

                if self.stream.peek().type == TokenType.RIGHT_BRACE:
                    break

                if self.stream.peek().type == TokenType.VAR:
                    break

                self.stream.advance()  # Skip an unwanted token

            return None

        return node

    def parse_statement(self):
        # Print Statement
        if self.stream.peek().type == TokenType.PRINT:
            return self.print_parser.parse()

        # Block Statement
        if self.stream.peek().type == TokenType.LEFT_BRACE:
            statements = []
            self.stream.advance()

            while not self.stream.is_at_end() and self.stream.peek().type != TokenType.RIGHT_BRACE:
               node = self.parse_declaration()

               if node is not None:
                statements.append(node)

            self.stream.parse_error_check(TokenType.RIGHT_BRACE, "Exepcted '}' to close block")
            self.stream.advance()

            return BlockStmt(statements)

        # Expression Statement
        expression = self.expression_parser.parse()

        # --- start AI code ---
        if self.stream.peek().type != TokenType.SEMICOLON:
            self.lox.error(self.stream.peek().line, "Expected ';' after expression.")
            raise ParseError()
        # --- end AI code ---

        self.stream.advance()
        return ExpressionStmt(expression)

    def parse_variable(self):
        if self.stream.peek().type == TokenType.VAR:
            return self.variable_parser.parse()

    

