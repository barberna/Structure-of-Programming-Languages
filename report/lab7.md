# CIS 343 Functions and Returns Lab 7

Language Name: PLox

This is a self-directed extension of the class project. It adds named functions, function calls, and return statements.

## Function and Return Grammar

```text
declaration -> varDecl | funDecl | statement ;
statement   -> exprStmt | ifStmt | printStmt | whileStmt
             | forStmt | returnStmt | block ;
funDecl     -> "fun" IDENTIFIER "(" parameters? ")" block ;
parameters  -> IDENTIFIER ( "," IDENTIFIER )* ;
returnStmt  -> "return" expression? ";" ;
unary       -> ( "!" | "-" ) unary | call ;
call        -> primary ( "(" arguments? ")" )* ;
arguments   -> expression ( "," expression )* ;
```

## Design and Implementation

The statement parser builds a `Function` node with the name, parameter tokens, and body. It requires one parameter list, including `()` for a function with zero parameters. The expression parser builds a `Call` node with the expression being called, its arguments, and the closing parenthesis token for error reporting.

Executing a declaration stores a `PloxFunction` in the current scope. A call evaluates the arguments, checks their count, and binds their values to the parameter names in a fresh scope. A `return` exits the function immediately, even inside a block. A bare `return;` or reaching the end of the body produces `nil`. The parser reports an error for `return` outside a function.

PLox functions retain access to the scope dictionaries where they were declared and look up names when called. In the scope test, the first call finds `global` and the second finds `local` after the block creates that binding.

## Testing

From the project root, run:

```text
python test/lab7/run_tests.py
```

Like the Lab 6 runner, this checks each input against expected output and diagnostics. PLox echoes the source, so the table lists only the results after the echo.

| Test | Expected result |
| --- | --- |
| `01_function_calls.plx` | `5.0` from a two-argument call, then `done` from recursion |
| `02_return_values.plx` | `7.0` from an early return, then `nil` for both bare return and fallthrough |
| `03_captured_scope.plx` | `global`, then `local` |
| `04_wrong_arity.plx` | Error for calling a two-parameter function with one argument |
| `05_return_outside_function.plx` | Error for returning from a block outside a function |
| `06_missing_parameter_list.plx` | Error for a missing opening parenthesis |
| `07_repeated_parameter_list.plx` | Error for a second parameter list |
