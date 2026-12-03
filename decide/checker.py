from dataclasses import dataclass

from decide.nodes import Program, Decision, Field

VALID_TYPES = {"choice", "score", "prob", "bool", "string"}


@dataclass
class Diagnostic:
    message: str
    line: int
    col: int

    def __str__(self) -> str:
        return f"line {self.line}, col {self.col}: {self.message}"


def check(program: Program) -> list[Diagnostic]:
    errors: list[Diagnostic] = []
    seen_decisions: dict[str, int] = {}
    for d in program.decisions:
        if d.name in seen_decisions:
            errors.append(Diagnostic(
                f"duplicate decision '{d.name}' "
                f"(first defined on line {seen_decisions[d.name]})",
                d.line, d.col,
            ))
        else:
            seen_decisions[d.name] = d.line
        errors.extend(check_decision(d))
    return errors


def check_decision(d: Decision) -> list[Diagnostic]:
    errors: list[Diagnostic] = []
    if not d.fields:
        errors.append(Diagnostic(
            f"decision '{d.name}' has no output fields", d.line, d.col
        ))
    seen_fields: dict[str, int] = {}
    for f in d.inputs + d.fields:
        if f.name in seen_fields:
            errors.append(Diagnostic(
                f"duplicate field '{f.name}' in decision '{d.name}' "
                f"(first defined on line {seen_fields[f.name]})",
                f.line, f.col,
            ))
        else:
            seen_fields[f.name] = f.line
        errors.extend(check_type(f))
    return errors


def check_type(f: Field) -> list[Diagnostic]:
    errors: list[Diagnostic] = []
    t = f.type
    if t.name not in VALID_TYPES:
        errors.append(Diagnostic(
            f"unknown type '{t.name}' for field '{f.name}'", t.line, t.col
        ))
    elif t.name == "choice":
        seen_options: set[str] = set()
        for option in t.options:
            if option in seen_options:
                errors.append(Diagnostic(
                    f"duplicate option '{option}' in choice for field '{f.name}'",
                    t.line, t.col,
                ))
            seen_options.add(option)
    elif t.name == "score":
        if t.low >= t.high:
            errors.append(Diagnostic(
                f"score range for field '{f.name}' must have low < high "
                f"(got {t.low}..{t.high})",
                t.line, t.col,
            ))
    return errors