import pandas as pd
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRESENTATION_DB = os.path.join(BASE_DIR, 'data', 'Presentation', 'BIG TABLE.db')
JPY_TO_USD = 0.0067 

def print_insight(title, series, col_name, index_name):
    print(f"--- {title} ---")
    
    df_result = series.to_frame(name=col_name)
    df_result = df_result.reset_index()
    df_result.columns.values[0] = index_name
    
    print(df_result.to_markdown(index=False), "\n")


def run_analytics():
    conn = sqlite3.connect(PRESENTATION_DB)

    try:
        df = pd.read_sql("SELECT * FROM \"BIG TABLE\"", conn) 
        conn.close()
    except Exception as e:
        print(f"ERROR: Failed to load data from presentation layer. {e}")
        print("Please ensure 'load.py' ran successfully and created the 'BIG TABLE' table.")
        conn.close()
        return
    
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    df.dropna(subset=['price', 'quantity'], inplace=True)
    df['item_price_usd'] = df['price'].where(
        df['country'] != 'Japan', 
        df['price'] * JPY_TO_USD
    )
    
    df['total_sale_usd'] = df['item_price_usd'] * df['quantity']
    
    # total sales by country
    total_sales_country = (
        df.groupby('country')['total_sale_usd'] 
        .sum()
        .sort_values(ascending=False)
        .round(2)
    )
    print_insight(
        "Total Sales by Country (USD)",
        total_sales_country,
        'Total Revenue (USD)',
        'Country'
    )

    # top 5 best selling product categories 
    top_products = (
        df.groupby('category')['total_sale_usd']
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .round(2)
    )
    print_insight(
        "Top 5 Best-Selling Product Categories (by Revenue)",
        top_products,
        'Revenue (USD)',
        'Product Category'
    )

    # top branches by location using city
    top_branches = (
        df.groupby('city')['total_sale_usd'] 
        .sum()
        .sort_values(ascending=False)
        .head(3)
        .round(2)
    )
    print_insight(
        "Top Branches by City/Location (by Revenue)",
        top_branches,
        'Revenue (USD)',
        'City/Location'
    )

    # customer Type Breakdown 
    payment_usage = (
        df['membership']
        .value_counts()
        .head(3)
    )
    print_insight(
        "Customer Type Transaction Count", 
        payment_usage,
        'Transaction Count',
        'Customer Type'
    )
    
    # average order value per country
    avg_order_value = (
        df.groupby('country')['total_sale_usd']
        .mean()
        .round(2)
    )
    print_insight(
        "Average Order Value per Country (USD)",
        avg_order_value,
        'Avg Order Value (USD)',
        'Country'
    )
    
if __name__ == "__main__":
    run_analytics()