import string

DIGITS = '0123456789'
ALPHAs = string.ascii_letters

T_LOAD       = 'LOAD'
T_FIND       = 'FIND'
T_FIND_CATEGORY = 'FIND_CATEGORY'
T_LIST_CATEGORIES = 'LIST_CATEGORIES'
T_WHERE      = 'WHERE'
T_COUNT      = 'COUNT'
T_DRAW_BOX   = 'DRAW_BOX'
T_SAVE       = 'SAVE'
T_IDENTIFIER = 'IDENTIFIER'
T_STRING     = 'STRING'
T_NUMBER     = 'NUMBER'
T_EQUALS     = 'EQUALS'
T_GREATER    = 'GREATER'
T_EOF        = 'EOF'

KEYWORDS = [
    T_LOAD,
    T_FIND,
    T_FIND_CATEGORY,
    T_LIST_CATEGORIES,
    T_WHERE,
    T_COUNT,
    T_DRAW_BOX,
    T_SAVE,
]


class Position:
    def __init__(self, idx, line, col, fname, ftext):
        self.idx = idx
        self.line = line
        self.col = col
        self.fname = fname
        self.ftext = ftext
        
    def advance(self, curr_chr=None):
        self.idx += 1
        self.col += 1
        if curr_chr == "\n":
            self.line += 1
            self.col = 0
        return self
        
    def copy(self):
        return Position(self.idx, self.line, self.col, self.fname, self.ftext)


class Token:
    def __init__(self, type_, value=None, start_pos=None, end_pos=None):
        self.type = type_
        self.value = value
        if start_pos:
            self.pos_start = start_pos.copy()
            self.pos_end = start_pos.copy()
            self.pos_end.advance()
        if end_pos:
            self.pos_end = end_pos

    def __repr__(self):
        if self.value: return f'{self.type}:{self.value}'
        return f'{self.type}'
