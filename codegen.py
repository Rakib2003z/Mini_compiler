# -----------------------------
# Code Generator (TAC → Bytecode)
# -----------------------------

class CodeGenerator:
    def __init__(self, ir_code):
        self.ir_code = ir_code
        self.bytecode = []
        self.labels = {}
        self.fixups = []

    # -----------------------------
    # Entry
    # -----------------------------
    def generate(self):
        # First pass: generate instructions and record labels
        for instr in self.ir_code:
            op = instr[0]

            if op == 'label':
                label_name = instr[1]
                self.labels[label_name] = len(self.bytecode)

            elif op == 'assign':
                _, target, value = instr
                self.load_value(value)
                self.bytecode.append(('STORE', target))

            elif op == 'binop':
                _, target, left, operator, right = instr
                self.load_value(left)
                self.load_value(right)
                self.emit_operator(operator)
                self.bytecode.append(('STORE', target))

            elif op == 'print':
                _, value = instr
                self.load_value(value)
                self.bytecode.append(('PRINT',))

            elif op == 'goto':
                _, label = instr
                self.emit_jump('JMP', label)

            elif op == 'if_false':
                _, cond, label = instr
                self.load_value(cond)
                self.emit_jump('JMP_IF_FALSE', label)

            else:
                raise Exception(f"Unknown IR instruction: {op}")

        # Second pass: resolve jumps
        self.resolve_labels()

        return self.bytecode

    # -----------------------------
    # Helpers
    # -----------------------------
    def load_value(self, value):
        if isinstance(value, str):
            # string literal
            if value.startswith('"') and value.endswith('"'):
                self.bytecode.append(('PUSH', value[1:-1]))
                return
            
            # char literal
            if value.startswith("'") and value.endswith("'"):
                self.bytecode.append(('PUSH', value[1:-1]))
                return
            
            # otherwise it's a variable name
            self.bytecode.append(('LOAD', value))
            return

        # number
        self.bytecode.append(('PUSH', value))

    def emit_operator(self, op):
        mapping = {
            'PLUS': 'ADD',
            'MINUS': 'SUB',
            'MUL': 'MUL',
            'DIV': 'DIV',
            'LT': 'LT',
            'GT': 'GT',
            'LE': 'LE',
            'GE': 'GE',
            'EQ': 'EQ',
            'NE': 'NE',
        }

        if op not in mapping:
            raise Exception(f"Unknown operator {op}")

        self.bytecode.append((mapping[op],))

    def emit_jump(self, instr, label):
        # Placeholder, fix later
        self.fixups.append((len(self.bytecode), label))
        self.bytecode.append((instr, None))

    def resolve_labels(self):
        for index, label in self.fixups:
            if label not in self.labels:
                raise Exception(f"Undefined label {label}")
            target = self.labels[label]
            instr = self.bytecode[index][0]
            self.bytecode[index] = (instr, target)


# -----------------------------
# Helper function
# -----------------------------
def generate_code(ir_code):
    generator = CodeGenerator(ir_code)
    return generator.generate()