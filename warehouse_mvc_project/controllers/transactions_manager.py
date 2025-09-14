from models.transactions_model import TransactionsModel

class TransactionsManager:
    def __init__(self):
        self.model = TransactionsModel()

    def get_all_transactions(self):
        try:
            return self.model.get_all_transactions()
        except Exception as e:
            print(f"خطا در دریافت تراکنش‌ها: {e}")
            return []

    def insert_transaction(self, data):
        try:
            self.model.insert_transaction(data)
        except Exception as e:
            print(f"خطا در ثبت تراکنش: {e}")
            raise

    # سایر متدهای مورد نیاز...
