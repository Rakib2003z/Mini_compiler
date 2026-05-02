# -----------------------------
# Virtual Machine
# -----------------------------

class VirtualMachine:
    def __init__(self, bytecode):
        self.bytecode = bytecode
        self.stack = []
        self.memory = {}
        self.pc = 0  # program counter
        self.output = []

    # -----------------------------
    # Run program
    # -----------------------------
    def run(self):
        while self.pc < len(self.bytecode):
            instr = self.bytecode[self.pc]
            op = instr[0]

            if op == 'PUSH':
                self.stack.append(instr[1])

            elif op == 'LOAD':
                name = instr[1]
                if name not in self.memory:
                    raise Exception(f"Undefined variable '{name}'")
                self.stack.append(self.memory[name])

            elif op == 'STORE':
                name = instr[1]
                value = self.stack.pop()
                self.memory[name] = value

            # -----------------------------
            # Arithmetic
            # -----------------------------
            elif op == 'ADD':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a + b)

            elif op == 'SUB':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a - b)

            elif op == 'MUL':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(a * b)

            elif op == 'DIV':
                b = self.stack.pop()
                a = self.stack.pop()
                if b == 0:
                    raise Exception("Division by zero")
                self.stack.append(a // b)

            # -----------------------------
            # Comparisons
            # -----------------------------
            elif op == 'LT':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(int(a < b))

            elif op == 'GT':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(int(a > b))

            elif op == 'LE':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(int(a <= b))

            elif op == 'GE':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(int(a >= b))

            elif op == 'EQ':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(int(a == b))

            elif op == 'NE':
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.append(int(a != b))

            # -----------------------------
            # Control Flow
            # -----------------------------
            elif op == 'JMP':
                self.pc = instr[1]
                continue

            elif op == 'JMP_IF_FALSE':
                condition = self.stack.pop()
                if condition == 0:
                    self.pc = instr[1]
                    continue

            # -----------------------------
            # Output
            # -----------------------------
            elif op == 'PRINT':
                value = self.stack.pop()
                self.output.append(str(value))

            else:
                raise Exception(f"Unknown instruction {op}")

            self.pc += 1

        return "\n".join(self.output)


# -----------------------------
# Helper function
# -----------------------------
def run_vm(bytecode):
    vm = VirtualMachine(bytecode)
    return vm.run()