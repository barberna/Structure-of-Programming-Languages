# CIS 343 Variables Lab 5

Language Name: PLox

## Variable and Block Grammar

```text
program     -> declaration* EOF ;
declaration -> varDecl | statement ;
varDecl     -> "var" IDENTIFIER ( "=" expression )? ";" ;
statement   -> exprStmt | printStmt | block ;
exprStmt    -> expression ";" ;
printStmt   -> "print" expression ";" ;
block       -> "{" declaration* "}" ;
expression  -> assignment ;
assignment  -> IDENTIFIER "=" assignment | equality ;
primary     -> NUMBER | STRING | "true" | "false" | "nil"
             | IDENTIFIER | "(" expression ")" ;
```

The arithmetic, comparison, and equality rules carry over from the previous lab. Assignment has lower precedence than equality and associates to the right. The parser first parses the left side as an equality expression. When it encounters a single equals sign, it checks that the left side is a bare variable reference before parsing the right side. Both a program and a block can contain zero or more declarations, including ordinary statements.

## Design choices relative to Lox

- **Access before declaration.** A read searches the active scopes at runtime. If none contains the name, PLox reports an undefined variable error. Declarations take effect when executed, so a declaration later in the same scope does not make the name available earlier.
- **Missing initializer.** A declaration such as `var x;` creates a binding with Python `None`, which PLox displays as `nil`. The name is defined and compares equal to the `nil` literal.
- **Redeclaration.** A second declaration of the same name in the current scope replaces its previous value. A declaration in a nested block creates a binding in that block and shadows the outer name until the block ends.
- **Assignment.** Assignment updates the nearest active binding and returns the assigned value. If the name is absent in every active scope, assignment reports an undefined variable error. For example, `a = b = 4;` assigns to `b` first and then to `a`, assuming both names already exist.

### AST and execution

The scanner produces one token list. `ProgramParser` creates a `TokenStream` and shares it with the expression, print, and variable parsers. The parser produces a `VariableDecl` for a declaration, a `VariableExpression` for a read, an `Assignment` for an update, and a `BlockStmt` containing a list of nodes for a block. The variable nodes keep the original name token so the evaluator can use the lexeme as the key and the token's line for diagnostics.

The evaluator starts with one dictionary for globals. It pushes an empty dictionary when entering a block and pops it in a `finally` clause, including when execution raises an error. Declarations write to the last dictionary. Reads and assignments search from the last dictionary back to the global one. They check whether the key exists, so a local variable holding `nil` still shadows an outer variable. One evaluator serves the whole prompt session, so globals persist between input lines.

## Panic-Mode Error Recovery

After reporting a parse error, recovery skips tokens up to a statement boundary. It consumes a semicolon, leaves `print` or `var` for the next declaration, and stops at EOF. Inside a block it also stops before `}` so the block parser can consume the closing brace. At the top level a stray `}` produces an expression error and recovery can continue.

Successfully parsed statements still execute after syntax errors. An undefined variable is a runtime error and stops execution of the remaining statements in the current input. In interactive mode, the next input can still run.

## Dependency/setup instructions

Python 3.10 or newer is required for `match/case`. No third-party packages are required. These results were verified with Python 3.12.14. From the repository root, run:

```powershell
python --version
python src/plox.py test/lab5/variables.plx
python src/plox.py test/lab5/scope.plx
python src/plox.py test/lab5/assignment_scope.plx
python src/plox.py test/lab5/syntax_errors.plx
python src/plox.py test/lab5/undefined_read.plx
python src/plox.py test/lab5/undefined_assignment.plx
```

If the terminal is already in `src`, use `python plox.py ../test/lab5/scope.plx` and substitute the filename for the other tests. Start interactive mode from the repository root with `python src/plox.py`. The prompt accepts one line at a time. A block entered at the prompt must fit on one line. Use a file for multiline input and Ctrl+C to exit the prompt.

## Testing

The input files are under `test/lab5/`. PLox echoes each source file before executing it. The standard output below shows the statement results after the source echo. Errors are listed separately because the terminal can interleave standard output and standard error.

### Test 1: Variable declaration, access, and assignment

File: [variables.plx](../test/lab5/variables.plx)

Purpose: Verify initialization, a read, reassignment, the default `nil` value, and redeclaration.

Source input:

```text
var count = 5;
print count;
count = count + 2;
print count;
var empty;
print empty;
print empty == nil;
var count = 10;
print count;
```

Expected and actual standard output after the source echo:

```text
5.0
7.0
nil
true
10.0
```

Expected and actual standard error: none.

Result: **Pass.** The assignment updates `count` from `5.0` to `7.0`, the omitted initializer produces `nil`, and the later declaration replaces the value of `count`.

### Test 2: Nested block scope

File: [scope.plx](../test/lab5/scope.plx)

Purpose: Run the lab's textbook example and verify that each read uses the nearest active binding.

Source input:

```text
var a = "global a";
var b = "global b";
var c = "global c";
{
  var a = "outer a";
  var b = "outer b";
  {
    var a = "inner a";
    print a;
    print b;
    print c;
  }
  print a;
  print b;
  print c;
}
print a;
print b;
print c;
```

Expected and actual standard output after the source echo:

```text
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

Expected and actual standard error: none.

Result: **Pass.** The first three reads happen in the innermost block. It defines `a`, finds `b` in the enclosing block, and finds `c` globally. After the innermost block exits, the next three reads use `a` and `b` from the enclosing block and `c` from global scope. The final three reads happen after both blocks exit and use the global bindings.

### Test 3: Assignment across scopes

File: [assignment_scope.plx](../test/lab5/assignment_scope.plx)

Source input:

```text
var x = 1;
{ x = 2; }
print x;
{
  var x;
  print x == nil;
  x = 3;
  print x;
}
print x;
```

Expected and actual standard output after the source echo:

```text
2.0
true
3.0
2.0
```

Expected and actual standard error: none.

Result: **Pass.** The first block updates the global `x`. The second block declares a local `x` with value `nil` and updates that local binding to `3.0`. After the second block exits, the global value is still `2.0`.

### Test 4: Syntax errors and panic-mode recovery

File: [syntax_errors.plx](../test/lab5/syntax_errors.plx)

Source input:

```text
}
var = 1;
var missing_equals 1;
var missing_value = ;
var missing_semicolon = 1
print 8;
(1 + 2) = 4;
print 9;
{
  print 10;
```

Expected and actual standard output after the source echo:

```text
8.0
9.0
```

Actual standard error:

```text
[Line: 1] Error: Expected expression.
[Line: 2] Error: Expected Identifier after var declaration.
[Line: 3] Error: Expected '=' before var value declaration.
[Line: 4] Error: Expected expression after '='.
[Line: 6] Error: Expected ';' after expression.
[Line: 7] Error: Invalid assignment target.
[Line: 11] Error: Exepcted '}' to close block
```

Result: **Pass.** The seven expected errors were reported in one run. PLox diagnosed the stray closing brace, malformed declarations, invalid assignment target, and missing closing brace. The output `8.0` and `9.0` confirms that recovery reached later valid statements. The missing semicolon points to line 6 because the next token is the `print` on that line. The final diagnostic is on line 11 because the file ends with a newline and the parser detects the missing brace at EOF. The spelling in the final diagnostic matches the current program.

### Test 5: Undefined variable errors

Files: [undefined_read.plx](../test/lab5/undefined_read.plx) and [undefined_assignment.plx](../test/lab5/undefined_assignment.plx)

Source input for a read before declaration:

```text
print later;
var later = 1;
```

Expected and actual standard error:

```text
[Line: 1] Error: Undefined variable 'later'.
```

Source input for an assignment before declaration:

```text
missing = 2;
```

Expected and actual standard error:

```text
[Line: 1] Error: Undefined variable 'missing'.
```

Result: **Pass.** Both runs report the undefined name and produce no statement output after the source echo.

## Known limitations

- Diagnostics include line numbers. A missing token at EOF can be reported on the line after the last statement.
- A stray closing brace currently gets the generic `Expected expression.` diagnostic. The missing closing brace diagnostic contains a spelling error.
- File mode currently returns exit status zero for language errors. Check standard error when testing an invalid program.

## AI assistance

AI assistance was used for implementation guidance, code review, testing, and report preparation. The examples and captured output were checked against the saved interpreter. The lab requires AI-generated code to be marked in the implementation with `# --- start AI code ---` and `# --- end AI code ---`.
