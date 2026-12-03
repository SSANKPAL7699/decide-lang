from decide.parser import parse
from decide.checker import check


def errors_for(text):
    return [str(e) for e in check(parse(text))]


def test_valid_program_has_no_errors():
    text = """decision A {
      input { command: string }
      risk: choice(safe, risky)
      p: prob
      s: score(0..1)
    }"""
    assert errors_for(text) == []


def test_duplicate_decision():
    errs = errors_for("decision A { x: prob } decision A { y: prob }")
    assert any("duplicate decision" in e for e in errs)


def test_duplicate_field():
    errs = errors_for("decision A { x: prob x: bool }")
    assert any("duplicate field 'x'" in e for e in errs)


def test_unknown_type():
    errs = errors_for("decision A { x: banana }")
    assert any("unknown type 'banana'" in e for e in errs)


def test_duplicate_choice_option():
    errs = errors_for("decision A { x: choice(a, b, a) }")
    assert any("duplicate option 'a'" in e for e in errs)


def test_bad_score_range():
    errs = errors_for("decision A { x: score(1..0) }")
    assert any("low < high" in e for e in errs)


def test_no_output_fields():
    errs = errors_for("decision A { input { x: string } }")
    assert any("no output fields" in e for e in errs)