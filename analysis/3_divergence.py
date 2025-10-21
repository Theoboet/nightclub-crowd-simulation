"""Step 3: Compute divergence field and test incompressibility.

This script computes the divergence (∇·v) of the velocity field to analyze
if the crowd behaves like an incompressible fluid.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle
from scipy import stats


def load_velocity_fields(filename='velocity_fields.pkl'):
    """Load velocity field data from file.

    Args:
        filename: Input filename

    Returns:
        dict: Velocity field data
    """
    filepath = os.path.join('results', filename)
    print(f"Loading velocity fields from {filepath}...")

    with open(filepath, 'rb') as f:
        data = pickle.load(f)

    print(f"Velocity fields loaded: {data['velocity_fields'].shape}")
    print()

    return data


def compute_divergence(velocity_field, dx, dy):
    """Compute divergence field (∇·v = ∂vx/∂x + ∂vy/∂y).

    Args:
        velocity_field: Velocity field array of shape (nx, ny, 2)
        dx: Grid spacing in x-direction
        dy: Grid spacing in y-direction

    Returns:
        ndarray: Divergence field of shape (nx, ny)
    """
    vx = velocity_field[:, :, 0]
    vy = velocity_field[:, :, 1]

    # Compute numerical derivatives using central differences
    dvx_dx = np.gradient(vx, dx, axis=0)
    dvy_dy = np.gradient(vy, dy, axis=1)

    divergence = dvx_dx + dvy_dy

    return divergence


def compute_all_divergences(velocity_data):
    """Compute divergence fields for all timesteps.

    Args:
        velocity_data: Velocity field data

    Returns:
        dict: Divergence field data
    """
    print("="*60)
    print("COMPUTING DIVERGENCE FIELDS")
    print("="*60)
    print()

    velocity_fields = velocity_data['velocity_fields']
    count_fields = velocity_data['count_fields']
    dx = dy = velocity_data['grid_resolution']

    num_timesteps = velocity_fields.shape[0]
    print(f"Processing {num_timesteps} timesteps...")
    print(f"Grid spacing: dx = dy = {dx}m")
    print()

    # Storage for divergence fields
    all_divergences = []

    # Compute divergence for each timestep
    for idx, vel_field in enumerate(velocity_fields):
        div_field = compute_divergence(vel_field, dx, dy)
        all_divergences.append(div_field)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{num_timesteps} timesteps")

    all_divergences = np.array(all_divergences)  # shape: (nt, nx, ny)

    print()
    print(f"Divergence fields computed!")
    print(f"Shape: {all_divergences.shape}")
    print()

    # Perform statistical analysis
    analyze_divergence(all_divergences, count_fields)

    # Package results
    result = {
        'divergence_fields': all_divergences,
        'velocity_fields': velocity_fields,
        'count_fields': count_fields,
        'grid_x': velocity_data['grid_x'],
        'grid_y': velocity_data['grid_y'],
        'grid_resolution': velocity_data['grid_resolution'],
        'timestamps': velocity_data['timestamps'],
        'metadata': velocity_data['metadata']
    }

    return result


def analyze_divergence(divergence_fields, count_fields):
    """Perform statistical analysis on divergence fields.

    Args:
        divergence_fields: Array of divergence fields (nt, nx, ny)
        count_fields: Array of agent count fields (nt, nx, ny)
    """
    print("="*60)
    print("DIVERGENCE STATISTICAL ANALYSIS")
    print("="*60)
    print()

    # Only analyze cells with agents
    mask = count_fields > 0

    # Flatten all divergence values
    all_div = divergence_fields[mask].flatten()

    # Basic statistics
    print("Divergence Statistics:")
    print(f"  Mean: {np.mean(all_div):.6f} 1/s")
    print(f"  Median: {np.median(all_div):.6f} 1/s")
    print(f"  Std Dev: {np.std(all_div):.6f} 1/s")
    print(f"  Min: {np.min(all_div):.6f} 1/s")
    print(f"  Max: {np.max(all_div):.6f} 1/s")
    print()

    # Incompressibility test: is mean divergence significantly different from 0?
    t_stat, p_value = stats.ttest_1samp(all_div, 0)

    print("Incompressibility Test (t-test):")
    print(f"  Null hypothesis: Mean divergence = 0 (incompressible flow)")
    print(f"  t-statistic: {t_stat:.3f}")
    print(f"  p-value: {p_value:.6f}")
    print()

    alpha = 0.05
    if p_value < alpha:
        print(f"  Result: REJECT null hypothesis (p < {alpha})")
        print("  Conclusion: Crowd is NOT incompressible (compressible flow)")
        if np.mean(all_div) > 0:
            print("  Note: Positive mean divergence -> crowd is expanding")
        else:
            print("  Note: Negative mean divergence -> crowd is compressing")
    else:
        print(f"  Result: FAIL TO REJECT null hypothesis (p >= {alpha})")
        print("  Conclusion: Crowd behaves like an incompressible fluid")
    print()

    # Distribution analysis
    print("Divergence Distribution:")
    print(f"  25th percentile: {np.percentile(all_div, 25):.6f} 1/s")
    print(f"  50th percentile: {np.percentile(all_div, 50):.6f} 1/s")
    print(f"  75th percentile: {np.percentile(all_div, 75):.6f} 1/s")
    print()

    # Identify regions of high compression/expansion
    compression_threshold = -0.5  # Strong compression
    expansion_threshold = 0.5  # Strong expansion

    compression_cells = np.sum(all_div < compression_threshold)
    expansion_cells = np.sum(all_div > expansion_threshold)
    total_cells = len(all_div)

    print("Extreme Divergence Regions:")
    print(f"  Strong compression (div < {compression_threshold}): {compression_cells} cells ({compression_cells/total_cells*100:.1f}%)")
    print(f"  Strong expansion (div > {expansion_threshold}): {expansion_cells} cells ({expansion_cells/total_cells*100:.1f}%)")
    print()


def save_divergence_fields(divergence_data, filename='divergence_fields.pkl'):
    """Save divergence field data to file.

    Args:
        divergence_data: Divergence field data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving divergence fields to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(divergence_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Divergence fields saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Load velocity field data
    velocity_data = load_velocity_fields('velocity_fields.pkl')

    # Compute divergence fields
    divergence_data = compute_all_divergences(velocity_data)

    # Save results
    save_divergence_fields(divergence_data, 'divergence_fields.pkl')

    print("="*60)
    print("DIVERGENCE COMPUTATION COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/4_vorticity.py' to compute vorticity/curl")
    print("  - Or run 'python analysis/visualize.py' to visualize divergence field")
    print()
