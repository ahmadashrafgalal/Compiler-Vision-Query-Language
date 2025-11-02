import cv2
from ultralytics import YOLO
from cocohelper.coco_helper import _COCOHelper

from .nodes import LoadNode, FindNode, CountNode, DrawBoxNode, SaveNode, FindCategoryNode, ListCategoriesNode
from .core import T_GREATER


class Executor:
    def __init__(self, model_path='yolov8n.pt'):
        print("Executor: Loading YOLO model...")
        self.model = YOLO(model_path)
        
        self._coco = _COCOHelper()
        self.id_to_name_map = {}
        for cat_name, items in self._coco.categories.items():
            for cls_id, cls_name in items.items():
                self.id_to_name_map[cls_id] = cls_name

        self.color_map = {
            "red": (0, 0, 255), "green": (0, 255, 0), "blue": (255, 0, 0),
            "yellow": (0, 255, 255), "white": (255, 255, 255)
        }
        print("Executor: Tools are ready.")

        self.current_image = None
        self.image_with_boxes = None
        self.found_objects = []

    def run(self, ast_nodes):
        print("\n--- 🚀 EXECUTING VQL ---")
        try:
            for node in ast_nodes:
                if isinstance(node, LoadNode):
                    self.visit_LoadNode(node)
                elif isinstance(node, FindNode):
                    self.visit_FindNode(node)
                elif isinstance(node, CountNode):
                    self.visit_CountNode(node)
                elif isinstance(node, DrawBoxNode):
                    self.visit_DrawBoxNode(node)
                elif isinstance(node, FindCategoryNode):
                    self.visit_FindCategoryNode(node)
                elif isinstance(node, ListCategoriesNode):
                    self.visit_ListCategoriesNode(node)
                elif isinstance(node, SaveNode):
                    self.visit_SaveNode(node)
            
            print("--- ✅ VQL Execution Finished ---")
        
        except Exception as e:
            print(f"--- ❌ VQL Runtime Error ---")
            print(e)

    def visit_LoadNode(self, node):
        image_path = node.path 
        self.current_image = cv2.imread(image_path)
        if self.current_image is None:
            raise FileNotFoundError(f"Could not load image from '{image_path}'.")
        
        self.image_with_boxes = self.current_image.copy()
        print(f"Executed LOAD: '{image_path}' successfully.")

    def visit_FindNode(self, node):
        if self.current_image is None:
            raise Exception("Cannot FIND: No image loaded. Use LOAD first.")

        print(f"Executing FIND: object='{node.value}'")
        if getattr(self, 'last_category', None):
            print(f"-> Using last selected category: {self.last_category}")

        results_list = self.model(self.current_image, verbose=False)
        self.found_objects = []

        for box in results_list[0].boxes:
            cls_id = int(box.cls[0])
            if getattr(self, 'last_category_ids', None):
                if cls_id not in self.last_category_ids:
                    continue
            obj_name = self.id_to_name_map.get(cls_id, "Unknown")
            coords = box.xyxy[0].cpu().numpy().astype(int)
            x1, y1, x2, y2 = coords
            
            found_obj = {
                'name': obj_name,
                'area': (x2 - x1) * (y2 - y1),
                'coords': (x1, y1, x2, y2)
            }

            if node.property == 'object' and found_obj['name'] != node.value:
                continue

            if node.condition:
                cond = node.condition
                if cond.property == 'size':
                    if cond.op_token.type == T_GREATER and not (found_obj['area'] > cond.value):
                        continue
            
            self.found_objects.append(found_obj)
        
        print(f"-> Found {len(self.found_objects)} matching objects.")

    def visit_FindCategoryNode(self, node):
        """Handle FIND_CATEGORY "<category_name>" — query the cocohelper and print results."""
        category = node.category
        matched = None
        for cat in self._coco.categories.keys():
            if cat.lower() == category.lower():
                matched = cat
                break

        if matched is None:
            print(f"⚠️ Category '{category}' not found. Try 'show_all_categories()' or use a valid category name.")
            return

        class_names = self._coco.get_classes(matched)
        ids = self._coco.get_ids(matched)

        self.last_category = matched
        self.last_category_classes = class_names
        self.last_category_ids = ids

        print(f"\n--- Category: {matched} ---")
        print(f"Class names: {class_names}")
        print(f"Class IDs: {ids}")
        if self.current_image is None:
            print("Note: No image loaded. Use LOAD <path> to load an image before automatic detection.")
            return

        print("-> Running automatic detection for the selected category on the currently loaded image...")
        results_list = self.model(self.current_image, verbose=False)
        self.found_objects = []
        for box in results_list[0].boxes:
            cls_id = int(box.cls[0])
            if cls_id not in self.last_category_ids:
                continue
            obj_name = self.id_to_name_map.get(cls_id, "Unknown")
            coords = box.xyxy[0].cpu().numpy().astype(int)
            x1, y1, x2, y2 = coords
            found_obj = {
                'name': obj_name,
                'area': (x2 - x1) * (y2 - y1),
                'coords': (x1, y1, x2, y2)
            }
            self.found_objects.append(found_obj)

        print(f"-> Found {len(self.found_objects)} matching objects in category '{matched}'.")

    def visit_ListCategoriesNode(self, node):
        """Handle LIST_CATEGORIES — print full details of all categories."""
        print("\n--- Available COCO Categories & Classes ---")
        try:
            self._coco.show_all_details()
        except Exception as e:
            print(f"Error while listing categories: {e}")

    def visit_CountNode(self, node):
        print("Executing COUNT:")
        print(f"-> Result: {len(self.found_objects)}")

    def visit_DrawBoxNode(self, node):
        if self.image_with_boxes is None:
            raise Exception("Cannot DRAW_BOX: No image loaded.")
        
        color_str = node.color_value.lower()
        color_bgr = self.color_map.get(color_str, (255, 255, 255))
        
        print(f"Executing DRAW_BOX: color={color_str}")
        for obj in self.found_objects:
            x1, y1, x2, y2 = obj['coords']
            cv2.rectangle(self.image_with_boxes, (x1, y1), (x2, y2), color_bgr, 2)
        print(f"-> Drew {len(self.found_objects)} boxes.")

    def visit_SaveNode(self, node):
        if self.image_with_boxes is None:
            raise Exception("Cannot SAVE: No image has been drawn on.")
            
        print(f"Executing SAVE: Saving to '{node.path}'")
        cv2.imwrite(node.path, self.image_with_boxes)
        print("-> File saved.")
