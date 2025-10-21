"""Step 2: Compute and save velocity field from simulation data.

This script processes collected agent data and computes the velocity field
by binning agents into a spatial grid and averaging their velocities.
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
    print(f"Environment: {data['metadata']['environment_width']}m x {data['metadata']['environment_height']}m")
    print()

    return data


def compute_velocity_field(agent_data, grid_resolution, env_width, env_height):
    """Compute velocity field from agent data at a single timestep.

    Args:
        agent_data: List of agent states at one timestep
        grid_resolution: Grid cell size in meters
        env_width: Environment width
        env_height: Environment height

    Returns:
        tuple: (velocity_field, count_field, grid_x, grid_y)
            velocity_field: shape (nx, ny, 2) containing (vx, vy) at each cell
            count_field: shape (nx, ny) containing number of agents per cell
            grid_x: x-coordinates of grid cells
            grid_y: y-coordinates of grid cells
    """
    # Create grid
    grid_x = np.arange(0, env_width, grid_resolution)
    grid_y = np.arange(0, env_height, grid_resolution)
    nx, ny = len(grid_x), len(grid_y)

    # Initialize fields
    velocity_field = np.zeros((nx, ny, 2))
    count_field = np.zeros((nx, ny))

    # Bin agents into grid
    for agent in agent_data:
        x, y = agent['x'], agent['y']
        vx, vy = agent['vx'], agent['vy']

        # Find grid cell indices
        i = int(x / grid_resolution)
        j = int(y / grid_resolution)

        # Check bounds
        if 0 <= i < nx and 0 <= j < ny:
            velocity_field[i, j, 0] += vx
            velocity_field[i, j, 1] += vy
            count_field[i, j] += 1

    # Average velocities (avoid division by zero)
    mask = count_field > 0
    velocity_field[mask, 0] /= count_field[mask]
    velocity_field[mask, 1] /= count_field[mask]

    return velocity_field, count_field, grid_x, grid_y


def compute_all_velocity_fields(data, grid_resolution=0.5):
    """Compute velocity fields for all timesteps.

    Args:
        data: Simulation data
        grid_resolution: Grid cell size in meters

    Returns:
        dict: Processed velocity field data
    """
    print("="*60)
    print("COMPUTING VELOCITY FIELDS")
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

    # Storage for all velocity fields
    all_velocity_fields = []
    all_count_fields = []

    # Process each timestep
    for idx, (t, agent_data) in enumerate(zip(data['timestamps'], data['agent_data'])):
        vel_field, count_field, grid_x, grid_y = compute_velocity_field(
            agent_data, grid_resolution, env_width, env_height
        )

        all_velocity_fields.append(vel_field)
        all_count_fields.append(count_field)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{len(data['timestamps'])} timesteps")

    # Convert to numpy arrays
    all_velocity_fields = np.array(all_velocity_fields)  # shape: (nt, nx, ny, 2)
    all_count_fields = np.array(all_count_fields)  # shape: (nt, nx, ny)

    print()
    print(f"Velocity fields computed!")
    print(f"Shape: {all_velocity_fields.shape}")
    print()

    # Compute statistics
    speeds = np.sqrt(all_velocity_fields[:,:,:,0]**2 + all_velocity_fields[:,:,:,1]**2)
    mask = all_count_fields > 0
    avg_speed = np.mean(speeds[mask])
    max_speed = np.max(speeds[mask])

    print("Velocity statistics:")
    print(f"  Average speed: {avg_speed:.3f} m/s")
    print(f"  Maximum speed: {max_speed:.3f} m/s")
    print()

    # Package results
    result = {
        'velocity_fields': all_velocity_fields,
        'count_fields': all_count_fields,
        'grid_x': grid_x,
        'grid_y': grid_y,
        'grid_resolution': grid_resolution,
        'timestamps': data['timestamps'],
        'metadata': data['metadata']
    }

    return result


def save_velocity_fields(velocity_data, filename='velocity_fields.pkl'):
    """Save velocity field data to file.

    Args:
        velocity_data: Velocity field data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving velocity fields to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(velocity_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Velocity fields saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Configuration
    GRID_RESOLUTION = 0.5  # meters per grid cell

    # Load simulation data
    data = load_data('simulation_data.pkl')

    # Compute velocity fields
    velocity_data = compute_all_velocity_fields(data, grid_resolution=GRID_RESOLUTION)

    # Save results
    save_velocity_fields(velocity_data, 'velocity_fields.pkl')

    print("="*60)
    print("VELOCITY FIELD COMPUTATION COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/3_divergence.py' to compute divergence")
    print("  - Or run 'python analysis/visualize.py' to visualize velocity field")
    print()
