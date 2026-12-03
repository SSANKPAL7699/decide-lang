from decide.lexer import Token, lex
from decide.nodes import Program, Decision, Field, TypeNode


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def expect(self, kind: str) -> Token:
        tok = self.peek()
        if tok.kind != kind:
            raise ParseError(
                f"line {tok.line}, col {tok.col}: expected {kind} "
                f"but found {tok.kind} {tok.value!r}"
            )
        return self.advance()

    def parse_program(self) -> Program:
        decisions = []
        while self.peek().kind != "EOF":
            decisions.append(self.parse_decision())
        return Program(decisions)

    def parse_decision(self) -> Decision:
        self.expect("DECISION")
        name = self.expect("IDENT")
        self.expect("LBRACE")
        decision = Decision(name.value, name.line, name.col)
        if self.peek().kind == "INPUT":
            decision.inputs = self.parse_input_block()
        while self.peek().kind not in ("RBRACE", "EOF"):
            decision.fields.append(self.parse_field())
        self.expect("RBRACE")
        return decision

    def parse_input_block(self) -> list[Field]:
        self.expect("INPUT")
        self.expect("LBRACE")
        inputs = []
        while self.peek().kind not in ("RBRACE", "EOF"):
            inputs.append(self.parse_field())
        self.expect("RBRACE")
        return inputs

    def parse_field(self) -> Field:
        name = self.expect("IDENT")
        self.expect("COLON")
        type_node = self.parse_type()
        return Field(name.value, type_node, name.line, name.col)

    def parse_type(self) -> TypeNode:
        tok = self.expect("IDENT")
        node = TypeNode(tok.value, tok.line, tok.col)
        if tok.value == "choice":
            self.expect("LPAREN")
            node.options.append(self.expect("IDENT").value)
            while self.peek().kind == "COMMA":
                self.advance()
                node.options.append(self.expect("IDENT").value)
            self.expect("RPAREN")
        elif tok.value == "score":
            self.expect("LPAREN")
            node.low = float(self.expect("NUMBER").value)
            self.expect("DOTDOT")
            node.high = float(self.expect("NUMBER").value)
            self.expect("RPAREN")
        return node


def parse(text: str) -> Program:
    return Parser(lex(text)).parse_program()