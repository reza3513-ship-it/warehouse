from config.db_connector import UniversalDBConnector

class WarehouseModel:
    def __init__(self):
        self.db = UniversalDBConnector()

    def fetch_all(self):
        query = "SELECT id, name FROM warehouses ORDER BY name"
        self.db.execute(query)
        return self.db.fetchall()
