
import pandas as pd

def search_queue(file_path, keywords):
    try:
        df = pd.read_excel(file_path, sheet_name='Active Queue')
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return

    found = []
    for index, row in df.iterrows():
        site_name = str(row['Site']).lower()
        for kw in keywords:
            if kw.lower() in site_name:
                found.append(row.to_dict())
                break
    return found

keywords = ["cravenwood", "darnwick", "holcott", "lockmere", "marden", "tresbay"]
active_found = search_queue('/filesystem/Queue/2025-07-14_Active_Queue_Report.xlsx', keywords)
print("Active Queue Found:")
for f in active_found:
    print(f)

def search_holds(file_path, keywords):
    try:
        df = pd.read_excel(file_path, sheet_name='Holds')
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return

    found = []
    for index, row in df.iterrows():
        site_name = str(row['Site']).lower()
        for kw in keywords:
            if kw.lower() in site_name:
                found.append(row.to_dict())
                break
    return found

holds_found = search_holds('/filesystem/Queue/2025-07-14_On_Hold_Queue_Report.xlsx', keywords)
print("\nOn Hold Queue Found:")
for f in holds_found:
    print(f)
