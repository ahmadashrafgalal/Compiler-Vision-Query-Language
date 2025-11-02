from .core import DIGITS, ALPHAs, T_EQUALS, T_GREATER, T_EOF, T_NUMBER, T_IDENTIFIER, T_STRING, KEYWORDS
from .core import Token, Position
from .errors import IllegalCharError


class LexicalAnalyser:
    def __init__(self, fname, text):
        self.fname = fname
        self.text = text
        self.pos = Position(-1, 0, -1, fname, text)
        self.curr_char = None
        self.advance()

    def advance(self):
        self.pos.advance(self.curr_char)
        self.curr_char = self.text[self.pos.idx] if self.pos.idx < len(self.text) else None

    def make_tokens(self):
        tokens = []
        while self.curr_char is not None:
            if self.curr_char in ' \t\n':
                self.advance()
            elif self.curr_char in DIGITS:
                tokens.append(self.make_number())
            elif self.curr_char in ALPHAs:
                tokens.append(self.make_identifier())
            elif self.curr_char == '"':
                tokens.append(self.make_string())
            elif self.curr_char == '=':
                tokens.append(Token(T_EQUALS, start_pos=self.pos))
                self.advance()
            elif self.curr_char == '>':
                tokens.append(Token(T_GREATER, start_pos=self.pos))
                self.advance()
            else:
                pos_st = self.pos.copy()
                char = self.curr_char
                self.advance()
                return [], IllegalCharError(pos_st, self.pos, "'" + char + "'")

        tokens.append(Token(T_EOF, start_pos=self.pos))
        return tokens, None

    def make_number(self):
        num_str = ''
        dot_count = 0
        pos_start = self.pos.copy()
        while self.curr_char is not None and self.curr_char in DIGITS + '.':
            if self.curr_char == '.':
                if dot_count == 1: break
                dot_count += 1
            num_str += self.curr_char
            self.advance()
        
        if dot_count == 0:
            return Token(T_NUMBER, int(num_str), pos_start, self.pos)
        else:
            return Token(T_NUMBER, float(num_str), pos_start, self.pos)

    def make_identifier(self):
        id_str = ''
        pos_start = self.pos.copy()
        while self.curr_char is not None and self.curr_char in ALPHAs + DIGITS + '_':
            id_str += self.curr_char
            self.advance()
        
        type_ = T_IDENTIFIER
        if id_str in KEYWORDS:
            type_ = id_str
        
        return Token(type_, id_str, pos_start, self.pos)

    def make_string(self):
        string_str = ''
        pos_start = self.pos.copy()
        self.advance() # Skip "
        while self.curr_char is not None and self.curr_char != '"':
            string_str += self.curr_char
            self.advance()
        self.advance() # Skip "
        return Token(T_STRING, string_str, pos_start, self.pos)
