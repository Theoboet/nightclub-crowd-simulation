"""Check agent speeds when in their preferred zones."""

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

# Analyze speeds at final timestep (equilibrium)
final_agent_data = data['agent_data'][-1]

print("="*60)
print("AGENT SPEED ANALYSIS (Final State, t=60s)")
print("="*60)
print()

# Collect speeds
speeds = []
speeds_in_preferred = []

for agent in final_agent_data:
    vx = agent['vx']
    vy = agent['vy']
    speed = np.sqrt(vx**2 + vy**2)
    speeds.append(speed)

    # Check if in preferred zone (simplified)
    # We don't have zone info in saved data, so estimate by speed

print(f"All Agents:")
print(f"  Mean speed:   {np.mean(speeds):.3f} m/s")
print(f"  Median speed: {np.median(speeds):.3f} m/s")
print(f"  Max speed:    {np.max(speeds):.3f} m/s")
print(f"  Min speed:    {np.min(speeds):.3f} m/s")
print()

# Speed distribution
speed_ranges = [
    (0.0, 0.1, "Nearly stationary"),
    (0.1, 0.3, "Very slow"),
    (0.3, 0.5, "Slow"),
    (0.5, 1.0, "Medium"),
    (1.0, 1.5, "Fast"),
    (1.5, 3.0, "Very fast")
]

print("Speed Distribution:")
for low, high, label in speed_ranges:
    count = sum(1 for s in speeds if low <= s < high)
    pct = (count / len(speeds) * 100) if len(speeds) > 0 else 0
    print(f"  {label:18s} ({low:.1f}-{high:.1f} m/s): {count:3d} ({pct:5.1f}%)")
print()

# Find speed threshold that would classify ~30% as stationary
sorted_speeds = sorted(speeds)
threshold_30pct = sorted_speeds[int(len(sorted_speeds) * 0.3)]

print(f"Suggested speed threshold to classify ~30% as stationary: {threshold_30pct:.3f} m/s")
print()

# Check time_in_zone values
times_in_zone = [agent.get('time_in_zone', 0.0) for agent in final_agent_data]
print(f"Time in Zone Statistics:")
print(f"  Mean:   {np.mean(times_in_zone):.1f} seconds")
print(f"  Median: {np.median(times_in_zone):.1f} seconds")
print(f"  Max:    {np.max(times_in_zone):.1f} seconds")
print(f"  Agents with time_in_zone > 5s: {sum(1 for t in times_in_zone if t > 5.0)}")
print()
