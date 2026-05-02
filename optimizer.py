# -----------------------------
# Optimizer (Constant Folding)
# -----------------------------

class Optimizer:
    def __init__(self, code):
        self.code = code

    # -----------------------------
    # Entry
    # -----------------------------
    def optimize(self):
        optimized = []

        for instr in self.code:
            op = instr[0]

            if op == 'binop':
                _, target, left, operator, right = instr

                # Constant folding: both operands are constants
                if isinstance(left, int) and isinstance(right, int):
                    result = self.compute(operator, left, right)
                    optimized.append(('assign', target, result))
                else:
                    optimized.append(instr)

            else:
                optimized.append(instr)

        return optimized

    # -----------------------------
    # Compute constant expressions
    # -----------------------------
    def compute(self, operator, left, right):
        if operator == 'PLUS':
            return left + right
        elif operator == 'MINUS':
            return left - right
        elif operator == 'MUL':
            return left * right
        elif operator == 'DIV':
            return left // right  # integer division

        # Comparisons → return int (boolean)
        elif operator == 'LT':
            return int(left < right)
        elif operator == 'GT':
            return int(left > right)
        elif operator == 'LE':
            return int(left <= right)
        elif operator == 'GE':
            return int(left >= right)
        elif operator == 'EQ':
            return int(left == right)
        elif operator == 'NE':
            return int(left != right)

        else:
            raise Exception(f"Unknown operator {operator}")


# -----------------------------
# Helper function
# -----------------------------
def optimize_ir(ir_code):
    optimizer = Optimizer(ir_code)
    return optimizer.optimize()