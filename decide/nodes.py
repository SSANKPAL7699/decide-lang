from dataclasses import dataclass, field


@dataclass
class TypeNode:
    name: str                 # choice, score, prob, bool, string
    line: int
    col: int
    options: list[str] = field(default_factory=list)   # for choice(...)
    low: float | None = None                           # for score(low..high)
    high: float | None = None


@dataclass
class Field:
    name: str
    type: TypeNode
    line: int
    col: int


@dataclass
class Decision:
    name: str
    line: int
    col: int
    inputs: list[Field] = field(default_factory=list)
    fields: list[Field] = field(default_factory=list)


@dataclass
class Program:
    decisions: list[Decision]