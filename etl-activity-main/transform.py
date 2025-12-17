import sqlite3
import pandas as pd
import os 

JPY_TO_USD = 0.0067

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STAGING_DIR = os.path.join(BASE_DIR, 'data', 'Staging')
TRANSFORMATION_DIR = os.path.join(BASE_DIR, 'data', 'Transformation')
TRANSFORMATION_DB = os.path.join(TRANSFORMATION_DIR, 'transformation layer.db')


def clean_sqlite_table(staging_db_name, country):
    
    staging_db = os.path.join(STAGING_DIR, staging_db_name)
    conn = sqlite3.connect(staging_db)
    store_prefix = country.lower()

    # read all 5 tables
    try:
        sales_df = pd.read_sql("SELECT * FROM sales_data", conn)
        customer_df = pd.read_sql(f"SELECT * FROM {store_prefix}_Customers", conn)
        item_df = pd.read_sql(f"SELECT * FROM {store_prefix}_items", conn)
        payment_df = pd.read_sql(f"SELECT * FROM {store_prefix}_payment", conn)
        branch_df = pd.read_sql(f"SELECT * FROM {store_prefix}_branch", conn)
        
        conn.close()
    except Exception as e:
        print(f"Error reading tables from {staging_db_name}: {e}")
        conn.close()
        return pd.DataFrame()


    #  clean column names and drop duplicates
    
    for df in [sales_df, customer_df, item_df, payment_df, branch_df]:
        df.columns = df.columns.str.replace("'", "", regex=False).str.strip().str.lower()
        
        df.drop_duplicates(inplace=True)
        
    if 'id' in customer_df.columns:
        customer_df.rename(columns={'id': 'customer_id'}, inplace=True)
    if 'id' in item_df.columns:
        item_df.rename(columns={'id': 'product_id'}, inplace=True)
    if 'id' in payment_df.columns:
        payment_df.rename(columns={'id': 'payment'}, inplace=True)
    if 'id' in branch_df.columns:
        branch_df.rename(columns={'id': 'branch_id'}, inplace=True)

    # merges
    merged_df = pd.merge(sales_df, customer_df, on='customer_id', how='left', suffixes=('', '_customer'))
    merged_df = pd.merge(merged_df, item_df, on='product_id', how='left', suffixes=('', '_item'))
    merged_df = pd.merge(merged_df, payment_df, on='payment', how='left', suffixes=('', '_payment'))
    merged_df = pd.merge(merged_df, branch_df, on='branch_id', how='left', suffixes=('', '_branch'))

    CRITICAL_COLS = ['product_id', 'customer_id', 'quantity', 'price', 'date']
    merged_df.dropna(subset=CRITICAL_COLS, inplace=True)

    if 'date' in merged_df.columns:
        merged_df['date'] = pd.to_datetime(merged_df['date'], errors='coerce')
        merged_df.dropna(subset=['date'], inplace=True)

    # standardize 
    merged_df["country"] = country
    
    if 'price' in merged_df.columns:
        merged_df["price"] = pd.to_numeric(merged_df["price"], errors='coerce')
    else:
        merged_df["price"] = 0.0

    if country == "Japan":
        merged_df["item_price_usd"] = merged_df["price"] * JPY_TO_USD
    else:
        merged_df["item_price_usd"] = merged_df["price"]
        
    
    final_cols = [col for col in merged_df.columns if not col.endswith(('_item', '_customer', '_payment', '_branch'))]
    merged_df = merged_df.filter(final_cols)
    
    return merged_df


if __name__ == "__main__":
    os.makedirs(TRANSFORMATION_DIR, exist_ok=True)
    
    japan_df = clean_sqlite_table("japan staging area.db", "Japan")
    myanmar_df = clean_sqlite_table("myanmar staging area.db", "Myanmar")

    if not japan_df.empty and not myanmar_df.empty:
        final_df = pd.concat([japan_df, myanmar_df], ignore_index=True)
        
        conn = sqlite3.connect(TRANSFORMATION_DB)
        final_df.to_sql("transformed_sales", conn, if_exists="replace", index=False)
        conn.close()
        
        print(f"\nTransformation completed successfully. Saved {len(final_df)} records.")
    else:
        print("\nTransformation failed because one or both staging datasets were empty.")