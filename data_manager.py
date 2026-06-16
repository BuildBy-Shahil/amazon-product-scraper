import sqlite3
import os

class Manager:
    def __init__(self):
        """Create DataBase in APPDATA"""
        self.path = os.getenv("APPDATA")
        self.folder = os.path.join(self.path, "Amazon_Product")

        if not os.path.exists(self.folder):
            os.makedirs(self.folder)
        self.file = os.path.join(self.folder, "product.db")

        """Setup SQLite"""
        self.conn = sqlite3.connect(self.file, check_same_thread=False)
        self.cursor = self.conn.cursor()

        """Create TABLE if not exist"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asin TEXT UNIQUE,
                product_type TEXT NOT NULL,
                product_name TEXT NOT NULL UNIQUE,
                price_symbol VARCHAR(1) NOT NULL,
                price INT NOT NULL,
                deliver_time TEXT NOT NULL,
                product_url TEXT NOT NULL UNIQUE,
                scraped_time TEXT NOT NULL
            )
        """)

    def insert_products(self, products, status_label):
        """Insert data into Products.dv, products <- table"""
        inserted = 0
        skipped = 0
        query = "INSERT OR IGNORE INTO products(asin, product_type, product_name, price_symbol , price, deliver_time, product_url, scraped_time) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
        for product in products:
            self.cursor.execute(query, [product["asin"], product["product_type"], product["name"], product["price_symbol"], product["price"], product["deliver_time"], product["link"], product["scraped_time"]])

            if self.cursor.rowcount:
                inserted += 1
            else:
                skipped += 1

        self.conn.commit()
        status_label.config(text="Success...")
        return inserted, skipped

    def fetch_item(self, search_kw):
        data = []
        self.cursor.execute("SELECT * FROM products WHERE LOWER(product_type) = LOWER(?)", [search_kw])
        rows = self.cursor.fetchall()
        for r in rows:
            data.append(
                {
                    "Type": r[2],
                    "Name": r[3],
                    "Price": f"{r[4]}{r[5]}",
                    "Delivery_Time": r[6],
                    "Link": r[7],
                    "Time": r[8]
                }
            )
        return data