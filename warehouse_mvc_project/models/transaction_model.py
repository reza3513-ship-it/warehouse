from typing import Optional, Union, List, Tuple
from config.db_connector import UniversalDBConnector

class TransactionModel:
    def __init__(self):
        self.db = UniversalDBConnector()

    def _run_query_all(self, query: str, params: Optional[Union[List, Tuple]] = None) -> List[Tuple]:
        try:
            self.db.execute(query, params)
            return self.db.fetchall()
        except Exception as e:
            print(f"❌ DB Error (all): {e}")
            return []

    def _run_query_void(self, query: str, params: Optional[Union[List, Tuple]] = None) -> None:
        try:
            self.db.execute(query, params)
        except Exception as e:
            print(f"❌ DB Error (void): {e}")

    def insert(self, product_id: int, action: str, quantity: int, sd_number: str,
               user_id: int, date: str) -> None:
        query = """
            INSERT INTO product_logs (product_id, action, quantity, sd_number, user_id, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        self._run_query_void(query, (product_id, action, quantity, sd_number, user_id, date))

    def get_daily_summary(self) -> List[Tuple[str, str, int]]:
        query = """
            SELECT DATE(timestamp) AS day, action, SUM(quantity)
            FROM product_logs
            GROUP BY day, action
            ORDER BY day
        """
        return self._run_query_all(query)

    

    def count_all(self) -> int:
        query = "SELECT COUNT(*) FROM product_logs"
        result = self._run_query_all(query)
        return result[0][0] if result else 0
    
    def fetch_recent(self, limit: int = 50) -> List[Tuple]:
        query = """
            SELECT product_id, action, quantity, sd_number, user_id, timestamp
            FROM product_logs
            ORDER BY timestamp DESC
            LIMIT ?
        """
        return self._run_query_all(query, (limit,))
