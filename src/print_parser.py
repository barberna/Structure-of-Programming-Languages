from token import TokenType
from parse_error import ParseError
# --- start AI code ---
import operator

from token_stream import TokenStream
# --- end AI code ---
from stmt import PrintStmt
"""
- From program we will be directed if token == print
- We will then run the expression token list through the expression parser
- we will then link the expression output to the print statment and print the expression to the user
"""
class PrintParser:
    def __init__(self, stream: TokenStream, expression_parser, lox):
        self.stream = stream
        self.expression_parser = expression_parser
        self.lox = lox

    def parse(self):
        self.stream.advance()

        # --- start AI code ---
        self.stream.parse_error_check(
            TokenType.SEMICOLON, "Expected expression before ';'.", is_error=operator.eq
        )
        # --- end AI code ---

        expression = self.expression_parser.parse()

        self.stream.parse_error_check(TokenType.SEMICOLON, "Expected ';' after expression.")

        self.stream.advance()
        return PrintStmt(expression)
