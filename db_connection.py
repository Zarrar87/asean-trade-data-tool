# File: db_connection.py
import mysql.connector
from mysql.connector import errorcode
import threading

_db_initialized = False
_db_init_lock = threading.Lock()

def connect_db():
    """Return a connection to the ASEAN trade database."""
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='1234',
        database='asean_trade_db',
        charset='utf8mb4',
        autocommit=False
    )

def init_database():
    """Create database and all tables if they don’t exist."""
    global _db_initialized
    with _db_init_lock:
        if _db_initialized:
            return

        # 1) Create the database
        cnx = mysql.connector.connect(host='localhost', user='root', password='1234')
        cursor = cnx.cursor()
        cursor.execute(
            "CREATE DATABASE IF NOT EXISTS asean_trade_db "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cnx.commit()
        cursor.close()
        cnx.close()

        # 2) Connect to new database and create tables
        cnx = connect_db()
        try:
            with cnx.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS countries (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(255) UNIQUE NOT NULL
                    )
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS products (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(255) UNIQUE NOT NULL,
                        category VARCHAR(255)
                    )
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS trade_records (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        country_id INT NOT NULL,
                        product_id INT NOT NULL,
                        year INT,
                        volume FLOAT,
                        value FLOAT,
                        FOREIGN KEY (country_id)
                          REFERENCES countries(id) ON DELETE CASCADE,
                        FOREIGN KEY (product_id)
                          REFERENCES products(id) ON DELETE CASCADE
                    )
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(255) UNIQUE NOT NULL,
                        password VARCHAR(60) NOT NULL,
                        role ENUM('admin','user') NOT NULL DEFAULT 'user'
                    )
                """)
            cnx.commit()
            _db_initialized = True
            print("[✔] Database initialized.")
        except mysql.connector.Error as err:
            print(f"[✖] DB init error: {err}")
            raise
        finally:
            cnx.close()

# Ensure init_database runs as soon as this module is imported
init_database()
