"""TH1, part 2: the parser (SPEC.md, section 2).

A recursive-descent parser: one method per grammar rule, choosing what to do
by looking at the next token (and, for assignment, the one after it).
Write this by hand; the AI-written version goes in a separate folder.

Build the tree from tuples (see sexp.py) or from your own classes.
"""
from .errors import MiniCError
from .lexer import Token


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self, ahead: int = 0) -> Token:
        """The token `ahead` places after the current one (EOF at the end)."""
        return self.tokens[min(self.pos + ahead, len(self.tokens) - 1)]

    def expect(self, kind: str) -> Token:
        """Consume the next token if it is `kind`; otherwise raise an error."""
        tok = self.peek()
        if tok.kind != kind:
            found = "end of input" if tok.kind == "EOF" else repr(tok.text)
            raise MiniCError(tok.line, f"expected {kind}, found {found}")
        self.pos += 1
        return tok

    def program(self):
        """program = { function } EOF ;"""
        # TODO: 


    def program(self):
        """program = { function } EOF ;"""
        node = ("program",)
        while self.peek().kind != "EOF":
            node = node + (self.function(),)
        self.expect("EOF")
        return node

    def function(self):
        """function = type ID "(" [ params ] ")" block ;"""
        ftype = self.type()
        name = self.expect("ID").text
        self.expect("LPAREN")
        params = ("params",)
        if self.peek().kind != "RPAREN":
            params = self.params()
        self.expect("RPAREN")
        body = self.block()
        return ("func", ftype, name, params, body)

    def params(self):
        """params = param { "," param } ;"""
        node = ("params",)
        node = node + (self.param(),)
        while self.peek().kind == "COMMA":
            self.expect("COMMA")
            node = node + (self.param(),)
        return node

    def param(self):
        """param = type ID ;"""
        ptype = self.type()
        name = self.expect("ID").text
        return ("param", ptype, name)

    def type(self):
        """type = "int" | "bool" | "void" ;"""
        tok = self.peek()
        if tok.kind == "INT" or tok.kind == "BOOL" or tok.kind == "VOID":
            self.pos += 1
            return tok.text
        raise MiniCError(tok.line, "expected a type")

    #  statements 

    def block(self):
        """block = "{" { statement } "}" ;"""
        self.expect("LBRACE")
        node = ("block",)
        # stop at EOF too, so a missing } does not loop forever
        while self.peek().kind != "RBRACE" and self.peek().kind != "EOF":
            node = node + (self.statement(),)
        self.expect("RBRACE")
        return node

    def statement(self):
        """Look at the first token to decide which statement it is."""
        kind = self.peek().kind

        if kind == "INT" or kind == "BOOL" or kind == "VOID":
            return self.vardecl()
        elif kind == "IF":
            return self.if_statement()
        elif kind == "WHILE":
            return self.while_statement()
        elif kind == "RETURN":
            return self.return_statement()
        elif kind == "PRINT":
            return self.print_statement()
        elif kind == "LBRACE":
            return self.block()
        else:
            value = self.expr()
            self.expect("SEMI")
            return ("expr", value)

    def vardecl(self):
        """vardecl = type ID [ "=" expr ] ";" ;"""
        vtype = self.type()
        name = self.expect("ID").text
        node = ("var", vtype, name)
        if self.peek().kind == "ASSIGN":
            self.expect("ASSIGN")
            node = node + (self.expr(),)
        self.expect("SEMI")
        return node

    def if_statement(self):
        """ "if" "(" expr ")" statement [ "else" statement ] """
        self.expect("IF")
        self.expect("LPAREN")
        cond = self.expr()
        self.expect("RPAREN")
        node = ("if", cond, self.statement())
        # the inner if checks for else first, so else goes to the nearest if
        if self.peek().kind == "ELSE":
            self.expect("ELSE")
            node = node + (self.statement(),)
        return node

    def while_statement(self):
        """ "while" "(" expr ")" statement """
        self.expect("WHILE")
        self.expect("LPAREN")
        cond = self.expr()
        self.expect("RPAREN")
        body = self.statement()
        return ("while", cond, body)

    def return_statement(self):
        """ "return" [ expr ] ";" """
        self.expect("RETURN")
        node = ("return",)
        if self.peek().kind != "SEMI":
            node = node + (self.expr(),)
        self.expect("SEMI")
        return node

    def print_statement(self):
        """ "print" "(" expr ")" ";" """
        self.expect("PRINT")
        self.expect("LPAREN")
        value = self.expr()
        self.expect("RPAREN")
        self.expect("SEMI")
        return ("print", value)

    #  expressions, lowest precedence 1st 

    def expr(self):
        """expr = ID "=" expr | or ;"""
        if self.peek().kind == "ID" and self.peek(1).kind == "ASSIGN":
            name = self.expect("ID").text
            self.expect("ASSIGN")
            value = self.expr()          
            return ("=", name, value)
        return self.or_expr()

    def or_expr(self):
        """or = and { "||" and } ;"""
        left = self.and_expr()
        while self.peek().kind == "OR":
            self.expect("OR")
            right = self.and_expr()
            left = ("||", left, right)
        return left

    def and_expr(self):
        """and = equality { "&&" equality } ;"""
        left = self.equality()
        while self.peek().kind == "AND":
            self.expect("AND")
            right = self.equality()
            left = ("&&", left, right)
        return left

    def equality(self):
        """equality = relational { ( "==" | "!=" ) relational } ;"""
        left = self.relational()
        while self.peek().kind in ("EQ", "NE"):
            op = self.peek().text
            self.pos += 1
            right = self.relational()
            left = (op, left, right)
        return left

    def relational(self):
        """relational = additive { ( "<" | "<=" | ">" | ">=" ) additive } ;"""
        left = self.additive()
        while self.peek().kind in ("LT", "LE", "GT", "GE"):
            op = self.peek().text
            self.pos += 1
            right = self.additive()
            left = (op, left, right)
        return left

    def additive(self):
        """additive = term { ( "+" | "-" ) term } ;"""
        left = self.term()
        while self.peek().kind in ("PLUS", "MINUS"):
            op = self.peek().text
            self.pos += 1
            right = self.term()
            left = (op, left, right)
        return left

    def term(self):
        """term = unary { ( "*" | "/" | "%" ) unary } ;"""
        left = self.unary()
        while self.peek().kind in ("STAR", "SLASH", "PERCENT"):
            op = self.peek().text
            self.pos += 1
            right = self.unary()
            left = (op, left, right)
        return left

    def unary(self):
        """unary = ( "-" | "!" ) unary | primary ;"""
        if self.peek().kind == "MINUS":
            self.expect("MINUS")
            return ("neg", self.unary())
        elif self.peek().kind == "NOT":
            self.expect("NOT")
            return ("!", self.unary())
        else:
            return self.primary()

    def primary(self):
        """primary = NUM | "true" | "false" | ID | call | "(" expr ")" ;"""
        tok = self.peek()

        if tok.kind == "NUM" or tok.kind == "TRUE" or tok.kind == "FALSE":
            self.pos += 1
            return tok.text
        elif tok.kind == "ID":
            if self.peek(1).kind == "LPAREN":
                return self.call()
            self.pos += 1
            return tok.text
        elif tok.kind == "LPAREN":
            self.expect("LPAREN")
            value = self.expr()
            self.expect("RPAREN")
            return value                
        else:
            found = "end of input" if tok.kind == "EOF" else repr(tok.text)
            raise MiniCError(tok.line, f"expected an expression, found {found}")

    def call(self):
        """call = ID "(" [ expr { "," expr } ] ")" ;"""
        name = self.expect("ID").text
        self.expect("LPAREN")
        node = ("call", name)
        if self.peek().kind != "RPAREN":
            node = node + (self.expr(),)
            while self.peek().kind == "COMMA":
                self.expect("COMMA")
                node = node + (self.expr(),)
        self.expect("RPAREN")
        return node



def parse(tokens: list[Token]):
    return Parser(tokens).program()
