from typing import List, Tuple
from models.product_model import ProductModel
from models.transaction_model import TransactionModel
from models.user_model import UserModel

class TransactionManager:
    def __init__(self):
        self.transaction_model = TransactionModel()
        self.product_model = ProductModel()
        self.user_model = UserModel()

    def get_products(self) -> List[Tuple[int, str]]:
        """📦 لیست کالاها برای لیست کشویی"""
        return self.product_model.get_id_name_list()

    def get_users(self) -> List[Tuple[int, str]]:
        """👤 لیست کاربران برای لیست کشویی"""
        return self.user_model.get_id_name_list()

    def get_product_quantity(self, product_id: int) -> int:
        """📊 گرفتن موجودی فعلی کالا"""
        return self.product_model.get_quantity(product_id)

    def insert_transaction(
        self,
        product_id: int,
        action: str,
        quantity: int,
        sd_number: str,
        user_id: int,
        date: str
    ) -> None:
        """📝 ثبت تراکنش و به‌روزرسانی موجودی"""
        self.transaction_model.insert(product_id, action, quantity, sd_number, user_id, date)
        current_qty = self.get_product_quantity(product_id)
        new_qty = current_qty + quantity if "ورود" in action else current_qty - quantity
        self.product_model.update_quantity(product_id, new_qty)

    def validate_transaction(self, product_id: int, action: str, quantity: int) -> Tuple[bool, str]:
        """
        ✅ بررسی اعتبار تراکنش قبل از ثبت
        """
        if quantity <= 0:
            return False, "❌ مقدار باید بیشتر از صفر باشد"

        valid_actions = ["ورود دائمی", "ورود موقت", "خروج دائمی", "خروج موقت"]
        if action not in valid_actions:
            return False, f"❌ نوع سند نامعتبر است: {action}"

        current_qty = self.get_product_quantity(product_id)
        if "خروج" in action and quantity > current_qty:
            return False, f"❌ موجودی کافی نیست (فعلی: {current_qty})"

        return True, "✅ تراکنش معتبر است"

    def get_recent_logs(self, limit: int = 50) -> List[Tuple]:
        """📄 گرفتن آخرین تراکنش‌ها برای نمایش در جدول"""
        return self.transaction_model.fetch_recent(limit)
