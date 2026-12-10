import pandas as pd

def read_landscape_comments(path):
    try:
        xl = pd.ExcelFile(path)
        df = xl.parse('Comment Response Log')
        # The columns seem to be: Item, Discipline, Comment Ref, Owner, Due Date, Status, Notes
        # Let's find the column names.
        print("Columns:", df.columns.tolist())
        
        # Cleaning up column names if necessary (some might be NaN or have spaces)
        # Based on the output, it looks like the headers are at index 2.
        # Let's re-parse properly.
        
        df = xl.parse('Comment Response Log', skiprows=2)
        # The first few rows might be junk, let's see.
        # Actually, looking at the output, the column names are in the row that has 'Item', 'Discipline', etc.
        
        # Let's try to find the row where 'Item' is present.
        for i, row in df.iterrows():
            if row.iloc[0] == 'Item' or row.iloc[0] == 1:
                df.columns = df.iloc[i]
                df = df.iloc[i+1:]
                break
        
        # Filter for Landscape
        landscape_df = df[df['Discipline'].str.contains('Landscape', na=False)]
        print(landscape_df)
        
    except Exception as e:
        print(f"Error reading {path}: {e}")

read_landscape_comments('Correspondence/DSR_Ph3_Resubmittal_Tracker.xlsx')
