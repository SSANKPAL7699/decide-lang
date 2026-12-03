from dataclasses import dataclass


class LexError(Exception):
    pass


@dataclass
class Token:
    kind: str    # what type of piece it is, e.g. IDENT, NUMBER
    value: str   # the actual text
    line: int    # which line it was on
    col: int     # which column it started at


KEYWORDS = {
    "decision": "DECISION",
    "input": "INPUT",
}

SYMBOLS = {
    "{": "LBRACE",
    "}": "RBRACE",
    "(": "LPAREN",
    ")": "RPAREN",
    ":": "COLON",
    ",": "COMMA",
}


def lex(text: str) -> list[Token]:
    tokens = []
    i, line, col = 0, 1, 1
    n = len(text)

    while i < n:
        ch = text[i]

        if ch == "\n":                      # new line
            i += 1
            line += 1
            col = 1
        elif ch in " \t\r":                 # skip spaces
            i += 1
            col += 1
        elif ch == "#":                     # comment: skip to end of line
            while i < n and text[i] != "\n":
                i += 1
        elif text.startswith("..", i):      # the range symbol
            tokens.append(Token("DOTDOT", "..", line, col))
            i += 2
            col += 2
        elif ch in SYMBOLS:                 # { } ( ) : ,
            tokens.append(Token(SYMBOLS[ch], ch, line, col))
            i += 1
            col += 1
        elif ch.isdigit() or (ch == "-" and i + 1 < n and text[i + 1].isdigit()):
            start, start_col = i, col       # a number like 0, 1, 0.5, -1
            i += 1
            col += 1
            while i < n and text[i].isdigit():
                i += 1
                col += 1
            if i + 1 < n and text[i] == "." and text[i + 1].isdigit():
                i += 1
                col += 1
                while i < n and text[i].isdigit():
                    i += 1
                    col += 1
            tokens.append(Token("NUMBER", text[start:i], line, start_col))
        elif ch.isalpha() or ch == "_":     # a word
            start, start_col = i, col
            while i < n and (text[i].isalnum() or text[i] == "_"):
                i += 1
                col += 1
            word = text[start:i]
            tokens.append(Token(KEYWORDS.get(word, "IDENT"), word, line, start_col))
        else:
            raise LexError(f"line {line}, col {col}: unexpected character {ch!r}")

    tokens.append(Token("EOF", "", line, col))
    return tokens