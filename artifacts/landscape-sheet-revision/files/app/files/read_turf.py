import pandas as pd

def read_excel(path):
    try:
        xl = pd.ExcelFile(path)
        for sheet_name in xl.sheet_names:
            print(f"Sheet: {sheet_name}")
            df = xl.parse(sheet_name)
            print(df)
            print("-" * 20)
    except Exception as e:
        print(f"Error reading {path}: {e}")

read_excel('Design-Drafting/Landscape/DSR_Ph3_Turf_Planting_Tabulation.xlsx')
