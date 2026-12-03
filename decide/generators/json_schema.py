from decide.nodes import Decision, Field, Program


def _num(x: float):
    """Show 1.0 as 1 so the schema looks clean."""
    return int(x) if x == int(x) else x


def type_schema(field: Field) -> dict:
    t = field.type
    if t.name == "choice":
        return {"type": "string", "enum": list(t.options)}
    if t.name == "score":
        return {"type": "number", "minimum": _num(t.low), "maximum": _num(t.high)}
    if t.name == "prob":
        return {"type": "number", "minimum": 0, "maximum": 1}
    if t.name == "bool":
        return {"type": "boolean"}
    if t.name == "string":
        return {"type": "string"}
    raise ValueError(f"cannot generate schema for type '{t.name}'")


def decision_schema(decision: Decision) -> dict:
    return {
        "title": decision.name,
        "type": "object",
        "properties": {f.name: type_schema(f) for f in decision.fields},
        "required": [f.name for f in decision.fields],
        "additionalProperties": False,
    }


def generate_schemas(program: Program) -> dict:
    return {d.name: decision_schema(d) for d in program.decisions}
