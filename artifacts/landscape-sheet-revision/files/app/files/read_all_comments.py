import pandas as pd

def read_all_comments(path):
    try:
        xl = pd.ExcelFile(path)
        df = xl.parse('Comment Response Log')
        for i, row in df.iterrows():
            if row.iloc[0] == 'Item' or row.iloc[0] == 1:
                df.columns = df.iloc[i]
                df = df.iloc[i+1:]
                break
        
        # Search for L-4 in any column
        for idx, row in df.iterrows():
            if any("L-4" in str(val) for val in row):
                print(f"Row {idx}: {row.to_dict()}")
    except Exception as e:
        print(f"Error reading {path}: {e}")

read_all_comments('Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx')
