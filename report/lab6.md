# CIS 343 Control Flow Lab 6

Language Name: PLox

## Control Flow and Logical Operator Grammar

```text
program     -> declaration* EOF ;
declaration -> varDecl | statement ;
statement   -> exprStmt | printStmt | ifStmt | whileStmt | forStmt | block ;
block       -> "{" declaration* "}" ;
ifStmt      -> "if" "(" expression ")" statement ( "else" statement )? ;
whileStmt   -> "while" "(" expression ")" statement ;
forStmt     -> "for" "(" ( varDecl | exprStmt | ";" )
               expression? ";" expression? ")" statement ;
expression  -> assignment ;
assignment  -> IDENTIFIER "=" assignment | logic_or ;
logic_or    -> logic_and ( "or" logic_and )* ;
logic_and   -> equality ( "and" equality )* ;
```

The variable, print, arithmetic, comparison, and equality rules carry over from earlier labs. `?` means optional and `*` means zero or more repetitions. From lower to higher precedence, the relevant levels are assignment, `or`, `and`, and equality. Logical chains are parsed using loops that build left-associated nodes. Loop bodies may be single statements or blocks; braces are needed to group multiple statements.

## Design choices relative to Lox

- **Truthiness.** Only `nil` and `false` are falsy. Zero and empty strings are truthy. The interpreter uses `is_truthy()` for conditions, logical operators, and logical negation.
- **Unbraced declarations.** `if (true) var a = 1;` is rejected because `parse_if()` calls `parse_statement()` for its body, while declarations are handled by `parse_declaration()`. Use `if (true) { var a = 1; }` instead. Tests 3 and 4 show the rejection and the accepted block form, including their results.
- **Dangling else.** Each `parse_if()` parses its entire then-branch before checking for `else`. A nested call therefore consumes an available `else` first, attaching it to the nearest eligible `if`. The grammar is ambiguous on paper; this parser rule resolves the ambiguity. Test 2 demonstrates both the nearest-if behavior and how braces change the attachment.
- **Logical results.** `and` and `or` return an operand value rather than forcing the result to Boolean. `or` returns a truthy left operand immediately; `and` returns a falsy left operand immediately. Otherwise the right operand is evaluated and returned. Tests 11 and 12 verify precedence, selected values, skipped errors, and assignment side effects.
- **For scope.** A block around the initializer and loop keeps an initializer declaration local to the loop. An expression initializer updates an existing binding. Tests 6, 7, and 10 verify these choices.

### AST and execution

`ProgramParser` shares a single `TokenStream` with the expression, variable, and print parsers. `IfStmt` stores a condition expression, a then-statement, and an optional else-statement. `WhileStmt` stores a condition and body. `LogicalExpression` stores left and right expressions and the operator token.

The interpreter evaluates an if condition and executes only the selected branch. A while loop reevaluates its condition before every iteration and uses `execute()` for its body. Parsing always reads both branches and both logical operands; only runtime execution short-circuits. Numbers print as floats, such as `0.0`, and Booleans print as `true` or `false`.

### For statements via desugaring

Desugaring converts convenient syntax into existing language constructs. The parser reads the initializer, optional condition, optional increment, and body. It puts the body followed by the increment (wrapped in `ExpressionStmt`) into a block, uses that block as a `WhileStmt` body, and wraps the initializer followed by the loop in an outer block. A missing condition becomes `Literal(True)`. Missing initializer and increment clauses add no corresponding statements. No `ForStmt` evaluator case is needed.

For example:

```text
for (var i = 0; i < 3; i = i + 1) print i;
```

has the same execution structure as:

```text
{
    var i = 0;
    while (i < 3) {
        print i;
        i = i + 1;
    }
}
```

The initializer runs once, the condition is checked before each iteration, and the increment runs after the body. This is an AST transformation, not a rewrite and reparse of source text.

Current parsing code, copied from `src/program_parser.py` (the enclosing class indentation is removed):

```python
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
```

## Panic-Mode Error Recovery

The parser reports missing parentheses and separators and synchronizes at statement boundaries. Unlike the Lab 5 behavior described in the earlier report, `PLox.run()` now checks `had_error` after parsing and executes no statements when syntax errors were reported. A runtime error stops the remaining execution of that input. Syntax-error tests assert both exact diagnostics and the absence of statement output. Source echo still occurs before parsing.

## Dependency/setup instructions

Python 3.10 or newer is required for `match/case`. No third-party packages are required. Verified with Python 3.12.14. From the repository root:

```powershell
python --version
python test/lab6/run_tests.py
python src/plox.py test/lab6/for_basic.plx
python src/plox.py test/lab6/dangling_else.plx
python src/plox.py test/lab6/for_missing_close.plx
```

Substitute any other test filename to run it individually. From `src`, use `python plox.py ../test/lab6/for_basic.plx`. Start interactive mode with `python src/plox.py` from the repository root. Interactive input accepts one line at a time; use a file for multiline programs.

## Testing

Inputs are under `test/lab6/`. The runner launches a fresh interpreter for each input, checks exact standard output and standard error against `expected.json`, and enforces a five-second timeout. It returns a nonzero status if a case fails. Language-error cases intentionally expect diagnostics: they pass when the correct error occurs, not when the input is accepted. Expected outputs were specified separately from captured results.

PLox echoes each input before execution. The outputs below exclude this source echo; errors are listed separately because stdout and stderr may interleave in a terminal. AI-attribution comments are part of the saved inputs, so diagnostics include their line offset. The omitted-condition test intentionally stops with a runtime error because `break` is not implemented.

Verification result: **20/20 tests passed.**

### Test 1: If branches and truthiness

File: [if_branches.plx](../test/lab6/if_branches.plx)

Purpose: Verify both branches, no else, else-if, and truthiness of zero, empty strings, and nil.

Source input:

```text
// --- start AI code ---
if (true) print "then"; else print "wrong";
if (false) print "wrong"; else print "else";
if (false) print "wrong";
if (false) print "wrong"; else if (true) print "else-if";
if (0) print "zero is truthy";
if ("") print "empty string is truthy";
if (nil) print "wrong"; else print "nil is falsy";
// --- end AI code ---
```

Expected standard output after the source echo:

```text
then
else
else-if
zero is truthy
empty string is truthy
nil is falsy
```

Actual standard output after the source echo:

```text
then
else
else-if
zero is truthy
empty string is truthy
nil is falsy
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 2: Dangling else

File: [dangling_else.plx](../test/lab6/dangling_else.plx)

Purpose: The first else belongs to the inner if; braces in the second example make else belong to the outer if.

Source input:

```text
// --- start AI code ---
if (true) if (false) print "wrong"; else print "inner else";
if (true) { if (false) print "wrong"; } else print "wrong";
print "done";
// --- end AI code ---
```

Expected standard output after the source echo:

```text
inner else
done
```

Actual standard output after the source echo:

```text
inner else
done
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 3: Declaration without braces

File: [unbraced_declaration.plx](../test/lab6/unbraced_declaration.plx)

Purpose: Reject a declaration as an unbraced if body; no statements execute after a syntax error.

Source input:

```text
// --- start AI code ---
if (true) var a = 1;
print "must not execute";
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected expression.
```

Actual standard error:

```text
[Line: 2] Error: Expected expression.
```

Result: **Pass.**

### Test 4: Declaration inside a block

File: [braced_declaration.plx](../test/lab6/braced_declaration.plx)

Purpose: A block permits declarations and restores the outer binding afterward.

Source input:

```text
// --- start AI code ---
var a = "outer";
if (true) { var a = "inner"; print a; }
print a;
// --- end AI code ---
```

Expected standard output after the source echo:

```text
inner
outer
```

Actual standard output after the source echo:

```text
inner
outer
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 5: While iteration and skipped body

File: [while_loops.plx](../test/lab6/while_loops.plx)

Purpose: Reevaluate the condition after assignment; support block and single-statement bodies and zero iterations.

Source input:

```text
// --- start AI code ---
var i = 0;
while (i < 3) { print i; i = i + 1; }
while (i < 5) i = i + 1;
print i;
while (false) print missing;
print "done";
// --- end AI code ---
```

Expected standard output after the source echo:

```text
0.0
1.0
2.0
5.0
done
```

Actual standard output after the source echo:

```text
0.0
1.0
2.0
5.0
done
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 6: For loop and initializer scope

File: [for_basic.plx](../test/lab6/for_basic.plx)

Purpose: Run the standard counting loop with a single-statement body, then verify restoration of the outer variable.

Source input:

```text
// --- start AI code ---
var i = "outer";
for (var i = 0; i < 3; i = i + 1) print i;
print i;
for (var j = 0; false; j = j + 1) print missing;
print "done";
// --- end AI code ---
```

Expected standard output after the source echo:

```text
0.0
1.0
2.0
outer
done
```

Actual standard output after the source echo:

```text
0.0
1.0
2.0
outer
done
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 7: Expression initializer and omitted clauses

File: [for_optional_clauses.plx](../test/lab6/for_optional_clauses.plx)

Purpose: Support assignment initializers and omitted initializer/increment; execute increment after the body.

Source input:

```text
// --- start AI code ---
var i = 99;
for (i = 0; i < 2; i = i + 1) { print i; }
print i;
for (; i < 4;) { print i; i = i + 1; }
print i;
// --- end AI code ---
```

Expected standard output after the source echo:

```text
0.0
1.0
2.0
2.0
3.0
4.0
```

Actual standard output after the source echo:

```text
0.0
1.0
2.0
2.0
3.0
4.0
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 8: Omitted condition

File: [for_omitted_condition.plx](../test/lab6/for_omitted_condition.plx)

Purpose: An omitted condition becomes true. A deliberate undefined-variable error after three iterations stops this otherwise unbounded loop without requiring break.

Source input:

```text
// --- start AI code ---
var count = 0;
for (;;) {
    print count;
    count = count + 1;
    if (count == 3) print stop_here;
}
// --- end AI code ---
```

Expected standard output after the source echo:

```text
0.0
1.0
2.0
```

Actual standard output after the source echo:

```text
0.0
1.0
2.0
```

Expected standard error:

```text
[Line: 6] Error: Undefined variable 'stop_here'.
```

Actual standard error:

```text
[Line: 6] Error: Undefined variable 'stop_here'.
```

Result: **Pass.**

### Test 9: Nested loops and if body

File: [nested_loops.plx](../test/lab6/nested_loops.plx)

Purpose: Exercise nested desugared for loops and conditional bodies, including scope for each loop variable.

Source input:

```text
// --- start AI code ---
for (var i = 0; i < 2; i = i + 1) {
    for (var j = 0; j < 2; j = j + 1)
        if (i == j) print i * 10 + j;
}
// --- end AI code ---
```

Expected standard output after the source echo:

```text
0.0
11.0
```

Actual standard output after the source echo:

```text
0.0
11.0
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 10: Loop variable is local

File: [for_scope_error.plx](../test/lab6/for_scope_error.plx)

Purpose: Reading an initializer variable after the loop must fail.

Source input:

```text
// --- start AI code ---
for (var local = 0; local < 1; local = local + 1) print local;
print local;
// --- end AI code ---
```

Expected standard output after the source echo:

```text
0.0
```

Actual standard output after the source echo:

```text
0.0
```

Expected standard error:

```text
[Line: 3] Error: Undefined variable 'local'.
```

Actual standard error:

```text
[Line: 3] Error: Undefined variable 'local'.
```

Result: **Pass.**

### Test 11: Logical precedence, chains, and operand values

File: [logical_operators.plx](../test/lab6/logical_operators.plx)

Purpose: Use both logical operators in one expression; distinguish precedence from parentheses and verify operand-valued results.

Source input:

```text
// --- start AI code ---
print true or false and false;
print (true or false) and false;
print true and true and false;
print false or false or true;
print 2 < 3 and 4 == 4;
print nil or "fallback";
print "left" and 42;
print 0 or "wrong";
print !0;
// --- end AI code ---
```

Expected standard output after the source echo:

```text
true
false
false
true
true
fallback
42.0
0.0
false
```

Actual standard output after the source echo:

```text
true
false
false
true
true
fallback
42.0
0.0
false
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 12: Short-circuit evaluation and side effects

File: [short_circuit.plx](../test/lab6/short_circuit.plx)

Purpose: Skip undefined variables and division by zero when the left operand settles the result; evaluate required right operands exactly once.

Source input:

```text
// --- start AI code ---
print false and missing;
print true or missing;
print false and (1 / 0);
print true or (1 / 0);
var n = 0;
false and (n = n + 1);
true or (n = n + 1);
print n;
true and (n = n + 1);
false or (n = n + 1);
print n;
// --- end AI code ---
```

Expected standard output after the source echo:

```text
false
true
false
true
0.0
2.0
```

Actual standard output after the source echo:

```text
false
true
false
true
0.0
2.0
```

Expected standard error:

None.

Actual standard error:

None.

Result: **Pass.**

### Test 13: if missing opening parenthesis

File: [if_missing_open.plx](../test/lab6/if_missing_open.plx)

Purpose: Report the missing opening parenthesis and prevent execution.

Source input:

```text
// --- start AI code ---
if false) print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected '(' after if.
```

Actual standard error:

```text
[Line: 2] Error: Expected '(' after if.
```

Result: **Pass.**

### Test 14: if missing closing parenthesis

File: [if_missing_close.plx](../test/lab6/if_missing_close.plx)

Purpose: Report the missing closing parenthesis and prevent execution.

Source input:

```text
// --- start AI code ---
if (false print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected ')' after expression.
```

Actual standard error:

```text
[Line: 2] Error: Expected ')' after expression.
```

Result: **Pass.**

### Test 15: while missing opening parenthesis

File: [while_missing_open.plx](../test/lab6/while_missing_open.plx)

Purpose: Report the missing opening parenthesis and prevent execution.

Source input:

```text
// --- start AI code ---
while false) print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected '(' after while.
```

Actual standard error:

```text
[Line: 2] Error: Expected '(' after while.
```

Result: **Pass.**

### Test 16: while missing closing parenthesis

File: [while_missing_close.plx](../test/lab6/while_missing_close.plx)

Purpose: Report the missing closing parenthesis and prevent execution.

Source input:

```text
// --- start AI code ---
while (false print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected ')' after expression.
```

Actual standard error:

```text
[Line: 2] Error: Expected ')' after expression.
```

Result: **Pass.**

### Test 17: for missing opening parenthesis

File: [for_missing_open.plx](../test/lab6/for_missing_open.plx)

Purpose: Report the missing opening parenthesis and prevent execution.

Source input:

```text
// --- start AI code ---
for false) print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected '(' after for.
```

Actual standard error:

```text
[Line: 2] Error: Expected '(' after for.
```

Result: **Pass.**

### Test 18: for missing closing parenthesis

File: [for_missing_close.plx](../test/lab6/for_missing_close.plx)

Purpose: Report the missing closing parenthesis and prevent execution.

Source input:

```text
// --- start AI code ---
for (; false; 1 print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected closing ')'
```

Actual standard error:

```text
[Line: 2] Error: Expected closing ')'
```

Result: **Pass.**

### Test 19: For condition separator

File: [for_missing_separator.plx](../test/lab6/for_missing_separator.plx)

Purpose: Require the second semicolon even with an omitted initializer.

Source input:

```text
// --- start AI code ---
for (; true) print 1;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected ';' after expression.
```

Actual standard error:

```text
[Line: 2] Error: Expected ';' after expression.
```

Result: **Pass.**

### Test 20: Missing logical operand

File: [logical_missing_operand.plx](../test/lab6/logical_missing_operand.plx)

Purpose: Require a right operand after and.

Source input:

```text
// --- start AI code ---
print true and ;
// --- end AI code ---
```

Expected standard output after the source echo:

None.

Actual standard output after the source echo:

None.

Expected standard error:

```text
[Line: 2] Error: Expected expression.
```

Actual standard error:

```text
[Line: 2] Error: Expected expression.
```

Result: **Pass.**

## Known limitations

- `break` and `continue` are not implemented. The lab's `break` feature is optional extra credit; no extra credit is claimed here.
- File mode returns status zero for language errors. The test runner checks stderr and output, rather than treating zero status alone as success.
- Diagnostics include line numbers but not column numbers. An omitted delimiter can produce additional diagnostics during recovery on more complex malformed inputs.
- The reused AST printer remains in `src/` and supports older expression nodes; normal execution does not print the AST or require it to handle control-flow nodes.

## AI assistance

AI assistance was used for implementation guidance, code review, the Lab 6 test inputs and runner, and report preparation. Generated Python and PLox test code is enclosed in the appropriate `# --- start AI code ---` / `# --- end AI code ---` or `// --- start AI code ---` / `// --- end AI code ---` comments. The expected-output manifest was also AI-generated. The parsing-code excerpt preserves the existing implementation's attribution comments. Results were captured from the saved implementation without changing its source.
