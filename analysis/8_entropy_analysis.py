"""Step 8: Compute and analyze spatial entropy of the crowd.

This script computes the spatial entropy (disorder) of agent distribution
over time to test if the system follows the Second Law of Thermodynamics.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle


def load_data(filename='simulation_data.pkl'):
    """Load simulation data from file.

    Args:
        filename: Input filename

    Returns:
        dict: Simulation data
    """
    filepath = os.path.join('results', filename)
    print(f"Loading data from {filepath}...")

    with open(filepath, 'rb') as f:
        data = pickle.load(f)

    print(f"Data loaded: {len(data['timestamps'])} timesteps")
    print()

    return data


def compute_spatial_entropy(agent_data, grid_resolution=0.5, env_width=30, env_height=20):
    """Calculate spatial entropy using Shannon entropy.

    Args:
        agent_data: List of agent states at one timestep
        grid_resolution: Grid cell size
        env_width: Environment width
        env_height: Environment height

    Returns:
        float: Spatial entropy in bits
    """
    # Create grid
    nx = int(env_width / grid_resolution)
    ny = int(env_height / grid_resolution)

    # Count agents per cell
    counts = np.zeros((nx, ny))
    for agent in agent_data:
        x, y = agent['x'], agent['y']
        i = int(x / grid_resolution)
        j = int(y / grid_resolution)

        if 0 <= i < nx and 0 <= j < ny:
            counts[i, j] += 1

    # Convert to probabilities
    total = len(agent_data)
    if total == 0:
        return 0.0

    probabilities = counts.flatten() / total

    # Remove zeros (log(0) undefined)
    probabilities = probabilities[probabilities > 0]

    # Shannon entropy: H = -Σ p_i * log2(p_i)
    H = -np.sum(probabilities * np.log2(probabilities))

    return H


def compute_type_mixing_entropy(agent_data):
    """Calculate type mixing entropy.

    Args:
        agent_data: List of agent states at one timestep

    Returns:
        float: Type mixing entropy in bits
    """
    # Count each type
    type_counts = {'dancer': 0, 'drinker': 0, 'wallflower': 0}

    for agent in agent_data:
        agent_type = agent['type']
        if agent_type in type_counts:
            type_counts[agent_type] += 1

    # Convert to probabilities
    total = len(agent_data)
    if total == 0:
        return 0.0

    probabilities = np.array([count / total for count in type_counts.values()])

    # Remove zeros
    probabilities = probabilities[probabilities > 0]

    # Shannon entropy
    H = -np.sum(probabilities * np.log2(probabilities))

    return H


def compute_all_entropies(data, grid_resolution=0.5):
    """Compute entropies for all timesteps.

    Args:
        data: Simulation data
        grid_resolution: Grid cell size

    Returns:
        dict: Entropy data
    """
    print("="*60)
    print("COMPUTING ENTROPY")
    print("="*60)
    print(f"Grid resolution: {grid_resolution}m")
    print()

    env_width = data['metadata']['environment_width']
    env_height = data['metadata']['environment_height']

    # Maximum possible entropy (uniform distribution)
    nx = int(env_width / grid_resolution)
    ny = int(env_height / grid_resolution)
    max_spatial_entropy = np.log2(nx * ny)
    max_type_entropy = np.log2(3)  # 3 agent types

    print(f"Maximum spatial entropy: {max_spatial_entropy:.2f} bits")
    print(f"Maximum type entropy: {max_type_entropy:.2f} bits")
    print()

    print(f"Processing {len(data['timestamps'])} timesteps...")
    print()

    spatial_entropy_history = []
    type_entropy_history = []

    # Process each timestep
    for idx, (t, agent_data) in enumerate(zip(data['timestamps'], data['agent_data'])):
        H_spatial = compute_spatial_entropy(agent_data, grid_resolution, env_width, env_height)
        H_type = compute_type_mixing_entropy(agent_data)

        spatial_entropy_history.append(H_spatial)
        type_entropy_history.append(H_type)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{len(data['timestamps'])} timesteps")

    print()
    print(f"Entropy computation complete!")
    print()

    # Analyze entropies
    analyze_entropies(spatial_entropy_history, type_entropy_history, data['timestamps'],
                      max_spatial_entropy, max_type_entropy)

    # Package results
    result = {
        'spatial_entropy': np.array(spatial_entropy_history),
        'type_entropy': np.array(type_entropy_history),
        'max_spatial_entropy': max_spatial_entropy,
        'max_type_entropy': max_type_entropy,
        'timestamps': data['timestamps'],
        'grid_resolution': grid_resolution,
        'metadata': data['metadata']
    }

    return result


def analyze_entropies(spatial_entropy_history, type_entropy_history, timestamps,
                      max_spatial_entropy, max_type_entropy):
    """Analyze entropy evolution.

    Args:
        spatial_entropy_history: Spatial entropy over time
        type_entropy_history: Type mixing entropy over time
        timestamps: Time values
        max_spatial_entropy: Maximum possible spatial entropy
        max_type_entropy: Maximum possible type entropy
    """
    print("="*60)
    print("ENTROPY ANALYSIS")
    print("="*60)
    print()

    H_spatial = np.array(spatial_entropy_history)
    H_type = np.array(type_entropy_history)

    print("Spatial Entropy:")
    print(f"  Initial:  {H_spatial[0]:.3f} bits ({H_spatial[0]/max_spatial_entropy*100:.1f}% of max)")
    print(f"  Final:    {H_spatial[-1]:.3f} bits ({H_spatial[-1]/max_spatial_entropy*100:.1f}% of max)")
    print(f"  Change:   {H_spatial[-1] - H_spatial[0]:+.3f} bits")
    print(f"  Maximum:  {max_spatial_entropy:.3f} bits")
    print()

    # Second Law test
    if H_spatial[-1] > H_spatial[0]:
        print("Spatial Entropy: INCREASED")
        print("  -> Agents became more spread out (disorder increased)")
        print("  -> Consistent with 2nd Law of Thermodynamics")
    elif H_spatial[-1] < H_spatial[0]:
        print("Spatial Entropy: DECREASED")
        print("  -> Agents became more clustered (order increased)")
        print("  -> System is DRIVEN (goal forces create order)")
        print("  -> Violates 2nd Law (but expected - not a closed system!)")
    else:
        print("Spatial Entropy: CONSTANT")
        print("  -> Equilibrium distribution maintained")
    print()

    print("Type Mixing Entropy:")
    print(f"  Initial:  {H_type[0]:.3f} bits ({H_type[0]/max_type_entropy*100:.1f}% of max)")
    print(f"  Final:    {H_type[-1]:.3f} bits ({H_type[-1]/max_type_entropy*100:.1f}% of max)")
    print(f"  Change:   {H_type[-1] - H_type[0]:+.3f} bits")
    print(f"  Maximum:  {max_type_entropy:.3f} bits (equal mix of types)")
    print()

    # Statistics
    print("Entropy Statistics:")
    print(f"  Spatial entropy - Mean: {np.mean(H_spatial):.3f}, Std: {np.std(H_spatial):.3f}")
    print(f"  Type entropy - Mean: {np.mean(H_type):.3f}, Std: {np.std(H_type):.3f}")
    print()

    # Trend analysis
    # Linear fit to detect trends
    t = np.arange(len(H_spatial))
    spatial_slope = np.polyfit(t, H_spatial, 1)[0]
    type_slope = np.polyfit(t, H_type, 1)[0]

    print("Entropy Trends (per timestep):")
    print(f"  Spatial: {spatial_slope:+.6f} bits/step")
    print(f"  Type:    {type_slope:+.6f} bits/step")
    print()


def save_entropy_data(entropy_data, filename='entropy_data.pkl'):
    """Save entropy data to file.

    Args:
        entropy_data: Entropy data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving entropy data to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(entropy_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Entropy data saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Configuration
    GRID_RESOLUTION = 0.5  # meters per cell

    # Load simulation data
    data = load_data('simulation_data.pkl')

    # Compute entropies
    entropy_data = compute_all_entropies(data, grid_resolution=GRID_RESOLUTION)

    # Save results
    save_entropy_data(entropy_data, 'entropy_data.pkl')

    print("="*60)
    print("ENTROPY ANALYSIS COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/9_temperature_analysis.py' to compute temperature")
    print("  - Or run 'python analysis/visualize.py' to visualize entropy evolution")
    print()
