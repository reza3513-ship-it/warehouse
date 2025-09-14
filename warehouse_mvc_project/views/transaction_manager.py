from models.transaction_model import TransactionModel
from models.product_model import ProductModel
from models.user_model import UserModel

class TransactionManager:
    def __init__(self):
        self.transaction_model = TransactionModel()
        self.product_model = ProductModel()
        self.user_model = UserModel()

    def get_products(self):
        return self.product_model.get_id_name_list()

    def get_users(self):
        return self.user_model.get_id_name_list()

    def get_product_quantity(self, product_id):
        return self.product_model.get_quantity(product_id)

    def insert_transaction(self, product_id, action, quantity, sd_number, user_id, date):
        # ثبت تراکنش در جدول لاگ
        self.transaction_model.insert(product_id, action, quantity, sd_number, user_id, date)

        # به‌روزرسانی موجودی کالا
        current_qty = self.get_product_quantity(product_id)
        if "ورود" in action:
            new_qty = current_qty + quantity
        else:
            new_qty = max(0, current_qty - quantity)

        self.product_model.update_quantity(product_id, new_qty)
