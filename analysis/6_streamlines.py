"""Step 6: Compute streamlines to visualize flow paths.

This script computes streamlines (flow trajectories) from the velocity field
to visualize how agents flow through the nightclub space.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle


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


def compute_streamlines(velocity_field, grid_x, grid_y, start_points, step_size=0.3, max_steps=5000):
    """Compute streamlines from starting points.

    Args:
        velocity_field: Velocity field array of shape (nx, ny, 2)
        grid_x: x-coordinates of grid cells
        grid_y: y-coordinates of grid cells
        start_points: List of (x, y) starting positions
        step_size: Integration step size (increased to 0.3 for longer traces)
        max_steps: Maximum number of steps per streamline (increased to 5000)

    Returns:
        list: List of streamlines, each being a list of (x, y) points
    """
    streamlines = []

    dx = grid_x[1] - grid_x[0] if len(grid_x) > 1 else 1.0
    dy = grid_y[1] - grid_y[0] if len(grid_y) > 1 else 1.0

    for start_x, start_y in start_points:
        streamline = [(start_x, start_y)]
        x, y = start_x, start_y

        for _ in range(max_steps):
            # Find grid cell
            i = int((x - grid_x[0]) / dx)
            j = int((y - grid_y[0]) / dy)

            # Check bounds
            if i < 0 or i >= len(grid_x) or j < 0 or j >= len(grid_y):
                break

            # Get velocity at this point
            vx = velocity_field[i, j, 0]
            vy = velocity_field[i, j, 1]

            # Check if velocity is too small (stagnation point)
            # MUCH more permissive threshold: 0.001 instead of 0.01
            speed = np.sqrt(vx**2 + vy**2)
            if speed < 0.001:
                break

            # Take step in direction of velocity
            x += vx * step_size
            y += vy * step_size

            streamline.append((x, y))

            # Check if we've left the domain
            if x < grid_x[0] or x > grid_x[-1] or y < grid_y[0] or y > grid_y[-1]:
                break

        streamlines.append(streamline)

    return streamlines


def generate_starting_points(grid_x, grid_y, num_points=50):
    """Generate starting points for streamlines.

    Args:
        grid_x: x-coordinates of grid
        grid_y: y-coordinates of grid
        num_points: Number of starting points

    Returns:
        list: List of (x, y) starting positions
    """
    # Create a grid of starting points
    x_min, x_max = grid_x[0], grid_x[-1]
    y_min, y_max = grid_y[0], grid_y[-1]

    # Generate points on a regular grid
    points_per_dim = int(np.sqrt(num_points))
    x_starts = np.linspace(x_min, x_max, points_per_dim)
    y_starts = np.linspace(y_min, y_max, points_per_dim)

    start_points = []
    for x in x_starts:
        for y in y_starts:
            start_points.append((x, y))

    return start_points


def compute_all_streamlines(velocity_data, num_points=50, timestep_indices=None):
    """Compute streamlines for selected timesteps.

    Args:
        velocity_data: Velocity field data
        num_points: Number of streamline starting points
        timestep_indices: Indices of timesteps to process (if None, use sample)

    Returns:
        dict: Streamline data
    """
    print("="*60)
    print("COMPUTING STREAMLINES")
    print("="*60)
    print()

    velocity_fields = velocity_data['velocity_fields']
    grid_x = velocity_data['grid_x']
    grid_y = velocity_data['grid_y']
    timestamps = velocity_data['timestamps']

    # Generate starting points
    start_points = generate_starting_points(grid_x, grid_y, num_points)
    print(f"Generated {len(start_points)} starting points")
    print()

    # Select timesteps to process (sample to avoid too much computation)
    if timestep_indices is None:
        # Sample 10 timesteps evenly spaced
        timestep_indices = np.linspace(0, len(velocity_fields)-1, min(10, len(velocity_fields)), dtype=int)

    print(f"Computing streamlines for {len(timestep_indices)} timesteps...")
    print()

    # Compute streamlines for each timestep
    all_streamlines = []

    for idx in timestep_indices:
        vel_field = velocity_fields[idx]
        t = timestamps[idx]

        streamlines = compute_streamlines(vel_field, grid_x, grid_y, start_points)
        all_streamlines.append({
            'timestep': idx,
            'time': t,
            'streamlines': streamlines
        })

        print(f"Computed streamlines for t={t:.1f}s (timestep {idx})")

    print()
    print(f"Streamlines computed for {len(all_streamlines)} timesteps!")
    print()

    # Analyze streamlines
    analyze_streamlines(all_streamlines)

    # Package results
    result = {
        'streamlines_data': all_streamlines,
        'start_points': start_points,
        'grid_x': grid_x,
        'grid_y': grid_y,
        'metadata': velocity_data['metadata']
    }

    return result


def analyze_streamlines(all_streamlines):
    """Analyze streamline characteristics.

    Args:
        all_streamlines: List of streamline data for multiple timesteps
    """
    print("="*60)
    print("STREAMLINE ANALYSIS")
    print("="*60)
    print()

    # Compute statistics across all timesteps
    all_lengths = []
    all_num_points = []

    for sl_data in all_streamlines:
        for streamline in sl_data['streamlines']:
            all_num_points.append(len(streamline))

            # Compute streamline length
            length = 0.0
            for i in range(len(streamline) - 1):
                x1, y1 = streamline[i]
                x2, y2 = streamline[i+1]
                length += np.sqrt((x2-x1)**2 + (y2-y1)**2)
            all_lengths.append(length)

    print("Streamline Statistics:")
    print(f"  Mean length: {np.mean(all_lengths):.2f} m")
    print(f"  Median length: {np.median(all_lengths):.2f} m")
    print(f"  Max length: {np.max(all_lengths):.2f} m")
    print()
    print(f"  Mean points per streamline: {np.mean(all_num_points):.1f}")
    print(f"  Median points per streamline: {np.median(all_num_points):.1f}")
    print()

    # Classify streamlines
    short = np.sum(np.array(all_lengths) < 1.0)
    medium = np.sum((np.array(all_lengths) >= 1.0) & (np.array(all_lengths) < 5.0))
    long_lines = np.sum(np.array(all_lengths) >= 5.0)
    total = len(all_lengths)

    print("Streamline Classification:")
    print(f"  Short (< 1m): {short} ({short/total*100:.1f}%)")
    print(f"  Medium (1-5m): {medium} ({medium/total*100:.1f}%)")
    print(f"  Long (>= 5m): {long_lines} ({long_lines/total*100:.1f}%)")
    print()


def save_streamlines(streamline_data, filename='streamlines.pkl'):
    """Save streamline data to file.

    Args:
        streamline_data: Streamline data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving streamlines to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(streamline_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Streamlines saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Configuration
    NUM_STARTING_POINTS = 150  # Number of streamline seeds (increased from 50)

    # Load velocity field data
    velocity_data = load_velocity_fields('velocity_fields.pkl')

    # Compute streamlines
    streamline_data = compute_all_streamlines(velocity_data, num_points=NUM_STARTING_POINTS)

    # Save results
    save_streamlines(streamline_data, 'streamlines.pkl')

    print("="*60)
    print("STREAMLINE COMPUTATION COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/visualize.py' to visualize streamlines")
    print()
