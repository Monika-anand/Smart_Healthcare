
import sqlite3
from pathlib import Path

# Find the main project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Database file location
DB_PATH = BASE_DIR / "database" / "healthcare.db"


def get_connection():
    """
    Create and return a SQLite database connection.
    """

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. "
            "Please run the dataset import script first."
        )

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection

def get_predictions():
    """Retrieve all saved patient prediction records."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM predictions
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        return [dict(row) for row in records]

    finally:
        connection.close()


def get_tables():
    """
    Retrieve all available database table names.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )

        tables = [row["name"] for row in cursor.fetchall()]

        return tables

    finally:
        connection.close()


def get_table_count(table_name):
    """
    Return the number of records in a table.
    """

    allowed_tables = get_tables()

    if table_name not in allowed_tables:
        raise ValueError("Table not found")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')

        return cursor.fetchone()[0]

    finally:
        connection.close()


def create_prediction_table():
    """Create table to store patient prediction history."""

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                condition TEXT NOT NULL,
                admission_type TEXT NOT NULL,
                predicted_days REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_prediction(age, gender, condition, admission_type, predicted_days):
    """Save prediction details into database."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO predictions
            (age, gender, condition, admission_type, predicted_days)
            VALUES (?, ?, ?, ?, ?)
        """, (age, gender, condition, admission_type, predicted_days))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

