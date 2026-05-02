# -----------------------------
# IR Generator (TAC)
# -----------------------------

class IRGenerator:
    def __init__(self):
        self.code = []
        self.temp_count = 0
        self.label_count = 0

    # -----------------------------
    # Helpers
    # -----------------------------
    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, instruction):
        self.code.append(instruction)

    # -----------------------------
    # Entry
    # -----------------------------
    def generate(self, node):
        self.visit(node)
        return self.code

    # -----------------------------
    # Visitor dispatcher
    # -----------------------------
    def visit(self, node):
        method_name = f'visit_{type(node).__name__}'
        method = getattr(self, method_name)
        return method(node)

    # -----------------------------
    # Program / Block
    # -----------------------------
    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_Block(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    # -----------------------------
    # Statements
    # -----------------------------
    def visit_VarDecl(self, node):
        # Only emit assignment TAC if there's an initial value
        if node.expr is not None:
            value = self.visit(node.expr)
            self.emit(('assign', node.name, value))
    def visit_Assignment(self, node):
        value = self.visit(node.expr)
        self.emit(('assign', node.name, value))

    def visit_Print(self, node):
        value = self.visit(node.expr)
        self.emit(('print', value))

    def visit_If(self, node):
        cond = self.visit(node.condition)

        else_label = self.new_label()
        end_label = self.new_label()

        self.emit(('if_false', cond, else_label))

        self.visit(node.then_branch)
        self.emit(('goto', end_label))

        self.emit(('label', else_label))

        if node.else_branch:
            self.visit(node.else_branch)

        self.emit(('label', end_label))

    def visit_While(self, node):
        start_label = self.new_label()
        end_label = self.new_label()

        self.emit(('label', start_label))

        cond = self.visit(node.condition)
        self.emit(('if_false', cond, end_label))

        self.visit(node.body)
        self.emit(('goto', start_label))

        self.emit(('label', end_label))

    def visit_For(self, node):
        start_label = self.new_label()
        end_label = self.new_label()

        # init
        self.visit(node.init)

        self.emit(('label', start_label))

        cond = self.visit(node.condition)
        self.emit(('if_false', cond, end_label))

        self.visit(node.body)

        # update
        self.visit(node.update)

        self.emit(('goto', start_label))
        self.emit(('label', end_label))

    # -----------------------------
    # Expressions
    # -----------------------------
    def visit_BinOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)

        temp = self.new_temp()
        self.emit(('binop', temp, left, node.op, right))
        return temp

    def visit_Literal(self, node):
        if node.type == 'string':
            return f'"{node.value}"'
        elif node.type == 'char':
            return f"'{node.value}'"
        return node.value
    def visit_Variable(self, node):
        return node.name


# -----------------------------
# Helper function
# -----------------------------
def generate_ir(ast):
    ir = IRGenerator()
    return ir.generate(ast)