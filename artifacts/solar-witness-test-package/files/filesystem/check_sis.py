
import pandas as pd

def check_municipal_in_sis(sis_path, municipal_sites):
    try:
        df = pd.read_excel(sis_path, sheet_name='SIS Backlog')
    except Exception as e:
        print(f"Error reading {sis_path}: {e}")
        return

    found = []
    for index, row in df.iterrows():
        site_name = str(row['Site']).lower() # Assuming there is a 'Site' column. Let me check columns first.
        # ...
    # Wait, I need to know the columns.
    print("Columns in SIS Backlog:", df.columns.tolist())
    print(df.head())

# Let's just list all rows and check for site names.
df = pd.read_excel('/filesystem/Studies/SIS_Backlog_Status_2025-07.xlsx', sheet_name='SIS Backlog')
municipal_keywords = ["cravenwood", "darnwick", "holcott", "lockmere", "marden", "tresbay"]

print("Checking SIS Backlog for municipal sites...")
for index, row in df.iterrows():
    row_text = " ".join(str(val) for val in row.values).lower()
    for kw in municipal_keywords:
        if kw in row_text:
            print(f"Found match in row {index}: {row_text}")

