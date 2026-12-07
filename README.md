# decide-lang

A small language and compiler for **typed LLM decisions**.

LLMs usually answer in free-form text, which programs then have to parse, and that
often breaks. With decide-lang you describe the answer you want once, with typed
fields. The compiler checks the description and generates the schema, validation
models and a web API, plus a runtime that validates model answers and retries
when they are invalid.

Built as a Master's Termination Project (SUNY Binghamton).

## Example

    decision CommandGuard {
      input { command: string }
      risk_level: choice(safe, risky, destructive)
      deletes_files: prob
      severity: score(0..1)
    }

Field types: `choice(a, b, c)`, `score(low..high)`, `prob` (0 to 1), `bool`, `string`.

## How it works

    .decide file -> lexer -> parser -> checker -> generators -> runtime

- **Lexer**: turns text into tokens with line and column numbers
- **Parser**: hand-written recursive descent, builds a syntax tree
- **Checker**: reports duplicate decisions or fields, unknown types, repeated
  choice options, invalid score ranges and empty decisions, with line and column
- **Generators**: JSON Schema, Pydantic models, FastAPI app (one endpoint per decision)
- **Runtime**: calls a local model through Ollama, validates the answer against the
  schema, retries up to 3 times

## Usage

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

    uv sync
    uv run python -m pytest

    uv run python -m decide examples/command_guard.decide            # check a file
    uv run python -m decide examples/command_guard.decide --schema   # JSON Schema
    uv run python -m decide examples/command_guard.decide --pydantic # Pydantic models
    uv run python -m decide examples/command_guard.decide --fastapi  # FastAPI app

Run a decision against a local model (needs [Ollama](https://ollama.com) running):

    uv run python -m decide examples/command_guard.decide --run CommandGuard \
        --input command="rm -rf /" --model llama3.2:3b

Serve the generated API:

    mkdir -p build
    uv run python -m decide examples/command_guard.decide --pydantic > build/models.py
    uv run python -m decide examples/command_guard.decide --fastapi > build/app.py
    uv run python -m uvicorn app:app --app-dir build

Then open http://127.0.0.1:8000/docs

## Evaluation

30 shell commands, labelled by hand as safe, risky or destructive (`evaluation/dataset.py`).
Three ways of asking the same model (`llama3.2:3b`, temperature 0, fixed seed):

- **free_text**: ask in plain English and parse the reply
- **schema_prompt**: schema in the prompt, validate the answer, retry if invalid
- **schema_constrained**: same, and Ollama is also forced to follow the schema

    uv run python -m evaluation.run --model llama3.2:3b --tag my_run

Results (the `reasoned` version of the decision adds a `reason: string` field before
`risk_level`, see `examples/command_guard_reasoned.decide`):

| Setup | Decision file | Accuracy | Valid output | Valid on 1st try | Sec/case |
|---|---|---|---|---|---|
| free_text | n/a | 60% | 90% | 90% | 4.3 |
| schema_prompt | original | 30% | 73% | 50% | 5.9 |
| schema_constrained | original | 43% | 100% | 100% | 1.2 |
| free_text | n/a | 60% | 90% | 90% | 4.6 |
| schema_prompt | reasoned | 53% | 90% | 90% | 3.2 |
| schema_constrained | reasoned | 57% | 100% | 100% | 1.5 |

(The free_text rows come from two separate runs and use no decision file.)

Observations:

- Schema-constrained output was valid in every run and was the fastest setup.
- With the label as the first field, the model leaned towards the middle label
  ("risky"). Adding a short reasoning field before the label raised accuracy for
  both schema setups.
- No setup beat the free-text baseline on accuracy.

Limitations:

- One small model, 30 hand-labelled cases written by the author, so differences
  of a few cases are indicative only.
- Earlier runs without a fixed seed varied by up to 14 points for the same setup
  (see `results/`).
- The 3B model often misjudged destructive commands, including calling some safe.
  It is not good enough to act as a guardrail on its own.
- Timings are from a CPU-only laptop.

## Project layout

    decide/            compiler: lexer, parser, checker, generators, runtime, CLI
    evaluation/        dataset and evaluation runner
    examples/          example .decide files
    results/           saved evaluation runs (JSON)
    tests/             pytest suite

## Possible next steps

Confidence thresholds and abstention, composed decisions, more models and a larger dataset.
