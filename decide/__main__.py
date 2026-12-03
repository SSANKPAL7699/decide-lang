import argparse
import json
import sys

from decide.checker import check
from decide.generators.fastapi_app import generate_fastapi
from decide.generators.json_schema import generate_schemas
from decide.generators.pydantic_models import generate_pydantic
from decide.lexer import LexError
from decide.parser import ParseError, parse
from decide.runtime import ollama_llm, run_decision


def convert(value: str, type_name: str):
    if type_name == "bool":
        return value.lower() in ("true", "yes", "1")
    if type_name in ("score", "prob"):
        return float(value)
    return value


def run_command(program, args) -> None:
    decisions = {d.name: d for d in program.decisions}
    if args.run not in decisions:
        print(f"no decision named '{args.run}' (found: {', '.join(decisions)})")
        sys.exit(1)

    decision = decisions[args.run]
    declared = {f.name: f.type.name for f in decision.inputs}
    inputs = {}
    for item in args.input:
        key, sep, value = item.partition("=")
        if not sep or key not in declared:
            print(f"bad --input '{item}'. Declared inputs: {', '.join(declared) or 'none'}")
            sys.exit(1)
        inputs[key] = convert(value, declared[key])

    schema = generate_schemas(program)[args.run]
    llm = ollama_llm(args.model)
    try:
        result = run_decision(llm, args.run, schema, inputs)
    except OSError as e:
        print(f"could not talk to Ollama: {e}")
        print("Is it running, and is the model pulled? (check with: ollama list)")
        sys.exit(1)

    if result.ok:
        print(json.dumps(result.value, indent=2))
        print(f"(valid after {result.attempts} attempt(s))")
    else:
        print("the model did not return a valid answer:")
        for error in result.errors:
            print(f" - {error}")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(prog="decide")
    parser.add_argument("file")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--schema", action="store_true", help="print the JSON Schema")
    mode.add_argument("--pydantic", action="store_true", help="print Pydantic models")
    mode.add_argument("--fastapi", action="store_true", help="print a FastAPI app")
    mode.add_argument("--run", metavar="DECISION", help="run a decision with a model")
    parser.add_argument("--input", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("--model", default="llama3.2", help="Ollama model name")
    args = parser.parse_args()

    with open(args.file) as f:
        text = f.read()

    try:
        program = parse(text)
    except (LexError, ParseError) as e:
        print(f"{args.file}: syntax error: {e}")
        sys.exit(1)

    errors = check(program)
    if errors:
        for e in errors:
            print(f"{args.file}: {e}")
        sys.exit(1)

    if args.schema:
        print(json.dumps(generate_schemas(program), indent=2))
    elif args.pydantic:
        print(generate_pydantic(program), end="")
    elif args.fastapi:
        print(generate_fastapi(program), end="")
    elif args.run:
        run_command(program, args)
    else:
        print(f"{args.file}: OK ({len(program.decisions)} decision(s))")


if __name__ == "__main__":
    main()
