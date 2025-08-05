# File: analytics.py
import pandas as pd
from db_connection import connect_db

def top_exporters(product_name):
    query = """
        SELECT c.name AS country, SUM(t.volume) AS total_volume
        FROM trade_records t
        JOIN countries c ON t.country_id=c.id
        JOIN products p ON t.product_id=p.id
        WHERE p.name=%s
        GROUP BY c.name
        ORDER BY total_volume DESC
        LIMIT 5
    """
    conn = connect_db()
    df = pd.read_sql(query, conn, params=(product_name,))
    conn.close()
    return df

def trade_summary_by_year():
    query = """
        SELECT year,
               SUM(volume) AS total_volume,
               SUM(value)  AS total_value
        FROM trade_records
        GROUP BY year
        ORDER BY year
    """
    conn = connect_db()
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def get_filtered_data(product_name, country=None, start_year=None, end_year=None):
    base = """
        SELECT c.name AS country,
               p.name AS product,
               t.year, t.volume, t.value
        FROM trade_records t
        JOIN countries c ON t.country_id=c.id
        JOIN products p ON t.product_id=p.id
        WHERE p.name=%s
    """
    params = [product_name]
    if country:
        base += " AND c.name=%s"
        params.append(country)
    if start_year is not None and end_year is not None:
        base += " AND t.year BETWEEN %s AND %s"
        params.extend([start_year, end_year])

    conn = connect_db()
    df = pd.read_sql(base, conn, params=params)
    conn.close()
    return df

def export_to_excel(df, filename):
    df.to_excel(filename, index=False)
