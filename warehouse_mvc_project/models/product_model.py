from typing import Optional, Union, List, Tuple
from config.db_connector import UniversalDBConnector

class ProductModel:
    def _run_query_all(self, query: str, params: Optional[Union[List, Tuple]] = None) -> List[Tuple]:
        try:
            with UniversalDBConnector() as db:
                db.execute(query, params)
                return db.fetchall()
        except Exception as e:
            print(f"❌ DB Error (all): {e}")
            return []

    def _run_query_one(self, query: str, params: Optional[Union[List, Tuple]] = None) -> Optional[Tuple]:
        try:
            with UniversalDBConnector() as db:
                db.execute(query, params)
                return db.fetchone()
        except Exception as e:
            print(f"❌ DB Error (one): {e}")
            return None

    def _run_query_void(self, query: str, params: Optional[Union[List, Tuple]] = None) -> None:
        try:
            with UniversalDBConnector() as db:
                db.execute(query, params)
        except Exception as e:
            print(f"❌ DB Error (void): {e}")

    def get_all_products(self) -> List[Tuple]:
        query = """
            SELECT p.id, p.product_id, p.name, p.brand, p.quantity,
                   u.name AS unit_name, p.serial_number,
                   CASE WHEN p.is_valuable = 1 THEN 'ارزشمند' ELSE 'معمولی' END AS valuable_status,
                   c.name AS category_name, p.asset_tag
            FROM products p
            LEFT JOIN units u ON p.unit_id = u.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1
            ORDER BY p.id DESC
        """
        return self._run_query_all(query)

    def search_products(self, keyword: str) -> List[Tuple]:
        query = """
            SELECT p.id, p.product_id, p.name, p.brand, p.quantity,
                   u.name AS unit_name, p.serial_number,
                   CASE WHEN p.is_valuable = 1 THEN 'ارزشمند' ELSE 'معمولی' END AS valuable_status,
                   c.name AS category_name, p.asset_tag
            FROM products p
            LEFT JOIN units u ON p.unit_id = u.id
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1 AND (
                p.name LIKE ? OR p.brand LIKE ? OR p.asset_tag LIKE ? OR p.serial_number LIKE ?
            )
            ORDER BY p.id DESC
        """
        keyword_like = f"%{keyword}%"
        return self._run_query_all(query, [keyword_like] * 4)

    def get_quantity(self, product_id: int) -> int:
        query = "SELECT quantity FROM products WHERE id = ?"
        result = self._run_query_one(query, (product_id,))
        return result[0] if result else 0

    def update_quantity(self, product_id: int, new_quantity: int) -> None:
        query = "UPDATE products SET quantity = ? WHERE id = ?"
        self._run_query_void(query, (new_quantity, product_id))

    def get_id_name_list(self) -> List[Tuple]:
        query = "SELECT id, name FROM products WHERE is_active = 1 ORDER BY name"
        return self._run_query_all(query)

    def get_category_summary(self) -> List[Tuple]:
        query = """
            SELECT c.name, COUNT(p.id)
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.is_active = 1
            GROUP BY c.name
            ORDER BY COUNT(p.id) DESC
        """
        return self._run_query_all(query)

    def get_warehouse_summary(self) -> List[Tuple]:
        query = """
            SELECT w.name, SUM(p.quantity)
            FROM products p
            LEFT JOIN warehouses w ON p.warehouse_id = w.id
            WHERE p.is_active = 1
            GROUP BY w.name
        """
        return self._run_query_all(query)
