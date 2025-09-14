from models.category_model import CategoryModel

class CategoryManager:
    def __init__(self):
        self.model = CategoryModel()

    def get_all_categories(self):
        try:
            return self.model.get_all_categories()
        except Exception as e:
            print(f"خطا در دریافت دسته‌بندی‌ها: {e}")
            return []
