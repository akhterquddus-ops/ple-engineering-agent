import pandas as pd

df = pd.read_excel('Studies/ALN-214_AMI_Interval_Load_Export.xlsx', skiprows=3)
df.columns = ['Timestamp', 'Feeder_Load_kW']
df['Timestamp'] = pd.to_datetime(df['Timestamp'])

# Filter for daytime window 10:00 - 16:00
daytime_df = df[(df['Timestamp'].dt.hour >= 10) & (df['Timestamp'].dt.hour < 16)]
min_daytime_load = daytime_df['Feeder_Load_kW'].min()

print(f"Minimum Load (overall): {df['Feeder_Load_kW'].min()} kW")
print(f"Minimum Load (daytime 10:00-16:00): {min_daytime_load} kW")
