from queue import Queue

from quantguard.config import settings
from clickhouse_driver import Client


class ClickHouseConnector:
    _instance = None
    origin_execute = None
    connect_pool = Queue()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_config(self):
        args = {}
        if settings.CLICKHOUSE.HOST:
            args["host"] = settings.CLICKHOUSE.HOST
        if settings.CLICKHOUSE.PORT:
            args["port"] = settings.CLICKHOUSE.PORT
        if settings.CLICKHOUSE.USERNAME:
            args["user"] = settings.CLICKHOUSE.USERNAME
        if settings.CLICKHOUSE.PASSWORD:
            args["password"] = settings.CLICKHOUSE.PASSWORD
        if settings.CLICKHOUSE.HOST:
            args["database"] = settings.CLICKHOUSE.DATABASE
        if settings.CLICKHOUSE.TIMEOUT:
            args["connect_timeout"] = settings.CLICKHOUSE.TIMEOUT
        return args

    def execute(self, query, params=None, with_column_types=False):
        client = self.__get_client()
        result = client.execute(query, params, types_check=True, with_column_types=with_column_types)
        self.__put_client(client)
        return result

    def __get_client(self):
        if self.connect_pool.qsize() > 0:
            client = self.connect_pool.get_nowait()
            if client is None:
                return self.__get_client()
            return client
        else:
            args = self.get_config()
            client = Client(**args)
            return client

    def __put_client(self, client):
        self.connect_pool.put(client)


if __name__ == "__main__":
    db = ClickHouseConnector()
    delete_sql = f"""
                   ALTER TABLE balance DELETE 
                   WHERE (name, exchange, market_type, asset) IN ('kenny', 'binance', 'MARGIN', 'USDT')
                   """

    result = db.execute(delete_sql)
    print(result)
