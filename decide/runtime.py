import json
import re
import urllib.request
from dataclasses import dataclass, field

import jsonschema


@dataclass
class RunResult:
    ok: bool
    value: dict | None
    attempts: int
    errors: list[str] = field(default_factory=list)
    raw_outputs: list[str] = field(default_factory=list)


def build_prompt(decision_name: str, schema: dict, inputs: dict) -> str:
    return (
        f"You are making a decision called {decision_name}.\n"
        f"Input:\n{json.dumps(inputs, indent=2)}\n\n"
        "Reply with ONLY a JSON object that matches this JSON Schema. "
        "No explanation, no markdown.\n"
        f"{json.dumps(schema, indent=2)}\n"
    )


def extract_json(text: str) -> dict:
    """Pull a JSON object out of the model's reply."""
    text = text.strip()
    fenced = re.search(r"`{3}(?:json)?\s*(.*?)`{3}", text, re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object found in the reply")
    return json.loads(text[start : end + 1])


def run_decision(llm, decision_name, schema, inputs, max_attempts=3) -> RunResult:
    """llm is any function: llm(prompt, schema) -> reply text."""
    base_prompt = build_prompt(decision_name, schema, inputs)
    prompt = base_prompt
    result = RunResult(ok=False, value=None, attempts=0)

    for _ in range(max_attempts):
        result.attempts += 1
        reply = llm(prompt, schema)
        result.raw_outputs.append(reply)
        try:
            value = extract_json(reply)
            jsonschema.validate(value, schema)
        except (ValueError, jsonschema.ValidationError) as e:
            message = getattr(e, "message", str(e))
            result.errors.append(message)
            prompt = (
                base_prompt
                + f"\nYour previous reply was invalid: {message}\n"
                "Try again and reply with only valid JSON.\n"
            )
            continue
        result.ok = True
        result.value = value
        return result

    return result


def ollama_llm(model: str = "llama3.2", host: str = "http://localhost:11434"):
    """Returns a function that sends the prompt to a local Ollama model."""

    def call(prompt: str, schema: dict | None = None) -> str:
        body = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0, "seed": 0},
        }
        if schema is not None:
            body["format"] = schema  # Ollama constrains the output to this schema
        request = urllib.request.Request(
            f"{host}/api/chat",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.loads(response.read())["message"]["content"]

    return call
