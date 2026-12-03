import pytest
from decide.lexer import lex, LexError


def kinds(text):
    return [t.kind for t in lex(text)]


def test_simple_field():
    assert kinds("risk: choice(safe, risky)") == [
        "IDENT", "COLON", "IDENT", "LPAREN", "IDENT", "COMMA", "IDENT", "RPAREN", "EOF"
    ]


def test_range():
    assert kinds("score(0..1)") == [
        "IDENT", "LPAREN", "NUMBER", "DOTDOT", "NUMBER", "RPAREN", "EOF"
    ]


def test_keyword():
    assert kinds("decision Foo {}") == ["DECISION", "IDENT", "LBRACE", "RBRACE", "EOF"]


def test_bad_character():
    with pytest.raises(LexError):
        lex("a @ b")