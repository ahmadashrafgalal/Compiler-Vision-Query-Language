from .errors import InvalidSyntaxError
from .core import (
    T_EOF, T_IDENTIFIER, T_EQUALS, T_NUMBER, T_GREATER, T_STRING,
    T_LOAD, T_FIND, T_FIND_CATEGORY, T_LIST_CATEGORIES, T_COUNT,
    T_DRAW_BOX, T_SAVE, T_WHERE,
)
from .nodes import (
    LoadNode, FindNode, WhereNode, CountNode, DrawBoxNode, SaveNode,
    FindCategoryNode, ListCategoriesNode,
)


class ParseResult:
    """Helper class for parsing"""
    def __init__(self):
        self.error = None
        self.node = None

    def register(self, res):
        if res.error: 
            self.error = res.error
        return res.node

    def success(self, node):
        self.node = node
        return self
    
    def failure(self, error):
        self.error = error
        return self


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.tok_idx = -1
        self.current_tok = None
        self.advance()

    def advance(self):
        self.tok_idx += 1
        if self.tok_idx < len(self.tokens):
            self.current_tok = self.tokens[self.tok_idx]
        return self.current_tok

    def parse(self):
        res = ParseResult()
        ast_nodes = []
        while self.current_tok.type != T_EOF:
            node = None
            if self.current_tok.type == T_LOAD:
                node = res.register(self.parse_load_command())
            elif self.current_tok.type == T_FIND:
                node = res.register(self.parse_find_command())
            elif self.current_tok.type == T_FIND_CATEGORY:
                node = res.register(self.parse_find_category_command())
            elif self.current_tok.type == T_LIST_CATEGORIES:
                node = res.register(self.parse_list_categories_command())
            elif self.current_tok.type == T_COUNT:
                node = res.register(self.parse_count_command())
            elif self.current_tok.type == T_DRAW_BOX:
                node = res.register(self.parse_draw_box_command())
            elif self.current_tok.type == T_SAVE:
                node = res.register(self.parse_save_command())
            else:
                return res.failure(InvalidSyntaxError(
                    self.current_tok.pos_start, self.current_tok.pos_end,
                    f"Expected LOAD, FIND, COUNT, etc."
                ))
            
            if res.error: return res
            ast_nodes.append(node)
        
        return res.success(ast_nodes)

    def parse_load_command(self):
        res = ParseResult()
        self.advance() # Skip LOAD
        if self.current_tok.type != T_STRING:
            return res.failure(InvalidSyntaxError(
                self.current_tok.pos_start, self.current_tok.pos_end,
                f"Expected a String (like \"path.jpg\") after LOAD"
            ))
        path_token = self.current_tok
        self.advance()
        return res.success(LoadNode(path_token))

    def parse_find_command(self):
        res = ParseResult()
        self.advance() # Skip FIND

        if self.current_tok.type != T_IDENTIFIER:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected identifier (like 'object')"))
        property_token = self.current_tok
        self.advance()

        if self.current_tok.type != T_EQUALS:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected '='"))
        self.advance()

        if self.current_tok.type != T_IDENTIFIER:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected identifier (like 'person')"))
        value_token = self.current_tok
        self.advance()
        
        condition_node = None
        if self.current_tok.type == T_WHERE:
            condition_node = res.register(self.parse_where_clause())
            if res.error: return res

        return res.success(FindNode(property_token, value_token, condition_node))

    def parse_find_category_command(self):
        """Parses: FIND_CATEGORY "<category_name>"""
        res = ParseResult()
        self.advance()  # Skip FIND_CATEGORY

        if self.current_tok.type not in (T_STRING, T_IDENTIFIER):
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected a String (like \"animals\") or identifier (like transport) after FIND_CATEGORY"))

        category_token = self.current_tok
        self.advance()
        return res.success(FindCategoryNode(category_token))

    def parse_list_categories_command(self):
        """Parses: LIST_CATEGORIES (no args)"""
        res = ParseResult()
        self.advance()  # Skip LIST_CATEGORIES
        return res.success(ListCategoriesNode())

    def parse_where_clause(self):
        res = ParseResult()
        self.advance() # Skip WHERE

        if self.current_tok.type != T_IDENTIFIER:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected property (like 'size')"))
        property_token = self.current_tok
        self.advance()

        if self.current_tok.type != T_GREATER:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected '>'"))
        op_token = self.current_tok
        self.advance()

        if self.current_tok.type != T_NUMBER:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected a number (like '100')"))
        value_token = self.current_tok
        self.advance()

        return res.success(WhereNode(property_token, op_token, value_token))

    def parse_count_command(self):
        res = ParseResult()
        start_pos = self.current_tok.pos_start.copy()
        self.advance() # Skip COUNT
        end_pos = self.current_tok.pos_end.copy()
        return res.success(CountNode(start_pos, end_pos))

    def parse_draw_box_command(self):
        res = ParseResult()
        self.advance() # Skip DRAW_BOX
        
        if self.current_tok.type != T_IDENTIFIER:
             return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected 'color'"))
        self.advance() # Skip 'color'
        
        if self.current_tok.type != T_EQUALS:
             return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected '='"))
        self.advance()
        
        if self.current_tok.type != T_IDENTIFIER:
             return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected color name (e.g., 'yellow')"))
        color_token = self.current_tok
        self.advance()
        
        return res.success(DrawBoxNode(color_token))

    def parse_save_command(self):
        res = ParseResult()
        self.advance() # Skip SAVE
        
        if self.current_tok.type != T_STRING:
            return res.failure(InvalidSyntaxError(self.current_tok.pos_start, self.current_tok.pos_end, "Expected a String (like \"output.jpg\")"))
        path_token = self.current_tok
        self.advance()
        
        return res.success(SaveNode(path_token))
