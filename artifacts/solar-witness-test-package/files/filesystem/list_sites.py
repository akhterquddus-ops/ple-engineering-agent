
import pandas as pd

df = pd.read_excel('/filesystem/Queue/2025-07-14_Active_Queue_Report.xlsx', sheet_name='Active Queue')
print(df['Site'].tolist())
