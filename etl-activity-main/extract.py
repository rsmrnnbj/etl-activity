import pandas as pd
import sqlite3
import os

BASE_PATH = "data/source"
STAGING_PATH = "data/Staging"

def load_csv(store_folder, db_name):
    db_path = os.path.join(STAGING_PATH, db_name)
    conn = sqlite3.connect(db_path)

    folder_path = os.path.join(BASE_PATH, store_folder)

    for file in os.listdir(folder_path):
        if file.endswith(".csv"):
            table_name = file.replace(".csv", "")
            csv_path = os.path.join(folder_path, file)

            df = pd.read_csv(csv_path)
            df.to_sql(table_name, conn, if_exists="replace", index=False)

            print(f"Loaded {table_name} into {db_name}")

    conn.close()


if __name__ == "__main__":
    load_csv("japan_store", "japan staging area.db")
    load_csv("myanmar_store", "myanmar staging area.db")
