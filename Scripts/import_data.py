
from pathlib import Path
import pandas as pd
import sqlite3

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "healthcare.db"

print("PROJECT PATH:", BASE_DIR)
print("RAW DATA PATH:", RAW_DIR)
print("DATABASE PATH:", DB_PATH)

print("\nCSV files found:")

if RAW_DIR.exists():
    for file in RAW_DIR.iterdir():
        print(file.name)
else:
    print("RAW folder not found!")

datasets = {
    "patients": "healthcare_dataset.csv",
    "medicine_inventory": "medicine_inventory.csv",
    "patient_feedback": "patient_feedback.csv"
}

connection = sqlite3.connect(DB_PATH)

for table_name, filename in datasets.items():

    file_path = RAW_DIR / filename

    print(f"\nChecking: {filename}")

    if not file_path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(file_path)

    print("Rows:", len(df))
    print("Columns:", df.columns.tolist())

    df.to_sql(
        table_name,
        connection,
        if_exists="replace",
        index=False
    )

    print("Successfully imported:", table_name)

connection.close()

print("\nIMPORT PROCESS COMPLETED")
