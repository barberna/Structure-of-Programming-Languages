from operator import eq
import operator
from token import Token, TokenType
from print_parser import PrintParser
from expression_parser import ExpressionParser
from stmt import ExpressionStmt, BlockStmt, IfStmt, WhileStmt, Function, ReturnStmt
from parse_error import ParseError
from variable_parser import VariableParser
from token_stream import TokenStream
from expr import Literal


"""
OLD:
program → declaration* EOF ;

declaration → varDecl
    | statement ;

statement → exprStmt
    | ifStmt
    | printStmt
    | whileStmt
    | forStmt
    | block ;

block → "{" declaration* "}" ;

whileStmt → "while" "(" expression ")" statement ;

forStmt → "for" "(" ( varDecl | exprStmt | ";" )
    expression? ";"
    expression? ")" statement ;

ifStmt → "if" "(" expression ")" statement
    ( "else" statement )? ;


NEW:
program → declaration* EOF ;

declaration → varDecl
    | statement
    | funDecl ;

statement → exprStmt
    | ifStmt
    | printStmt
    | whileStmt
    | forStmt
    | returnStmt
    | block ;

block → "{" declaration* "}" ;

whileStmt → "while" "(" expression ")" statement ;

forStmt → "for" "(" ( varDecl | exprStmt | ";" )
    expression? ";"
    expression? ")" statement ;

ifStmt → "if" "(" expression ")" statement
    ( "else" statement )? ;

returnStmt -> "return" expression? ";" ;

funDecl -> "fun" IDENTIFIER "(" parameters? ")" block ;

parameters     → IDENTIFIER ( "," IDENTIFIER )* ;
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
        self.function_depth = 0

    def parse(self):
        statements = []

        # While not end of file loop through the token list and add statments
        while not self.stream.is_at_end():
            try:
                if self.stream.peek().type == TokenType.VAR:
                    node = self.parse_variable()
                elif self.stream.peek().type == TokenType.FUN:
                    node = self.parse_function()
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
            elif self.stream.peek().type == TokenType.FUN:
                node = self.parse_function()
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

        # if statement
        if self.stream.peek().type == TokenType.IF:
            return self.parse_if()

        # While statement
        if self.stream.peek().type == TokenType.WHILE:
            return self.parse_while()

        # For statement
        if self.stream.peek().type == TokenType.FOR:
            return self.parse_for()

        # Return statement
        if self.stream.peek().type == TokenType.RETURN:
            return self.parse_return()

        # Expression Statement
        expression = self.expression_parser.parse()

        # --- start AI code ---
        if self.stream.peek().type != TokenType.SEMICOLON:
            self.lox.error(self.stream.peek().line, "Expected ';' after expression.")
            raise ParseError()
        # --- end AI code ---

        self.stream.advance()
        return ExpressionStmt(expression)

    def parse_expression_statement(self):
        expression = self.expression_parser.parse()

        if self.stream.peek().type != TokenType.SEMICOLON:
            self.lox.error(self.stream.peek().line, "Expected ';' after expression.")
            raise ParseError()

        self.stream.advance()

        return ExpressionStmt(expression)

    def parse_variable(self):
        if self.stream.peek().type == TokenType.VAR:
            return self.variable_parser.parse()

    def parse_if(self):
        self.stream.advance()
        
        # Check for '(' then advance
        self.stream.parse_error_check(TokenType.LEFT_PAREN, "Expected '(' after if.")
        self.stream.advance()

        expression = self.expression_parser.parse()

        # Check for ')' then advance
        self.stream.parse_error_check(TokenType.RIGHT_PAREN, "Expected ')' after expression.")
        self.stream.advance()

        statement = self.parse_statement()

        else_statement = None
        if self.stream.peek().type == TokenType.ELSE:
            self.stream.advance()
            else_statement = self.parse_statement()

        return IfStmt(expression, statement, else_statement)

    def parse_while(self):
        self.stream.advance()

        # Check for '(' then advance
        self.stream.parse_error_check(TokenType.LEFT_PAREN, "Expected '(' after while.")
        self.stream.advance()

        expression = self.expression_parser.parse()

        # Check for ')' then advance
        self.stream.parse_error_check(TokenType.RIGHT_PAREN, "Expected ')' after expression.")
        self.stream.advance()

        statement = self.parse_statement()

        return WhileStmt(expression, statement)


    """
    forStmt → "for" "(" ( varDecl | exprStmt | ";" )
    expression? ";"
    expression? ")" statement ;
    """
    def parse_for(self):
        self.stream.advance()

        # Check for '(' then advance
        self.stream.parse_error_check(TokenType.LEFT_PAREN, "Expected '(' after for.")
        self.stream.advance()

        # Set initializer
        if self.stream.peek().type == TokenType.SEMICOLON:
            self.stream.advance()
            initializer = None
        elif self.stream.peek().type == TokenType.VAR:
            initializer = self.parse_variable()
        else:
            initializer = self.parse_expression_statement()

        condition = None

        # Set condition
        if self.stream.peek().type != TokenType.SEMICOLON:
            condition = self.expression_parser.parse()

        self.stream.parse_error_check(TokenType.SEMICOLON, "Expected ';' after expression.")
        self.stream.advance()

        incrementor = None

        # Set incrementor
        if self.stream.peek().type != TokenType.RIGHT_PAREN:
            incrementor = self.expression_parser.parse()

        self.stream.parse_error_check(TokenType.RIGHT_PAREN, "Expected closing ')'")
        self.stream.advance()

        statement = self.parse_statement()

        # --- start AI code ---
        if incrementor is not None:
            statement = BlockStmt([
                statement,
                ExpressionStmt(incrementor)
            ])

        if condition is None:
            condition = Literal(True)

        statement = WhileStmt(condition, statement)

        if initializer is not None:
            statement = BlockStmt([initializer, statement])

        return statement
        # --- end AI code ---


    def parse_function(self):
        self.stream.advance()
        
        # If the next token does not equal an identifier then we throw an error
        self.stream.parse_error_check(TokenType.IDENTIFIER, "must have an identiifer after 'fun' call")

        # Consume the ideteifier token as the function name
        name = self.stream.advance()

        self.stream.parse_error_check(TokenType.LEFT_PAREN, "Expected '(' after function name.")

        parameters = []
        
        self.stream.advance()

        # If next token is not paren then we add the next token as a argument
        if self.stream.peek().type != TokenType.RIGHT_PAREN:
            while True:
                self.stream.parse_error_check(
                TokenType.IDENTIFIER, "Expected parameter name."
                )
                parameters.append(self.stream.advance())
        
                if self.stream.peek().type != TokenType.COMMA:
                    break
                self.stream.advance()


        # If there either we break from then while since next token is not comma error check
        self.stream.parse_error_check(TokenType.RIGHT_PAREN, "Expected ')' after arguments.")
        self.stream.advance()

        self.stream.parse_error_check(
            TokenType.LEFT_BRACE, "Expected '{' before function body."
        )
        self.stream.advance()

        body = []

        self.function_depth += 1

        try:
            # Iterate over all statemnets until end of file or closing brace
            while (
                not self.stream.is_at_end()
                and self.stream.peek().type != TokenType.RIGHT_BRACE
            ):
                declaration = self.parse_declaration()
                if declaration is not None:
                    body.append(declaration)
        finally:
            self.function_depth -= 1

        self.stream.parse_error_check(
            TokenType.RIGHT_BRACE, "Expected '}' after function body."
        )
        
        self.stream.advance()

        return Function(name, parameters, body)

    """
    returnStmt -> "return" expression? ";" ;
    """
    def parse_return(self):
        keyword = self.stream.advance()  # Consume "return".
        if self.function_depth == 0:
            self.lox.error(keyword.line, "Can't return outside a function.")
            raise ParseError()

        value = None

        if self.stream.peek().type != TokenType.SEMICOLON:
            value = self.expression_parser.parse()

        self.stream.parse_error_check(TokenType.SEMICOLON, "Missing ';' after return call")
        self.stream.advance()

        return ReturnStmt(value)