from ast import arguments
from tkinter import W
from token import TokenType
from expr import Literal, Unary, Binary, Grouping, VariableExpression, Assignment, LogicalExpression, Call
from parse_error import ParseError
from token_stream import TokenStream

"""
OLD:
expression → assignment ;
assignment → IDENTIFIER "=" assignment
    | logic_or ;
logic_or → logic_and ( "or" logic_and )* ;
logic_and → equality ( "and" equality )* ;
equality   → comparison ( ( "!=" | "==" ) comparison )* ;
comparison → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term       → factor ( ( "-" | "+" ) factor )* ;
factor     → unary ( ( "/" | "*" ) unary )* ;
unary      → ( "!" | "-" ) unary | primary ;
primary    → NUMBER | STRING | "true" | "false" | "nil"
           | "(" expression ")" ;

NEW:
expression → assignment ;
assignment → IDENTIFIER "=" assignment
    | logic_or ;
logic_or → logic_and ( "or" logic_and )* ;
logic_and → equality ( "and" equality )* ;
equality   → comparison ( ( "!=" | "==" ) comparison )* ;
comparison → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term       → factor ( ( "-" | "+" ) factor )* ;
factor     → unary ( ( "/" | "*" ) unary )* ;
unary      → ( "!" | "-" ) unary | call ;
call       -> primary ( "(" arguments? ")" )* ;
arguments  -> expression ( "," expression )
primary    → NUMBER | STRING | "true" | "false" | "nil"
           | "(" expression ")" ;
"""

class ExpressionParser:
    def __init__(self, stream: TokenStream, lox):
        self.lox = lox
        self.stream = stream

    # --- start AI code ---
    # NUMBER | STRING | "true" | "false" | "nil"
    #      | "(" expression ")"
    #      | IDENTIFIER ;
    def primary(self):
        if self.stream.peek().type in (TokenType.NUMBER, TokenType.STRING):
            token = self.stream.advance()
            return Literal(token.literal)

        if self.stream.peek().type == TokenType.FALSE:
            self.stream.advance()
            return Literal(False)
        # --- end AI code ---

        if self.stream.peek().type == TokenType.TRUE:
            self.stream.advance()
            return Literal(True)

        if self.stream.peek().type == TokenType.NIL:
            self.stream.advance()
            return Literal(None)

        if self.stream.peek().type == TokenType.LEFT_PAREN:
            self.stream.advance()

            expression = self.expression()
            
            if self.stream.peek().type != TokenType.RIGHT_PAREN:
                token = self.stream.peek()
                self.lox.error(token.line, "Expected Closing Paren")
                raise ParseError()
                
            self.stream.advance()
            return Grouping(expression)

        if self.stream.peek().type == TokenType.IDENTIFIER:
            return VariableExpression(self.stream.advance()) 
        
        # --- start AI code ---
        token = self.stream.peek()
        self.lox.error(token.line, "Expected expression.")
        raise ParseError()
        # --- end AI code ---

    # call -> primary ( "(" arguments? ")" )* ;
    # arguments  -> expression ( "," expression )* ;
    def call(self):
        expression = self.primary()

        while self.stream.peek().type == TokenType.LEFT_PAREN:
            arguments = []
            self.stream.advance()

            # If next token is not paren then we add the next token as a argument
            if self.stream.peek().type != TokenType.RIGHT_PAREN:
                while True:
                    argument = self.expression()
                    arguments.append(argument)

                    if self.stream.peek().type != TokenType.COMMA:
                        break
                    self.stream.advance()


            # If there either we break from then while since next token is not comma error check
            self.stream.parse_error_check(TokenType.RIGHT_PAREN, "Expected ')' after arguments.")
            paren = self.stream.advance()

            expression = Call(expression, paren, arguments)

        return expression

    # ( "!" | "-" ) unary | primary ;
    def unary(self):
        if self.stream.peek().type in (TokenType.BANG, TokenType.MINUS):
            operator = self.stream.advance()
            right = self.unary()
            return Unary(operator, right)
        
        return self.call()


    # factor → unary ( ( "/" | "*" ) unary )* ;
    def factor(self):
        expression = self.unary()

        while self.stream.peek().type in (TokenType.SLASH, TokenType.STAR):
            operator = self.stream.advance()
            right = self.unary()
            expression = Binary(expression, operator, right)

        return expression
            

    # factor ( ( "-" | "+" ) factor )* ;
    def term(self):
        expression = self.factor()

        while self.stream.peek().type in (TokenType.MINUS, TokenType.PLUS):
            operator = self.stream.advance()
            right = self.factor()
            expression = Binary(expression, operator, right)

        return expression


    # term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
    def comparison(self):
        expression = self.term()
        
        while self.stream.peek().type in (TokenType.GREATER, TokenType.LESS, TokenType.GREATER_EQUAL, TokenType.LESS_EQUAL):
            operator = self.stream.advance()
            right = self.term()
            expression = Binary(expression, operator, right)

        return expression


    # comparison ( ( "!=" | "==" ) comparison )* ;
    def equality(self):
        expression = self.comparison()
        
        while self.stream.peek().type in (TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator = self.stream.advance()
            right = self.comparison()
            expression = Binary(expression, operator, right)

        return expression

    """
    assignment → IDENTIFIER "=" assignment
    | logic_or ;
    logic_or → logic_and ( "or" logic_and )* ;
    logic_and → equality ( "and" equality )* ;
    """

    def logic_and(self):
        left = self.equality()

        while self.stream.peek().type == TokenType.AND:
            operator = self.stream.advance()
            right = self.equality()
            left = LogicalExpression(left, operator, right)

        return left
      

    def logic_or(self):
        left = self.logic_and()

        while self.stream.peek().type == TokenType.OR:
            operator = self.stream.advance()
            right = self.logic_and()
            left = LogicalExpression(left, operator, right)

        return left


    # --- start AI code ---
    def assignment(self):
        left = self.logic_or()

        if self.stream.peek().type != TokenType.EQUAL:
            return left

        equals = self.stream.advance()
        if not isinstance(left, VariableExpression):
            self.lox.error(equals.line, "Invalid assignment target.")
            raise ParseError()

        value = self.assignment()
        return Assignment(left.identifier, value)
    # --- end AI code ---

    def expression(self):
        return self.assignment()

    def parse(self):
        return self.expression()

    


    