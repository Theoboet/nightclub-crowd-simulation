"""Check how many agents become stationary over time."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pickle
import numpy as np

# Load simulation data
filepath = os.path.join('results', 'simulation_data.pkl')
print(f"Loading data from {filepath}...")

with open(filepath, 'rb') as f:
    data = pickle.load(f)

print(f"Data loaded: {len(data['timestamps'])} timesteps")
print()

# Analyze stationary status over time
print("="*60)
print("STATIONARY AGENT ANALYSIS")
print("="*60)
print()

# Sample at different times
sample_times = [0, 10, 20, 30, 40, 50, 59]  # seconds

for t_sec in sample_times:
    # Find closest timestep
    timestep_idx = int(t_sec / 0.1)
    if timestep_idx >= len(data['agent_data']):
        continue

    agent_data = data['agent_data'][timestep_idx]

    stationary_count = 0
    moving_count = 0

    # Count stationary vs moving
    for agent in agent_data:
        if agent.get('is_stationary', False):
            stationary_count += 1
        else:
            moving_count += 1

    total = stationary_count + moving_count
    stationary_pct = (stationary_count / total * 100) if total > 0 else 0

    print(f"t = {t_sec}s:")
    print(f"  Stationary: {stationary_count:3d} ({stationary_pct:5.1f}%)")
    print(f"  Moving:     {moving_count:3d} ({(100-stationary_pct):5.1f}%)")
    print()

# Analyze final state
final_agent_data = data['agent_data'][-1]

stationary_by_type = {}
total_by_type = {}

for agent in final_agent_data:
    agent_type = agent['type']

    if agent_type not in stationary_by_type:
        stationary_by_type[agent_type] = 0
        total_by_type[agent_type] = 0

    total_by_type[agent_type] += 1

    if agent.get('is_stationary', False):
        stationary_by_type[agent_type] += 1

print("Final State (t = 60s) - By Type:")
print("-" * 60)
for agent_type in ['dancer', 'drinker', 'wallflower']:
    if agent_type in total_by_type:
        total = total_by_type[agent_type]
        stationary = stationary_by_type[agent_type]
        pct = (stationary / total * 100) if total > 0 else 0
        print(f"  {agent_type.capitalize():12s}: {stationary:3d}/{total:3d} stationary ({pct:5.1f}%)")
print()

print("="*60)
print("INTERPRETATION")
print("="*60)
print()
print("Stationary agents are those who have been in their preferred")
print("zone for >5 seconds and are moving slowly (<0.3 m/s).")
print()
print("These agents are 'settled' and other agents will now navigate")
print("around them instead of following them, creating more realistic")
print("crowd flow patterns.")
print()
