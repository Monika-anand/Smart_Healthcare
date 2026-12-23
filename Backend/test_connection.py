
from db_connection import get_tables, get_table_count

# Check database tables
tables = get_tables()

print("Available Database Tables:")
print(tables)

# Display record counts
for table in tables:
    count = get_table_count(table)
    print(f"{table}: {count} records")
