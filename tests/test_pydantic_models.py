import pytest
from pydantic import ValidationError

from decide.generators.pydantic_models import generate_pydantic
from decide.parser import parse

SOURCE = """decision CommandGuard {
  input { command: string }
  risk_level: choice(safe, risky, destructive)
  deletes_files: prob
  severity: score(0..1)
}"""


def load(text=SOURCE):
    code = generate_pydantic(parse(text))
    namespace = {"__name__": "generated_models"}
    exec(code, namespace)
    return namespace


def test_generated_code_compiles():
    compile(generate_pydantic(parse(SOURCE)), "generated", "exec")


def test_good_answer_passes():
    m = load()["CommandGuard"](risk_level="risky", deletes_files=0.2, severity=0.5)
    assert m.risk_level == "risky"


def test_bad_choice_rejected():
    with pytest.raises(ValidationError):
        load()["CommandGuard"](risk_level="scary", deletes_files=0.2, severity=0.5)


def test_out_of_range_rejected():
    with pytest.raises(ValidationError):
        load()["CommandGuard"](risk_level="safe", deletes_files=1.7, severity=0.5)


def test_missing_field_rejected():
    with pytest.raises(ValidationError):
        load()["CommandGuard"](risk_level="safe", deletes_files=0.2)


def test_extra_field_rejected():
    with pytest.raises(ValidationError):
        load()["CommandGuard"](
            risk_level="safe", deletes_files=0.2, severity=0.5, note="hi"
        )


def test_input_model_generated():
    ns = load()
    assert ns["CommandGuardInput"](command="ls -la").command == "ls -la"


def test_other_types_and_custom_range():
    ns = load("decision A { s: score(1..5) b: bool t: string }")
    assert ns["A"](s=3, b=True, t="x").s == 3
    with pytest.raises(ValidationError):
        ns["A"](s=6, b=True, t="x")
