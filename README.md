# lexical-analyzer01

# NFA-Based Lexical Analyzer in Python

**Course:** Compilation
**Topic:** Building a lexical analyzer from a hand-written NFA
**Language:** Python 3 (no `re` module, no classes)

---

## Table of Contents

1. Introduction
2. Goals
3. Project Structure
4. Key Concepts
5. How the Code Works
6. Input and Output
7. Example Run
8. Notes and Limitations
9. Conclusion

---

## 1. Introduction

A compiler begins by turning raw text into small meaningful pieces. This job belongs to the **lexical analyzer** (or scanner). It reads the program one character at a time, groups characters into **tokens**, skips what is not needed, and reports what it cannot understand.

This project builds such a scanner using a **Non-Deterministic Finite Automaton (NFA)**. All states and transitions are written by hand with simple `if` / `elif` tests. No regular-expression library and no object-oriented code are used, so every step of the recognition is visible.

## 2. Goals

- Understand what a scanner does inside a compiler.
- Represent token rules as states and transitions.
- See how an NFA can follow several possibilities at once.
- Apply the **longest match** rule.
- Report invalid characters with their line and column.
- Produce statistics about the recognized tokens.

## 3. Project Structure

```text
lexical-analyzer/
├── lexer.py
└── README.md
```

| File | Role |
|---|---|
| `lexer.py` | The complete scanner: NFA definition, tokenizer, and a test program. |
| `README.md` | This documentation. |

## 4. Key Concepts

**Lexeme:** the exact text found in the source, such as `while` or `2.5`.

**Token:** the category given to a lexeme.

| Lexeme | Token |
|---|---|
| `int` | KEYWORD |
| `x` | IDENTIFIER |
| `=` | ASSIGNMENT |
| `10` | INTEGER |
| `2.5` | REAL |
| `>=` | OPERATOR |
| `;` | SEPARATOR |

**Regular expression:** a written description of the shape of a token, for example `digit+`.

**NFA:** a machine made of states and transitions, where one character may lead to several states at the same time. A word is accepted when at least one path ends in a final state.

**Regex vs NFA:** a regex *describes* a token, while an NFA *recognizes* it step by step. They describe the same family of languages, and a regex can be converted into an NFA.

**Lexical error:** a character that no rule accepts, such as `@`.

## 5. How the Code Works

### 5.1 Keywords

```python
KEYWORDS = ["if", "else", "while", "int", "float"]
```

Keywords have the same shape as identifiers. The scanner first recognizes a word as an IDENTIFIER, then checks this list. If the word is found, its type becomes KEYWORD.

### 5.2 Start states

```python
START_STATES = [1, 3, 7, 10, 12, 15, 18, 20, 23, 25]
```

The NFA is made of ten small automata, one per token family. Conceptually, a global start state has an epsilon move to the first state of each of them. Here this is simulated by starting the scan in **all ten start states together**.

| States | Recognizes |
|---|---|
| 1 → 2 | Identifiers |
| 3 → 4 → 5 → 6 | Integers and reals |
| 7 → 8 → 9 | `//` comments |
| 10 → 11 | `+ - * /` |
| 12 → 13 → 14 | `<`, `>`, `<=`, `>=` |
| 15 → 16 → 17 | `!=` |
| 18 → 19 | `=` |
| 20 → 21 → 22 | `==` |
| 23 → 24 | `; , ( ) { }` |
| 25 → 26 | Whitespace |

### 5.3 Helper functions

`is_letter(c)` accepts letters and `_`. `is_digit(c)` accepts `0` to `9`. They keep the transition code short and readable.

### 5.4 The transition function

```python
def move(state, c):
```

This function **is** the NFA. Given a state and a character, it returns the list of reachable states. An empty list means the path is dead.

For example, state 4 (after digits) reacts like this:

```text
digit -> 4     (still reading the integer)
'.'   -> 5     (a real number may begin)
other -> []    (dead end)
```

### 5.5 Final states

```python
def token_type_of(state):
```

Returns the token type if the state is final, or an empty string otherwise.

| Final states | Type |
|---|---|
| 2 | IDENTIFIER |
| 4 | INTEGER |
| 6 | REAL |
| 9 | COMMENT |
| 11, 13, 14, 17, 22 | OPERATOR |
| 19 | ASSIGNMENT |
| 24 | SEPARATOR |
| 26 | WHITESPACE |

### 5.6 Simulating the NFA: `next_token`

```python
def next_token(text, start):
```

1. Begin with the list `current` holding all start states.
2. For each character, compute the set of new states from every current state, without duplicates.
3. After each step, if any current state is final, remember its type and the position (**last accepted**).
4. Stop when no state is alive or the text ends.
5. Return the remembered type and end position.

Remembering the last accepted position is what implements the **longest match** rule.

> **Why non-deterministic?** After reading `=`, the scanner is in state 19 (assignment) and state 21 (the first half of `==`) at once. A second `=` keeps only state 21 → 22, giving `==`. Any other character leaves the match at 19, giving `=`.

### 5.7 The main loop: `analyze`

```python
def analyze(text):
```

- Calls `next_token` at the current position.
- If nothing matched, it records a lexical error with line and column and moves one character forward.
- If something matched, it takes the lexeme, converts IDENTIFIER to KEYWORD when needed, and stores `(type, lexeme, line)`. WHITESPACE and COMMENT are dropped.
- Updates `line` and `col`: a newline increases the line and resets the column to 1.

### 5.8 Statistics

A plain dictionary counts the tokens of each type. The report prints the total and each type in alphabetical order.

## 6. Input and Output

**Input:** a Python string, defined in the `source` variable at the end of `lexer.py`.

**Output:** the function returns two lists.

```python
tokens, errors = analyze(source)
```

| Result | Content |
|---|---|
| `tokens` | Tuples `(type, lexeme, line)` |
| `errors` | Text messages with line and column |

The program prints three sections: `TOKENS`, `LEXICAL ERRORS`, and `STATISTICS`.

## 7. Example Run

```bash
python lexer.py
```

Test input:

```c
int x = 10; // initialize x
float y = 2.5;
while (x >= 0) { x = x - 1; }
if (x != y) y = y / 2;
z = x @ 3;
```

Expected result:

```text
LEXICAL ERRORS:
  Lexical error: invalid character '@' at line 5, column 7

STATISTICS:
  Total tokens: 41
  ASSIGNMENT : 5
  IDENTIFIER : 11
  INTEGER : 5
  KEYWORD : 4
  OPERATOR : 4
  REAL : 1
  SEPARATOR : 11
```

The comment on line 1 is recognized but not counted. The only error is the `@` character.

## 8. Notes and Limitations

- **Real numbers:** `3.` produces the INTEGER `3`, then an error for the lone `.`.
- **Numbers followed by letters:** `1abc` gives INTEGER `1` then IDENTIFIER `abc`. No special error is raised.
- **Leading zeros:** `010` is accepted as an INTEGER.
- **Columns:** the column is stored only in error messages, not inside token tuples.
- **Small automata:** each mini automaton is deterministic by itself. The non-determinism comes from running them all in parallel.

## 9. Conclusion

This scanner shows the full path from rules to recognition: token families become small automata, a transition function defines their behavior, and a simulation that tracks a set of states finds the longest valid lexeme. Writing it without `re` makes the roles of states, final states, and non-determinism clear.