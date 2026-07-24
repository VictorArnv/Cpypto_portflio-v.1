import sqlite3
from datetime import datetime
from config import DB_FILE


class AssetDB:
    def __init__(self):
        self.conn = sqlite3.connect(DB_FILE)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        """
        Создаёт таблицу assets, если она ещё не существует.
        Здесь мы используем SQL-команду CREATE TABLE IF NOT EXISTS.
        """
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            quantity REAL NOT NULL,
            buy_price REAL NOT NULL,
            last_price REAL,
            last_updated TEXT
            );
            """
        )
        self.conn.commit()

    def add_asset(self, ticker, name, quantity, buy_price):
        """
        Добавляет новый актив в таблицу assets.
        Параметры:
        - ticker: строка, например "BTC"
        - name: строка, например "Bitcoin"
        - quantity: число, например 0.5
        - buy_price: число, например 30000.0 (цена покупки в USD)

        last_price и last_updated пока оставляем NULL (None в Python),
        их будем обновлять через API позже.
        """
        try:
            self.cursor.execute(
                """
                INSERT INTO assets (ticker, name, quantity, buy_price, last_price, last_updated)            
                VALUES (?,?,?,?,?,?);
                """,
                (ticker, name, quantity, buy_price, None, None)
            )
            self.conn.commit()
            print(f"Актив {ticker} добавлен!")
            return True
        except sqlite3.IntegrityError as e:
            # Это ошибка, если тикер уже существует (у нас UNIQUE)
            print(f"❌ Актив с тикером {ticker} уже существует, используйте пункт 5 меню для изменения актива. Детали: {e}")
            return False
        except Exception as e:
            print(f"❌ Ошибка при добавлении актива: {e}")
            return False
        
    def get_all_assets(self):
        """
        Возвращает список всех активов из таблицы.
        Каждый актив — это кортеж (id, ticker, name, quantity, buy_price, last_price, last_updated).
        """
        self.cursor.execute("SELECT id, ticker, name, quantity, buy_price, last_price, last_updated FROM assets;")
        rows = self.cursor.fetchall()
        return rows
    
    def update_last_price(self, ticker, price):
        """
        Обновляет last_price и last_updated для заданного тикера.
        Пока просто подготовим этот метод, позже будем вызывать его из API-модуля.
        """
        timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
        try:
            self.cursor.execute(
                """
                UPDATE assets
                SET last_price = ?, last_updated = ?
                WHERE ticker = ?;
                """,
                (price, timestamp, ticker)
            )
            if self.cursor.rowcount == 0:
                print(f"❌ Тикер {ticker} не найден в базе.")
                return False
            self.conn.commit()
            print(f"✅ Цена для {ticker} обновлена: {price}")
            return True
        except Exception as e:
            print(f"❌ Ошибка при обновлении цены: {e}")
            return False
        
    def get_all_tickers(self):
        """
        Возвращает список всех тикеров в базе.
        Например: ["BTC", "ETH"]
        """ 
        self.cursor.execute("SELECT ticker FROM assets;")
        rows = self.cursor.fetchall()
        return [row[0] for row in rows]
    
    def delete_asset_by_id(self, asset_id):
        """
        Удаляет актив по его ID.
        Возвращает True, если что-то удалено, False — если нет.
        """
        try:
            self.cursor.execute(
                "DELETE FROM assets WHERE id = ?;",
                (asset_id,)
            )
            if self.cursor.rowcount == 0:
                print(f"❌ Актив с ID {asset_id} не найден.")
                return False
            self.conn.commit()
            print(f"✅ Актив с ID {asset_id} удалён.")
            return True
        except Exception as e:
            print(f"❌ Ошибка при удалении актива: {e}")
            return False


    def update_asset_position(self, asset_id, quantity=None, buy_price= None):
        """
        Обновляет количество и/или цену покупки для актива по ID.
        Если какой-то параметр None — он не обновляется.
        """
        try:
            self.cursor.execute(
                "SELECT quantity, buy_price FROM assets WHERE id = ?;",
                (asset_id,)
            )
            row = self.cursor.fetchone()
            if row is None:
                print(f"❌ Актив с ID {asset_id} не найден.")
                return False
            
            current_quantity, current_buy_price = row

            new_quantity = quantity if quantity is not None else current_quantity
            new_buy_price = buy_price if buy_price is not None else current_buy_price

            self.cursor.execute(
                """
                UPDATE assets
                SET quantity = ?, buy_price = ?
                WHERE id = ?;
                """,
                (new_quantity, new_buy_price, asset_id)
            )
            self.conn.commit()
            print(f"✅ Актив с ID {asset_id} обновлён.")
            return True
        except Exception as e:
            print(f"❌ Ошибка при обновлении актива: {e}")
            return False


    def close(self):
        self.conn.close()

