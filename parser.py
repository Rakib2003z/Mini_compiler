# -----------------------------
# AST Node Definitions
# -----------------------------

class Program:
    def __init__(self, statements):
        self.statements = statements


class VarDecl:
    def __init__(self, var_type, name, expr):
        self.var_type = var_type
        self.name = name
        self.expr = expr


class Assignment:
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr


class Print:
    def __init__(self, expr):
        self.expr = expr


class If:
    def __init__(self, condition, then_branch, else_branch):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


class While:
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class For:
    def __init__(self, init, condition, update, body):
        self.init = init
        self.condition = condition
        self.update = update
        self.body = body


class Block:
    def __init__(self, statements):
        self.statements = statements


# Expressions
class BinOp:
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right


class Literal:
    def __init__(self, value, type_):
        self.value = value
        self.type = type_


class Variable:
    def __init__(self, name):
        self.name = name


# -----------------------------
# Parser
# -----------------------------

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def eat(self, token_type):
        token = self.current()
        if token.type == token_type:
            self.pos += 1
            return token
        else:
            raise Exception(f"Expected {token_type} but got {token.type} at line {token.line}")

    # -----------------------------
    # Entry point
    # -----------------------------
    def parse(self):
        statements = []
        while self.current().type != 'EOF':
            statements.append(self.statement())
        return Program(statements)

    # -----------------------------
    # Statements
    # -----------------------------
    def statement(self):
        tok = self.current()

        if tok.type in ('INT', 'CHAR', 'STRING'):
            return self.var_decl()

        elif tok.type == 'ID':
            return self.assignment()

        elif tok.type == 'PRINT':
            return self.print_stmt()

        elif tok.type == 'IF':
            return self.if_stmt()

        elif tok.type == 'WHILE':
            return self.while_stmt()

        elif tok.type == 'FOR':
            return self.for_stmt()

        elif tok.type == 'LBRACE':
            return self.block()

        else:
            raise Exception(f"Unexpected token {tok.type} at line {tok.line}")

    def var_decl(self):
        var_type = self.eat(self.current().type).value
        name = self.eat('ID').value
        
        expr = None
        # Make the assignment part optional
        if self.current().type == 'ASSIGN':
            self.eat('ASSIGN')
            expr = self.expression()
            
        self.eat('SEMICOLON')
        return VarDecl(var_type, name, expr)
    def assignment(self):
        name = self.eat('ID').value
        self.eat('ASSIGN')
        expr = self.expression()
        self.eat('SEMICOLON')
        return Assignment(name, expr)

    def print_stmt(self):
        self.eat('PRINT')
        self.eat('LPAREN')
        expr = self.expression()
        self.eat('RPAREN')
        self.eat('SEMICOLON')
        return Print(expr)

    def if_stmt(self):
        self.eat('IF')
        self.eat('LPAREN')
        condition = self.expression()
        self.eat('RPAREN')
        then_branch = self.statement()

        else_branch = None
        if self.current().type == 'ELSE':
            self.eat('ELSE')
            else_branch = self.statement()

        return If(condition, then_branch, else_branch)

    def while_stmt(self):
        self.eat('WHILE')
        self.eat('LPAREN')
        condition = self.expression()
        self.eat('RPAREN')
        body = self.statement()
        return While(condition, body)

    def for_stmt(self):
        self.eat('FOR')
        self.eat('LPAREN')

        # init (can be var_decl or assignment)
        if self.current().type in ('INT', 'CHAR', 'STRING'):
            init = self.var_decl()
        else:
            init = self.assignment()

        condition = self.expression()
        self.eat('SEMICOLON')

        # update (assignment without semicolon)
        name = self.eat('ID').value
        self.eat('ASSIGN')
        expr = self.expression()
        update = Assignment(name, expr)

        self.eat('RPAREN')

        body = self.statement()
        return For(init, condition, update, body)

    def block(self):
        self.eat('LBRACE')
        statements = []
        while self.current().type != 'RBRACE':
            statements.append(self.statement())
        self.eat('RBRACE')
        return Block(statements)

    # -----------------------------
    # Expressions (precedence)
    # -----------------------------
    def expression(self):
        return self.equality()

    def equality(self):
        node = self.comparison()
        while self.current().type in ('EQ', 'NE'):
            op = self.eat(self.current().type).type
            right = self.comparison()
            node = BinOp(node, op, right)
        return node

    def comparison(self):
        node = self.term()
        while self.current().type in ('LT', 'GT', 'LE', 'GE'):
            op = self.eat(self.current().type).type
            right = self.term()
            node = BinOp(node, op, right)
        return node

    def term(self):
        node = self.factor()
        while self.current().type in ('PLUS', 'MINUS'):
            op = self.eat(self.current().type).type
            right = self.factor()
            node = BinOp(node, op, right)
        return node

    def factor(self):
        node = self.unary()
        while self.current().type in ('MUL', 'DIV'):
            op = self.eat(self.current().type).type
            right = self.unary()
            node = BinOp(node, op, right)
        return node

    def unary(self):
        if self.current().type == 'MINUS':
            op = self.eat('MINUS').type
            node = self.primary()
            return BinOp(Literal(0, 'int'), op, node)
        return self.primary()

    def primary(self):
        tok = self.current()

        if tok.type == 'NUMBER':
            self.eat('NUMBER')
            return Literal(tok.value, 'int')

        elif tok.type == 'STRING':
            self.eat('STRING')
            return Literal(tok.value, 'string')

        elif tok.type == 'CHAR':
            self.eat('CHAR')
            return Literal(tok.value, 'char')

        elif tok.type == 'ID':
            name = self.eat('ID').value
            return Variable(name)

        elif tok.type == 'LPAREN':
            self.eat('LPAREN')
            expr = self.expression()
            self.eat('RPAREN')
            return expr

        else:
            raise Exception(f"Unexpected token {tok.type} at line {tok.line}")


# -----------------------------
# Helper function
# -----------------------------
def parse(tokens):
    parser = Parser(tokens)
    return parser.parse()