import pandas as pd

csv_file_path = "./data/all-states-history.csv"
df = pd.read_csv(csv_file_path)

# Sanity check: confirm target data actually exists before trimming
target_date = "2021-03-05"
target_state = "AK"
check = df[(df['state'] == target_state) & (df['date'] == target_date)]

print("Target row found:", not check.empty)
if not check.empty:
    print(check[['date', 'state', 'hospitalizedIncrease']])

# Filter to just the state (keeps full date range for that state)
filtered_df = df[df['state'] == target_state]
trimmed_path = "./data/all-states-history_trimmed.csv"
filtered_df.to_csv(trimmed_path, index=False)

print(f"Trimmed file rows: {len(filtered_df)} (from {len(df)} original)")