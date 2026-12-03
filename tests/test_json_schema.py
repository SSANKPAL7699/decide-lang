import jsonschema
import pytest

from decide.generators.json_schema import generate_schemas
from decide.parser import parse

SOURCE = """decision CommandGuard {
  input { command: string }
  risk_level: choice(safe, risky, destructive)
  deletes_files: prob
  severity: score(0..1)
}"""


def schema():
    return generate_schemas(parse(SOURCE))["CommandGuard"]


def test_properties():
    s = schema()
    assert s["properties"]["risk_level"] == {
        "type": "string",
        "enum": ["safe", "risky", "destructive"],
    }
    assert s["properties"]["deletes_files"] == {
        "type": "number", "minimum": 0, "maximum": 1,
    }
    assert s["properties"]["severity"] == {
        "type": "number", "minimum": 0, "maximum": 1,
    }


def test_required_and_no_extras():
    s = schema()
    assert s["required"] == ["risk_level", "deletes_files", "severity"]
    assert s["additionalProperties"] is False


def test_inputs_are_not_in_output_schema():
    assert "command" not in schema()["properties"]


def test_custom_score_range_and_other_types():
    program = parse("decision A { s: score(1..5) b: bool t: string }")
    s = generate_schemas(program)["A"]
    assert s["properties"]["s"] == {"type": "number", "minimum": 1, "maximum": 5}
    assert s["properties"]["b"] == {"type": "boolean"}
    assert s["properties"]["t"] == {"type": "string"}


def test_good_answer_passes_validation():
    answer = {"risk_level": "risky", "deletes_files": 0.2, "severity": 0.5}
    jsonschema.validate(answer, schema())


def test_bad_answers_are_rejected():
    bad_choice = {"risk_level": "scary", "deletes_files": 0.2, "severity": 0.5}
    out_of_range = {"risk_level": "safe", "deletes_files": 1.7, "severity": 0.5}
    missing_field = {"risk_level": "safe", "deletes_files": 0.2}
    for bad in (bad_choice, out_of_range, missing_field):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema())
