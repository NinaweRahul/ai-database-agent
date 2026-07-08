import os
import pandas as pd
from sqlalchemy import create_engine

# 1. Create a directory named 'db' if it doesn't exist yet
os.makedirs("db", exist_ok=True)
database_file_path = "./db/test.db"

# 2. Initialize a local SQLite database engine connection string
# The three slashes 'sqlite:///' tell Python this is a local file database
engine = create_engine(f'sqlite:///{database_file_path}')

# 3. Read your local CSV data and fill blank data points with 0
csv_path = "./data/all-states-history.csv"
print("Reading local CSV file...")
df = pd.read_csv(csv_path).fillna(value=0)

# 4. Push the data into a SQL table named 'all_states_history'
print("Migrating data into SQLite table...")
df.to_sql(
    name='all_states_history',
    con=engine,
    if_exists='replace', # Overwrite the table if it already exists
    index=False          # Do not save the spreadsheet row numbers as a column
)

print(f"Success! Relational database created securely at: {database_file_path}")