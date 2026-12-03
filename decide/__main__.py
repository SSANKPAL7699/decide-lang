import sys

from decide.checker import check
from decide.lexer import LexError
from decide.parser import ParseError, parse


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: python -m decide FILE.decide")
        sys.exit(2)

    path = sys.argv[1]
    with open(path) as f:
        text = f.read()

    try:
        program = parse(text)
    except (LexError, ParseError) as e:
        print(f"{path}: syntax error: {e}")
        sys.exit(1)

    errors = check(program)
    if errors:
        for e in errors:
            print(f"{path}: {e}")
        sys.exit(1)

    print(f"{path}: OK ({len(program.decisions)} decision(s))")


if __name__ == "__main__":
    main()
