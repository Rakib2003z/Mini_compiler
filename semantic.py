# -----------------------------
# Semantic Analyzer
# -----------------------------

class Symbol:
    def __init__(self, name, type_):
        self.name = name
        self.type = type_
        self.initialized = False


class SymbolTable:
    def __init__(self, parent=None):
        self.symbols = {}
        self.parent = parent

    def define(self, name, type_):
        if name in self.symbols:
            raise Exception(f"Variable '{name}' already declared")
        self.symbols[name] = Symbol(name, type_)

    def assign(self, name):
        symbol = self.lookup(name)
        if symbol is None:
            raise Exception(f"Variable '{name}' not declared")
        symbol.initialized = True

    def lookup(self, name):
        if name in self.symbols:
            return self.symbols[name]
        elif self.parent:
            return self.parent.lookup(name)
        else:
            return None


# -----------------------------
# Semantic Analyzer
# -----------------------------

class SemanticAnalyzer:
    def __init__(self):
        self.global_scope = SymbolTable()
        self.current_scope = self.global_scope

    # Entry
    def analyze(self, node):
        self.visit(node)

    # -----------------------------
    # Visitors
    # -----------------------------
    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        raise Exception(f"No visit method for {type(node).__name__}")

    # -----------------------------
    # Program / Block
    # -----------------------------
    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_Block(self, node):
        # New scope
        prev_scope = self.current_scope
        self.current_scope = SymbolTable(parent=prev_scope)

        for stmt in node.statements:
            self.visit(stmt)

        self.current_scope = prev_scope

    # -----------------------------
    # Declarations & Assignments
    # -----------------------------
    def visit_VarDecl(self, node):
        self.current_scope.define(node.name, node.var_type)

        # Only process the expression if it exists
        if node.expr is not None:
            expr_type = self.visit(node.expr)

            if expr_type != node.var_type:
                raise Exception(
                    f"Type error: cannot assign {expr_type} to {node.var_type}"
                )

            self.current_scope.assign(node.name)
        # If no expr is provided, it remains defined but uninitialized
    def visit_Assignment(self, node):
        symbol = self.current_scope.lookup(node.name)
        if symbol is None:
            raise Exception(f"Variable '{node.name}' not declared")

        expr_type = self.visit(node.expr)

        if expr_type != symbol.type:
            raise Exception(
                f"Type error: cannot assign {expr_type} to {symbol.type}"
            )

        symbol.initialized = True

    # -----------------------------
    # Print
    # -----------------------------
    def visit_Print(self, node):
        self.visit(node.expr)

    # -----------------------------
    # Control Flow
    # -----------------------------
    def visit_If(self, node):
        cond_type = self.visit(node.condition)
        if cond_type != 'int':
            raise Exception("Condition must be int (boolean)")

        self.visit(node.then_branch)

        if node.else_branch:
            self.visit(node.else_branch)

    def visit_While(self, node):
        cond_type = self.visit(node.condition)
        if cond_type != 'int':
            raise Exception("Condition must be int")

        self.visit(node.body)

    def visit_For(self, node):
        # New scope for loop
        prev_scope = self.current_scope
        self.current_scope = SymbolTable(parent=prev_scope)

        self.visit(node.init)

        cond_type = self.visit(node.condition)
        if cond_type != 'int':
            raise Exception("For condition must be int")

        self.visit(node.update)
        self.visit(node.body)

        self.current_scope = prev_scope

    # -----------------------------
    # Expressions
    # -----------------------------
    def visit_BinOp(self, node):
        left_type = self.visit(node.left)
        right_type = self.visit(node.right)

        # Arithmetic
        if node.op in ('PLUS', 'MINUS', 'MUL', 'DIV'):
            if left_type == 'int' and right_type == 'int':
                return 'int'
            else:
                raise Exception("Arithmetic operations require integers")

        # Comparison
        elif node.op in ('LT', 'GT', 'LE', 'GE', 'EQ', 'NE'):
            if left_type == right_type:
                return 'int'  # boolean as int
            else:
                raise Exception("Comparison type mismatch")

        else:
            raise Exception(f"Unknown operator {node.op}")

    def visit_Literal(self, node):
        return node.type

    def visit_Variable(self, node):
        symbol = self.current_scope.lookup(node.name)
        if symbol is None:
            raise Exception(f"Variable '{node.name}' not declared")

        if not symbol.initialized:
            raise Exception(f"Variable '{node.name}' used before initialization")

        return symbol.type


# -----------------------------
# Helper function
# -----------------------------
def analyze(ast):
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)