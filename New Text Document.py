# ASEAN AgroTrade Analytics Platform - Full Version

import mysql.connector
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# DB Connection
db = mysql.connector.connect(
    host='localhost',
    user='root',
    password='1234'
)
cursor = db.cursor()
cursor.execute("CREATE DATABASE IF NOT EXISTS asean_trade_db")
cursor.execute("USE asean_trade_db")


def create_tables():
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS countries (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) UNIQUE NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            category VARCHAR(255)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trade_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            country_id INT,
            product_id INT,
            year INT,
            volume FLOAT,
            value FLOAT,
            FOREIGN KEY (country_id) REFERENCES countries(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    ''')
    db.commit()


def load_sample_data():
    df = pd.read_csv('E:\\Code File\\Python Project\\Resurrection\\New folder\\sample_trade_data.csv')

    for _, row in df.iterrows():
        cursor.execute("INSERT IGNORE INTO countries (name) VALUES (%s)", (row['country'],))
        cursor.execute("SELECT id FROM countries WHERE name = %s", (row['country'],))
        country_id = cursor.fetchone()[0]

        cursor.execute("INSERT IGNORE INTO products (name, category) VALUES (%s, %s)", (row['product'], row['category']))
        cursor.execute("SELECT id FROM products WHERE name = %s", (row['product'],))
        product_id = cursor.fetchone()[0]

        cursor.execute('''
            INSERT INTO trade_records (country_id, product_id, year, volume, value)
            VALUES (%s, %s, %s, %s, %s)
        ''', (country_id, product_id, row['year'], row['volume'], row['value']))
    db.commit()


def get_dataframe():
    query = '''
        SELECT c.name AS country, p.name AS product, p.category, t.year, t.volume, t.value
        FROM trade_records t
        JOIN countries c ON t.country_id = c.id
        JOIN products p ON t.product_id = p.id
    '''
    return pd.read_sql(query, con=db)


def top_exporters(df):
    product = input("Enter product name (e.g., Fish): ").strip()
    result = df[df['product'] == product].groupby('country')['volume'].sum().sort_values(ascending=False).head(5)
    print("\nTop Exporters for", product)
    print(result)
    result.plot(kind='bar', title=f"Top Exporters of {product}")
    plt.ylabel("Total Volume")
    plt.show()


def yearly_trade_summary(df):
    summary = df.groupby('year')[['volume', 'value']].sum()
    print("\nYearly Trade Summary:")
    print(summary)
    summary.plot(kind='bar', title="Total Trade Volume and Value by Year")
    plt.ylabel("Sum")
    plt.show()


def country_growth(df):
    country = input("Enter country name (e.g., Vietnam): ").strip()
    subset = df[df['country'] == country].groupby('year')[['volume', 'value']].sum()
    print(f"\nYearly Growth for {country}")
    print(subset)
    subset.plot(title=f"{country} - Trade Growth Over Years")
    plt.ylabel("Sum")
    plt.show()


def most_traded_products(df):
    product_stats = df.groupby('product')[['volume', 'value']].sum().sort_values(by='volume', ascending=False)
    print("\nMost Traded Products by Volume:")
    print(product_stats.head(5))
    product_stats.head(5).plot(kind='bar', title="Top 5 Traded Products")
    plt.ylabel("Volume")
    plt.show()


def trade_contribution(df):
    latest_year = df['year'].max()
    latest_data = df[df['year'] == latest_year]
    contributions = latest_data.groupby('country')['value'].sum()
    total = contributions.sum()
    percent_contrib = (contributions / total * 100).sort_values(ascending=False)
    print(f"\nTrade Contribution by Country in {latest_year}:")
    print(percent_contrib)
    percent_contrib.plot(kind='pie', autopct='%1.1f%%', title=f"{latest_year} Country Trade Share")
    plt.ylabel("")
    plt.show()


def main_menu():
    create_tables()
    load_sample_data()
    df = get_dataframe()

    while True:
        print("\n--- ASEAN AgroTrade Analytics ---")
        print("1. Top 5 Exporters by Product")
        print("2. Yearly Trade Summary")
        print("3. Country-wise Trade Growth")
        print("4. Most Traded Products")
        print("5. Country Trade Contribution %")
        print("6. Exit")

        choice = input("Select option: ").strip()
        if choice == '1':
            top_exporters(df)
        elif choice == '2':
            yearly_trade_summary(df)
        elif choice == '3':
            country_growth(df)
        elif choice == '4':
            most_traded_products(df)
        elif choice == '5':
            trade_contribution(df)
        elif choice == '6':
            print("Exiting...")
            break
        else:
            print("Invalid option. Try again.")


# Start Program
if __name__ == "__main__":
    main_menu()
    cursor.close()
    db.close()
