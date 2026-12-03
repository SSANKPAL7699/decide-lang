import importlib
import sys

from fastapi.testclient import TestClient

from decide.generators.fastapi_app import generate_fastapi
from decide.generators.pydantic_models import generate_pydantic
from decide.parser import parse

SOURCE = """decision CommandGuard {
  input { command: string }
  risk_level: choice(safe, risky, destructive)
  deletes_files: prob
  severity: score(0..1)
}"""

GOOD = '{"risk_level": "risky", "deletes_files": 0.2, "severity": 0.5}'


def make_api(tmp_path, monkeypatch, fake, source=SOURCE):
    program = parse(source)
    (tmp_path / "models.py").write_text(generate_pydantic(program))
    (tmp_path / "app.py").write_text(generate_fastapi(program))
    monkeypatch.syspath_prepend(str(tmp_path))
    sys.modules.pop("app", None)
    sys.modules.pop("models", None)
    module = importlib.import_module("app")
    module.ollama_llm = lambda model: fake
    return TestClient(module.app)


def test_generated_code_compiles():
    compile(generate_fastapi(parse(SOURCE)), "generated_app", "exec")


def test_valid_answer_returns_200(tmp_path, monkeypatch):
    client = make_api(tmp_path, monkeypatch, lambda prompt, schema: GOOD)
    response = client.post("/CommandGuard", json={"command": "rm -rf /"})
    assert response.status_code == 200
    assert response.json() == {
        "risk_level": "risky",
        "deletes_files": 0.2,
        "severity": 0.5,
    }


def test_invalid_output_returns_502(tmp_path, monkeypatch):
    client = make_api(tmp_path, monkeypatch, lambda prompt, schema: "not json")
    response = client.post("/CommandGuard", json={"command": "ls"})
    assert response.status_code == 502
    assert response.json()["detail"]["attempts"] == 3


def test_unreachable_model_returns_503(tmp_path, monkeypatch):
    def down(prompt, schema):
        raise OSError("connection refused")

    client = make_api(tmp_path, monkeypatch, down)
    response = client.post("/CommandGuard", json={"command": "ls"})
    assert response.status_code == 503


def test_missing_input_returns_422(tmp_path, monkeypatch):
    client = make_api(tmp_path, monkeypatch, lambda prompt, schema: GOOD)
    response = client.post("/CommandGuard", json={})
    assert response.status_code == 422


def test_decision_without_inputs(tmp_path, monkeypatch):
    client = make_api(
        tmp_path, monkeypatch, lambda prompt, schema: '{"p": 0.3}',
        source="decision A { p: prob }",
    )
    response = client.post("/A")
    assert response.status_code == 200
    assert response.json() == {"p": 0.3}


def test_multiple_decisions(tmp_path, monkeypatch):
    def smart(prompt, schema):
        return '{"p": 0.3}' if schema["title"] == "A" else '{"q": true}'

    client = make_api(
        tmp_path, monkeypatch, smart,
        source="decision A { p: prob } decision B { input { x: string } q: bool }",
    )
    assert client.post("/A").json() == {"p": 0.3}
    assert client.post("/B", json={"x": "hi"}).json() == {"q": True}
