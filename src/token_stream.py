# --- start AI code ---
import operator

from parse_error import ParseError
from token import TokenType
# --- end AI code ---


# Allows for all parsers to fallow the same token list and keep track of current index
class TokenStream:
    # --- start AI code ---
    def __init__(self, tokens, lox):
        self.tokens = tokens
        self.current = 0
        self.lox = lox
    # --- end AI code ---

    def peek(self):
        return self.tokens[self.current]

    def is_at_end(self):
        return self.peek().type == TokenType.EOF

    def advance(self):
        token = self.peek()
        if not self.is_at_end():
            self.current += 1
        return token

    # --- start AI code ---
    def parse_error_check(self, expected_type: TokenType, message: str, is_error=operator.ne):
        token = self.peek()
        if is_error(token.type, expected_type):
            self.lox.error(token.line, message)
            raise ParseError()

    def raise_parse_error(self, message):
        self.lox.error(self.peek().line, message)
        raise ParseError()
    # --- end AI code ---
