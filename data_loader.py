# File: data_loader.py
import pandas as pd
from db_connection import connect_db

def load_data(csv_path):
    df = pd.read_csv(csv_path)
    conn = connect_db()
    try:
        with conn.cursor() as cur:
            for _, row in df.iterrows():
                # countries
                cur.execute(
                    "INSERT INTO countries (name) "
                    "VALUES (%s) "
                    "ON DUPLICATE KEY UPDATE name = name",
                    (row['country'],)
                )
                cur.execute("SELECT id FROM countries WHERE name=%s", (row['country'],))
                country_id = cur.fetchone()[0]

                # products
                cur.execute(
                    "INSERT INTO products (name, category) "
                    "VALUES (%s, %s) "
                    "ON DUPLICATE KEY UPDATE category=VALUES(category)",
                    (row['product'], row['category'])
                )
                cur.execute("SELECT id FROM products WHERE name=%s", (row['product'],))
                product_id = cur.fetchone()[0]

                # trade_records
                cur.execute(
                    "INSERT INTO trade_records "
                    "(country_id, product_id, year, volume, value) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (country_id, product_id, row['year'], row['volume'], row['value'])
                )
        conn.commit()
    finally:
        conn.close()
