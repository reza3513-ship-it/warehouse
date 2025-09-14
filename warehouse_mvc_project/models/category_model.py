from config.db_connector import UniversalDBConnector


class CategoryModel:
    def __init__(self):
        self.db = UniversalDBConnector()

    def fetch_all(self):
        query = "SELECT id, name FROM categories ORDER BY name"
        self.db.execute(query)
        return self.db.fetchall()
    
    def get_id_name_list(self):
        query = "SELECT id, name FROM products ORDER BY name"
        self.db.execute(query)
        return self.db.fetchall()
    def get_all_products(self):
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
    def get_all_categories(self):
        query = """
            SELECT id, name, prefix
            FROM categories
            WHERE is_active = 1
            ORDER BY name
        """
        return self.db.fetchall_from(query)