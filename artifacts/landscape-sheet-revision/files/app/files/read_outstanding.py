import pandas as pd

def read_outstanding_items(path):
    try:
        xl = pd.ExcelFile(path)
        df = xl.parse('Outstanding Items')
        # The headers are in row 2 (index 2)
        for i, row in df.iterrows():
            if row.iloc[0] == '#' or row.iloc[0] == 1:
                df.columns = df.iloc[i]
                df = df.iloc[i+1:]
                break
        print(df.to_string())
    except Exception as e:
        print(f"Error reading {path}: {e}")

read_outstanding_items('Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx')
