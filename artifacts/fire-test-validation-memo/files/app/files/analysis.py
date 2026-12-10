import pandas as pd

df = pd.read_csv('Projects/CFDME-2025-041_Ocotillo_WUI/Validation/E119_companion_sim_results.csv', comment='#')

# Limits
avg_limit = 21.0 + 139.0
max_limit = 21.0 + 181.0

# Find when max reaches limit
max_time = df[df['T_unexposed_max_C'] >= max_limit]['time_min'].iloc[0]
# Find when avg reaches limit
avg_time = df[df['T_unexposed_avg_C'] >= avg_limit]['time_min'].iloc[0]

print(f"Simulation Max Limit {max_limit} reached at: {max_time} min")
print(f"Simulation Avg Limit {avg_limit} reached at: {avg_time} min")

# Test values
test_max_time = 129
test_avg_time = 163

print(f"Test Max Time: {test_max_time} min")
print(f"Test Avg Time: {test_avg_time} min")

# Separation in test
test_sep = test_avg_time - test_max_time
# Separation in simulation
sim_sep = avg_time - max_time

print(f"Test separation: {test_sep} min")
print(f"Sim separation: {sim_sep} min")

# Governing point above 9-point mean at governance
# At governance (max_time), what is the avg temp?
avg_at_max_time = df[df['time_min'] == max_time]['T_unexposed_avg_C'].values[0]
# At governance (test_max_time), what is the avg temp? (Wait, the test report doesn't give this, but we can assume the limit)
# No, the question asks "how far the governing point sits above the nine point mean at governance in each"
# "Governance" in the test is at 129 min.
# "Governance" in the simulation is at max_time.

# For the test, we need the 9-point mean at 129 min.
# The test report doesn't give the 9-point mean at 129 min.
# Wait, "how far the governing point sits above the nine point mean at governance in each".
# In the simulation, the governing point is the max temperature at max_time.
# The nine-point mean is the avg temperature at max_time.
# So the difference is max_temp(max_time) - avg_temp(max_time).

# In the test, the governing point is the max temperature at 129 min.
# The nine-point mean is the avg temperature at 129 min.
# Do we have the test's 9-point mean at 129 min?
# We have the test's average rise endurance at 163 min.
# This doesn't give us the 9-point mean at 129 min.

# Let's re-read.
# "how far the governing point sits above the nine point mean at governance in each"
# Maybe "the nine point mean at governance" refers to something else?
# "at governance" means at the time the governing criterion is met.

# Let's see if there's any other info in the files.
