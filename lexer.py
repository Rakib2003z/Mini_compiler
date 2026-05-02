import re

# -----------------------------
# Token definition
# -----------------------------
class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, {self.value}, {self.line}:{self.column})"


# -----------------------------
# Lexer
# -----------------------------
class Lexer:
    def __init__(self, text):
        self.text = text
        self.tokens = []
        self.line = 1
        self.column = 1

        # Keywords
        self.keywords = {
            'int', 'char', 'string',
            'if', 'else', 'while', 'for',
            'print'
        }

        # Token specifications (order matters)
        self.token_specification = [
            ('NUMBER',      r'\d+'),
            ('STRING',      r'"([^"\\]|\\.)*"'),
            ('CHAR',        r"'([^'\\]|\\.)'"),

            ('ID',          r'[A-Za-z_][A-Za-z0-9_]*'),

            # Operators
            ('EQ',          r'=='),
            ('NE',          r'!='),
            ('LE',          r'<='),
            ('GE',          r'>='),
            ('LT',          r'<'),
            ('GT',          r'>'),
            ('ASSIGN',      r'='),
            ('PLUS',        r'\+'),
            ('MINUS',       r'-'),
            ('MUL',         r'\*'),
            ('DIV',         r'/'),

            # Delimiters
            ('LPAREN',      r'\('),
            ('RPAREN',      r'\)'),
            ('LBRACE',      r'\{'),
            ('RBRACE',      r'\}'),
            ('SEMICOLON',   r';'),
            ('COMMA',       r','),

            # Whitespace & newline
            ('NEWLINE',     r'\n'),
            ('SKIP',        r'[ \t]+'),

            # Any other character
            ('MISMATCH',    r'.'),
        ]

        self.regex = '|'.join(f'(?P<{name}>{pattern})'
                             for name, pattern in self.token_specification)

    # -----------------------------
    # Tokenize
    # -----------------------------
    def tokenize(self):
        for match in re.finditer(self.regex, self.text):
            kind = match.lastgroup
            value = match.group()
            column = self.column

            if kind == 'NUMBER':
                value = int(value)
                self.tokens.append(Token('NUMBER', value, self.line, column))

            elif kind == 'STRING':
                # Remove quotes
                value = value[1:-1]
                self.tokens.append(Token('STRING', value, self.line, column))

            elif kind == 'CHAR':
                value = value[1:-1]
                if len(value) != 1:
                    raise Exception(f"Invalid char literal at line {self.line}")
                self.tokens.append(Token('CHAR', value, self.line, column))

            elif kind == 'ID':
                if value in self.keywords:
                    self.tokens.append(Token(value.upper(), value, self.line, column))
                else:
                    self.tokens.append(Token('ID', value, self.line, column))

            elif kind in {
                'PLUS', 'MINUS', 'MUL', 'DIV',
                'EQ', 'NE', 'LE', 'GE', 'LT', 'GT',
                'ASSIGN',
                'LPAREN', 'RPAREN',
                'LBRACE', 'RBRACE',
                'SEMICOLON', 'COMMA'
            }:
                self.tokens.append(Token(kind, value, self.line, column))

            elif kind == 'NEWLINE':
                self.line += 1
                self.column = 0

            elif kind == 'SKIP':
                pass

            elif kind == 'MISMATCH':
                raise Exception(f"Unexpected character '{value}' at line {self.line}, column {column}")

            self.column += len(match.group())

        # End-of-file token
        self.tokens.append(Token('EOF', None, self.line, self.column))

        return self.tokens


# -----------------------------
# Helper function
# -----------------------------
def tokenize(text):
    lexer = Lexer(text)
    return lexer.tokenize()


# -----------------------------
# Testing (optional)
# -----------------------------
if __name__ == "__main__":
    code = '''
    int x = 5;
    string s = "hello";
    char c = 'a';

    if (x > 3) {
        print(s);
    }
    '''

    tokens = tokenize(code)
    for token in tokens:
        print(token)