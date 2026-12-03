import pytest

from decide.generators.json_schema import generate_schemas
from decide.parser import parse
from decide.runtime import extract_json, run_decision

SCHEMA = generate_schemas(parse("decision D { risk: choice(safe, risky) p: prob }"))["D"]
GOOD = '{"risk": "safe", "p": 0.1}'
FENCE = "`" * 3


def fake_llm(replies):
    prompts = []

    def llm(prompt, schema):
        prompts.append(prompt)
        return replies[len(prompts) - 1]

    llm.prompts = prompts
    return llm


def test_extract_plain_json():
    assert extract_json(GOOD) == {"risk": "safe", "p": 0.1}


def test_extract_json_in_code_fence():
    assert extract_json(f"{FENCE}json\n{GOOD}\n{FENCE}") == {"risk": "safe", "p": 0.1}


def test_extract_json_with_extra_words():
    assert extract_json(f"Sure! Here you go: {GOOD} Hope that helps.") == {
        "risk": "safe",
        "p": 0.1,
    }


def test_extract_no_json_raises():
    with pytest.raises(ValueError):
        extract_json("I think it is safe.")


def test_success_on_first_try():
    result = run_decision(fake_llm([GOOD]), "D", SCHEMA, {})
    assert result.ok
    assert result.attempts == 1
    assert result.value == {"risk": "safe", "p": 0.1}


def test_retry_after_unparseable_reply():
    llm = fake_llm(["it looks safe to me", GOOD])
    result = run_decision(llm, "D", SCHEMA, {})
    assert result.ok
    assert result.attempts == 2
    assert len(result.errors) == 1
    assert "previous reply was invalid" in llm.prompts[1]


def test_retry_after_wrong_value():
    llm = fake_llm(['{"risk": "scary", "p": 0.1}', GOOD])
    result = run_decision(llm, "D", SCHEMA, {})
    assert result.ok
    assert result.attempts == 2


def test_gives_up_after_max_attempts():
    result = run_decision(fake_llm(["bad", "bad", "bad"]), "D", SCHEMA, {})
    assert not result.ok
    assert result.value is None
    assert result.attempts == 3
    assert len(result.errors) == 3


def test_prompt_contains_the_input():
    llm = fake_llm([GOOD])
    run_decision(llm, "D", SCHEMA, {"command": "ls -la"})
    assert "ls -la" in llm.prompts[0]
