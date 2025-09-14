from models.unit_model import UnitModel

class UnitManager:
    def __init__(self):
        self.model = UnitModel()

    def get_all_units(self):
        try:
            return self.model.get_all_units()
        except Exception as e:
            print(f"خطا در دریافت واحدها: {e}")
            return []
