from token import TokenType
from parse_error import ParseError
# --- start AI code ---
from token_stream import TokenStream
# --- end AI code ---
from stmt import VariableDecl
import operator


"""
varDecl → "var" IDENTIFIER ( "=" expression )? ";" ;
"""

class VariableParser:
    def __init__(self, stream: TokenStream, expression_parser, lox):
        self.stream = stream
        self.expression_parser = expression_parser
        self.lox = lox

    def parse(self):
        self.stream.advance()

        self.stream.parse_error_check(TokenType.IDENTIFIER, "Expected Identifier after var declaration.")

        identifier = self.stream.peek()
        self.stream.advance()

        # if no var value set, then set to none and return node
        if self.stream.peek().type != TokenType.EQUAL:

            # If we try to declare an expression without an '='
            if self.stream.peek().type != TokenType.SEMICOLON:
                self.stream.raise_parse_error("Expected '=' before var value declaration.")

            value = None
            self.stream.parse_error_check(TokenType.SEMICOLON, "Expected ';' after expression.")

            self.stream.advance()  # Consume the semicolon.

            return VariableDecl(identifier, value)

        self.stream.advance()

        # if we have = ; then we raise error since we have no expression
        self.stream.parse_error_check(TokenType.SEMICOLON, "Expected expression after '='.", is_error=operator.eq,)

        value = self.expression_parser.parse()

        self.stream.parse_error_check(TokenType.SEMICOLON, "Expected ';' after expression.")

        self.stream.advance()
        return VariableDecl(identifier, value)

        
