from .core import T_GREATER


class LoadNode:
    def __init__(self, path_token):
        self.path_token = path_token
        self.path = path_token.value
    def __repr__(self):
        return f'(LOAD: {self.path})'

class FindNode:
    def __init__(self, property_token, value_token, condition_node=None):
        self.property = property_token.value
        self.value = value_token.value
        self.condition = condition_node
        self.pos_start = property_token.pos_start
        self.pos_end = (condition_node or value_token).pos_end
    def __repr__(self):
        return f'(FIND: {self.property}={self.value}, WHERE: {self.condition})'
        
class WhereNode:
    def __init__(self, property_token, op_token, value_token):
        self.property = property_token.value
        self.op_token = op_token
        self.value = value_token.value
        self.pos_start = property_token.pos_start
        self.pos_end = value_token.pos_end
    def __repr__(self):
        return f'({self.property} {self.op_token.type} {self.value})'

class CountNode:
    def __init__(self, pos_start, pos_end):
        self.pos_start = pos_start
        self.pos_end = pos_end
    def __repr__(self):
        return f'(COUNT)'

class DrawBoxNode:
    def __init__(self, color_token):
        self.color_token = color_token
        self.color_value = color_token.value
        self.pos_start = color_token.pos_start 
        self.pos_end = color_token.pos_end
    def __repr__(self):
        return f'(DRAW_BOX: color={self.color_value})'

class SaveNode:
    def __init__(self, path_token):
        self.path_token = path_token
        self.path = path_token.value
        self.pos_start = path_token.pos_start
        self.pos_end = path_token.pos_end
    def __repr__(self):
        return f'(SAVE: {self.path})'


class FindCategoryNode:
    def __init__(self, category_token):
        self.category = category_token.value
        self.pos_start = category_token.pos_start
        self.pos_end = category_token.pos_end
    def __repr__(self):
        return f'(FIND_CATEGORY: {self.category})'


class ListCategoriesNode:
    def __init__(self):
        self.pos_start = None
        self.pos_end = None
    def __repr__(self):
        return '(LIST_CATEGORIES)'
