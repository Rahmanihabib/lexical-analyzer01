# ============================================================
#  Simple Lexical Analyzer built on an NFA (no regex, no classes)
# ============================================================

KEYWORDS = ["if", "else", "while", "int", "float"]

# The NFA has one "mini automaton" per token type.
# An epsilon move from the big start state goes to the start
# state of each mini automaton. So we begin in ALL of them.
START_STATES = [1, 3, 7, 10, 12, 15, 18, 20, 23, 25]


# ---------- Helper functions ----------
def is_letter(c):
    return ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_"


def is_digit(c):
    return "0" <= c <= "9"


# ---------- The NFA transitions ----------
# move(state, c) returns the LIST of states we can reach
# from 'state' when we read the character c.
# An empty list [] means: no transition (dead end).
def move(state, c):
    # --- Identifier: 1 --letter--> 2 , 2 --letter/digit--> 2
    if state == 1:
        if is_letter(c):
            return [2]
    elif state == 2:
        if is_letter(c) or is_digit(c):
            return [2]

    # --- Numbers: 3 -digit-> 4 ; 4 -digit-> 4 ; 4 -.-> 5 ; 5 -digit-> 6 ; 6 -digit-> 6
    elif state == 3:
        if is_digit(c):
            return [4]
    elif state == 4:
        if is_digit(c):
            return [4]
        if c == ".":
            return [5]
    elif state == 5:
        if is_digit(c):
            return [6]
    elif state == 6:
        if is_digit(c):
            return [6]

    # --- Comment: 7 -/-> 8 -/-> 9 ; 9 -any char except newline-> 9
    elif state == 7:
        if c == "/":
            return [8]
    elif state == 8:
        if c == "/":
            return [9]
    elif state == 9:
        if c != "\n":
            return [9]

    # --- Single operators + - * / : 10 -> 11
    elif state == 10:
        if c in "+-*/":
            return [11]

    # --- < > <= >= : 12 -> 13 -=-> 14
    elif state == 12:
        if c == "<" or c == ">":
            return [13]
    elif state == 13:
        if c == "=":
            return [14]

    # --- != : 15 -!-> 16 -=-> 17
    elif state == 15:
        if c == "!":
            return [16]
    elif state == 16:
        if c == "=":
            return [17]

    # --- Assignment = : 18 -=-> 19
    elif state == 18:
        if c == "=":
            return [19]

    # --- Equal == : 20 -=-> 21 -=-> 22
    elif state == 20:
        if c == "=":
            return [21]
    elif state == 21:
        if c == "=":
            return [22]

    # --- Separators ; , ( ) { } : 23 -> 24
    elif state == 23:
        if c in ";,(){}":
            return [24]

    # --- Whitespace: 25 -> 26 , 26 loops
    elif state == 25:
        if c in " \t\n\r":
            return [26]
    elif state == 26:
        if c in " \t\n\r":
            return [26]

    return []  # no transition


# ---------- Final (accepting) states ----------
def token_type_of(state):
    if state == 2:
        return "IDENTIFIER"
    if state == 4:
        return "INTEGER"
    if state == 6:
        return "REAL"
    if state == 9:
        return "COMMENT"
    if state in [11, 13, 14, 17, 22]:
        return "OPERATOR"
    if state == 19:
        return "ASSIGNMENT"
    if state == 24:
        return "SEPARATOR"
    if state == 26:
        return "WHITESPACE"
    return ""  # not a final state


# ---------- Run the NFA from position 'start' ----------
# We keep a LIST of current states (that is the NFA idea).
# We continue as long as some state is alive, and remember
# the last position where we were in a final state (longest match).
def next_token(text, start):
    current = START_STATES[:]
    last_type = ""
    last_end = -1
    i = start
    while i < len(text) and len(current) > 0:
        c = text[i]
        new_states = []
        for s in current:
            for t in move(s, c):
                if t not in new_states:
                    new_states.append(t)
        current = new_states
        i = i + 1
        for s in current:
            if token_type_of(s) != "":
                last_type = token_type_of(s)
                last_end = i
    return last_type, last_end


# ---------- Main analysis ----------
def analyze(text):
    tokens = []
    errors = []
    pos = 0
    line = 1
    col = 1
    while pos < len(text):
        kind, end = next_token(text, pos)
        if end == -1:
            # no final state reached: invalid character
            lexeme = text[pos]
            errors.append("Lexical error: invalid character '" + lexeme +
                          "' at line " + str(line) + ", column " + str(col))
        else:
            lexeme = text[pos:end]
            if kind == "IDENTIFIER" and lexeme in KEYWORDS:
                kind = "KEYWORD"
            if kind != "WHITESPACE" and kind != "COMMENT":
                tokens.append((kind, lexeme, line))
        # update line and column
        for ch in lexeme:
            if ch == "\n":
                line = line + 1
                col = 1
            else:
                col = col + 1
        pos = pos + len(lexeme)
    return tokens, errors


# ---------- Test ----------
source = """int x = 10; // initialize x
float y = 2.5;
while (x >= 0) { x = x - 1; }
if (x != y) y = y / 2;
z = x @ 3;
"""

tokens, errors = analyze(source)

print("TOKENS:")
for t in tokens:
    print("  Line", t[2], ":", t[0], "->", t[1])

print("\nLEXICAL ERRORS:")
if len(errors) == 0:
    print("  None")
for e in errors:
    print(" ", e)

# statistics with a simple dictionary
stats = {}
for t in tokens:
    stats[t[0]] = stats.get(t[0], 0) + 1

print("\nSTATISTICS:")
print("  Total tokens:", len(tokens))
for name in sorted(stats):
    print(" ", name, ":", stats[name])