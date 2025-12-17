import pandas as pd
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRANSFORMATION_DB = os.path.join(BASE_DIR, 'data', 'Transformation', 'transformation layer.db')
PRESENTATION_DIR = os.path.join(BASE_DIR, 'data', 'Presentation')
PRESENTATION_DB = os.path.join(PRESENTATION_DIR, 'BIG TABLE.db')

def load_presentation():
    os.makedirs(PRESENTATION_DIR, exist_ok=True)
    
    conn_transform = sqlite3.connect(TRANSFORMATION_DB)
    try:
        df = pd.read_sql("SELECT * FROM transformed_sales", conn_transform) 
        conn_transform.close()
    except Exception as e:
        print(f"Error reading from transformation layer: {e}")
        conn_transform.close()
        return

    df['total_sale_usd'] = df['item_price_usd'] * df['quantity'] 
    
    target_conn = sqlite3.connect(PRESENTATION_DB)
    
    df.to_sql(
        "consolidated_sales", 
        target_conn, 
        if_exists="replace", 
        index=False
    )
    
    target_conn.close()
    print("Load phase completed. BIG TABLE ('consolidated_sales') created successfully.")

if __name__ == "__main__":
    load_presentation()