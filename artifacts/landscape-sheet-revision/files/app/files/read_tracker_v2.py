import pandas as pd

def read_excel(path):
    try:
        xl = pd.ExcelFile(path)
        for sheet_name in xl.sheet_names:
            print(f"--- Sheet: {sheet_name} ---")
            df = xl.parse(sheet_name)
            # Printing all columns to see them
            print(df.to_string())
            print("\n")
    except Exception as e:
        print(f"Error reading {path}: {e}")

read_excel('Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx')
