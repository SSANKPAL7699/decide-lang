import pytest
from decide.parser import parse, ParseError

SOURCE = """decision CommandGuard {
  input { command: string }
  risk_level: choice(safe, risky, destructive)
  deletes_files: prob
  severity: score(0..1)
}"""


def test_parse_decision():
    program = parse(SOURCE)
    assert len(program.decisions) == 1
    d = program.decisions[0]
    assert d.name == "CommandGuard"
    assert [f.name for f in d.inputs] == ["command"]
    assert [f.name for f in d.fields] == ["risk_level", "deletes_files", "severity"]


def test_choice_options():
    t = parse(SOURCE).decisions[0].fields[0].type
    assert t.name == "choice"
    assert t.options == ["safe", "risky", "destructive"]


def test_score_range():
    t = parse(SOURCE).decisions[0].fields[2].type
    assert t.name == "score"
    assert t.low == 0.0
    assert t.high == 1.0


def test_multiple_decisions():
    program = parse("decision A { x: prob } decision B { y: bool }")
    assert [d.name for d in program.decisions] == ["A", "B"]


def test_missing_brace():
    with pytest.raises(ParseError):
        parse("decision Foo { a: prob")


def test_missing_colon():
    with pytest.raises(ParseError):
        parse("decision Foo { a prob }")