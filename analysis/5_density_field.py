"""Step 5: Compute density field and analyze crowding patterns.

This script computes the crowd density field (people per square meter)
and identifies congested regions.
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


def compute_density_field(agent_data, grid_resolution, env_width, env_height):
    """Compute density field from agent data at a single timestep.

    Args:
        agent_data: List of agent states at one timestep
        grid_resolution: Grid cell size in meters
        env_width: Environment width
        env_height: Environment height

    Returns:
        tuple: (density_field, grid_x, grid_y)
            density_field: shape (nx, ny) containing agents per m²
            grid_x: x-coordinates of grid cells
            grid_y: y-coordinates of grid cells
    """
    # Create grid
    grid_x = np.arange(0, env_width, grid_resolution)
    grid_y = np.arange(0, env_height, grid_resolution)
    nx, ny = len(grid_x), len(grid_y)

    # Initialize density field
    density_field = np.zeros((nx, ny))

    # Count agents in each cell
    for agent in agent_data:
        x, y = agent['x'], agent['y']

        # Find grid cell indices
        i = int(x / grid_resolution)
        j = int(y / grid_resolution)

        # Check bounds
        if 0 <= i < nx and 0 <= j < ny:
            density_field[i, j] += 1

    # Convert to density (people per m²)
    cell_area = grid_resolution ** 2
    density_field /= cell_area

    return density_field, grid_x, grid_y


def compute_all_density_fields(data, grid_resolution=0.5):
    """Compute density fields for all timesteps.

    Args:
        data: Simulation data
        grid_resolution: Grid cell size in meters

    Returns:
        dict: Processed density field data
    """
    print("="*60)
    print("COMPUTING DENSITY FIELDS")
    print("="*60)
    print(f"Grid resolution: {grid_resolution}m")
    print(f"Processing {len(data['timestamps'])} timesteps...")
    print()

    env_width = data['metadata']['environment_width']
    env_height = data['metadata']['environment_height']

    # Compute grid dimensions
    nx = int(env_width / grid_resolution)
    ny = int(env_height / grid_resolution)
    print(f"Grid size: {nx} x {ny} cells")
    print()

    # Storage for all density fields
    all_density_fields = []

    # Process each timestep
    for idx, (t, agent_data) in enumerate(zip(data['timestamps'], data['agent_data'])):
        density_field, grid_x, grid_y = compute_density_field(
            agent_data, grid_resolution, env_width, env_height
        )

        all_density_fields.append(density_field)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{len(data['timestamps'])} timesteps")

    # Convert to numpy arrays
    all_density_fields = np.array(all_density_fields)  # shape: (nt, nx, ny)

    print()
    print(f"Density fields computed!")
    print(f"Shape: {all_density_fields.shape}")
    print()

    # Analyze density
    analyze_density(all_density_fields)

    # Package results
    result = {
        'density_fields': all_density_fields,
        'grid_x': grid_x,
        'grid_y': grid_y,
        'grid_resolution': grid_resolution,
        'timestamps': data['timestamps'],
        'metadata': data['metadata']
    }

    return result


def analyze_density(density_fields):
    """Perform statistical analysis on density fields.

    Args:
        density_fields: Array of density fields (nt, nx, ny)
    """
    print("="*60)
    print("DENSITY STATISTICAL ANALYSIS")
    print("="*60)
    print()

    # Only analyze non-zero cells
    mask = density_fields > 0
    densities = density_fields[mask]

    # Basic statistics
    print("Density Statistics (people/m²):")
    print(f"  Mean: {np.mean(densities):.3f}")
    print(f"  Median: {np.median(densities):.3f}")
    print(f"  Std Dev: {np.std(densities):.3f}")
    print(f"  Min: {np.min(densities):.3f}")
    print(f"  Max: {np.max(densities):.3f}")
    print()

    # Distribution
    print("Density Distribution:")
    print(f"  25th percentile: {np.percentile(densities, 25):.3f} people/m²")
    print(f"  50th percentile: {np.percentile(densities, 50):.3f} people/m²")
    print(f"  75th percentile: {np.percentile(densities, 75):.3f} people/m²")
    print(f"  95th percentile: {np.percentile(densities, 95):.3f} people/m²")
    print()

    # Crowding classification
    print("Crowding Classification:")
    sparse = np.sum(densities < 0.5)
    comfortable = np.sum((densities >= 0.5) & (densities < 2.0))
    dense = np.sum((densities >= 2.0) & (densities < 4.0))
    dangerous = np.sum(densities >= 4.0)
    total = len(densities)

    print(f"  Sparse (< 0.5): {sparse} cells ({sparse/total*100:.1f}%)")
    print(f"  Comfortable (0.5-2.0): {comfortable} cells ({comfortable/total*100:.1f}%)")
    print(f"  Dense (2.0-4.0): {dense} cells ({dense/total*100:.1f}%)")
    print(f"  Dangerous (>= 4.0): {dangerous} cells ({dangerous/total*100:.1f}%)")
    print()

    # Temporal evolution
    mean_density_over_time = np.mean(density_fields, axis=(1, 2))
    print("Density Evolution Over Time:")
    print(f"  Initial mean density: {mean_density_over_time[0]:.3f} people/m²")
    print(f"  Final mean density: {mean_density_over_time[-1]:.3f} people/m²")

    # Check if density is increasing or decreasing
    if mean_density_over_time[-1] > mean_density_over_time[0]:
        print(f"  Trend: Increasing (agents clustering)")
    elif mean_density_over_time[-1] < mean_density_over_time[0]:
        print(f"  Trend: Decreasing (agents spreading)")
    else:
        print(f"  Trend: Stable")
    print()


def save_density_fields(density_data, filename='density_fields.pkl'):
    """Save density field data to file.

    Args:
        density_data: Density field data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving density fields to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(density_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Density fields saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Configuration
    GRID_RESOLUTION = 0.5  # meters per grid cell

    # Load simulation data
    data = load_data('simulation_data.pkl')

    # Compute density fields
    density_data = compute_all_density_fields(data, grid_resolution=GRID_RESOLUTION)

    # Save results
    save_density_fields(density_data, 'density_fields.pkl')

    print("="*60)
    print("DENSITY FIELD COMPUTATION COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/6_streamlines.py' to compute streamlines")
    print("  - Or run 'python analysis/visualize.py' to visualize density field")
    print()
