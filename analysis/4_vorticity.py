"""Step 4: Compute vorticity/curl field and detect vortices.

This script computes the curl (∇×v) of the velocity field to detect
rotational flow patterns and vortex formation in the crowd.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle
from scipy.ndimage import label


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


def compute_curl(velocity_field, dx, dy):
    """Compute curl/vorticity field (∇×v = ∂vy/∂x - ∂vx/∂y) in 2D.

    Args:
        velocity_field: Velocity field array of shape (nx, ny, 2)
        dx: Grid spacing in x-direction
        dy: Grid spacing in y-direction

    Returns:
        ndarray: Curl field of shape (nx, ny)
    """
    vx = velocity_field[:, :, 0]
    vy = velocity_field[:, :, 1]

    # Compute numerical derivatives using central differences
    dvy_dx = np.gradient(vy, dx, axis=0)
    dvx_dy = np.gradient(vx, dy, axis=1)

    curl = dvy_dx - dvx_dy

    return curl


def compute_all_vorticities(velocity_data):
    """Compute vorticity fields for all timesteps.

    Args:
        velocity_data: Velocity field data

    Returns:
        dict: Vorticity field data
    """
    print("="*60)
    print("COMPUTING VORTICITY FIELDS")
    print("="*60)
    print()

    velocity_fields = velocity_data['velocity_fields']
    count_fields = velocity_data['count_fields']
    dx = dy = velocity_data['grid_resolution']

    num_timesteps = velocity_fields.shape[0]
    print(f"Processing {num_timesteps} timesteps...")
    print(f"Grid spacing: dx = dy = {dx}m")
    print()

    # Storage for vorticity fields
    all_vorticities = []

    # Compute vorticity for each timestep
    for idx, vel_field in enumerate(velocity_fields):
        vort_field = compute_curl(vel_field, dx, dy)
        all_vorticities.append(vort_field)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{num_timesteps} timesteps")

    all_vorticities = np.array(all_vorticities)  # shape: (nt, nx, ny)

    print()
    print(f"Vorticity fields computed!")
    print(f"Shape: {all_vorticities.shape}")
    print()

    # Perform statistical analysis
    analyze_vorticity(all_vorticities, count_fields)

    # Package results
    result = {
        'vorticity_fields': all_vorticities,
        'velocity_fields': velocity_fields,
        'count_fields': count_fields,
        'grid_x': velocity_data['grid_x'],
        'grid_y': velocity_data['grid_y'],
        'grid_resolution': velocity_data['grid_resolution'],
        'timestamps': velocity_data['timestamps'],
        'metadata': velocity_data['metadata']
    }

    return result


def analyze_vorticity(vorticity_fields, count_fields):
    """Perform statistical analysis on vorticity fields.

    Args:
        vorticity_fields: Array of vorticity fields (nt, nx, ny)
        count_fields: Array of agent count fields (nt, nx, ny)
    """
    print("="*60)
    print("VORTICITY STATISTICAL ANALYSIS")
    print("="*60)
    print()

    # Only analyze cells with agents
    mask = count_fields > 0

    # Flatten all vorticity values
    all_vort = vorticity_fields[mask].flatten()

    # Basic statistics
    print("Vorticity Statistics:")
    print(f"  Mean: {np.mean(all_vort):.6f} 1/s")
    print(f"  Median: {np.median(all_vort):.6f} 1/s")
    print(f"  Std Dev: {np.std(all_vort):.6f} 1/s")
    print(f"  Min: {np.min(all_vort):.6f} 1/s")
    print(f"  Max: {np.max(all_vort):.6f} 1/s")
    print()

    # Absolute vorticity (strength regardless of direction)
    abs_vort = np.abs(all_vort)
    print("Absolute Vorticity Statistics:")
    print(f"  Mean: {np.mean(abs_vort):.6f} 1/s")
    print(f"  Median: {np.median(abs_vort):.6f} 1/s")
    print(f"  Max: {np.max(abs_vort):.6f} 1/s")
    print()

    # Vortex detection
    vorticity_threshold = 0.5  # 1/s - define as "strong" vorticity
    detect_vortices(vorticity_fields, count_fields, vorticity_threshold)


def detect_vortices(vorticity_fields, count_fields, threshold=0.5):
    """Detect and count vortex regions.

    Args:
        vorticity_fields: Array of vorticity fields (nt, nx, ny)
        count_fields: Array of agent count fields (nt, nx, ny)
        threshold: Vorticity threshold for vortex detection
    """
    print("Vortex Detection:")
    print(f"  Threshold: |vorticity| > {threshold} 1/s")
    print()

    # Detect vortices in a sample of timesteps (to avoid too much computation)
    sample_indices = np.linspace(0, len(vorticity_fields)-1, min(10, len(vorticity_fields)), dtype=int)

    total_vortices_ccw = 0  # Counter-clockwise (positive)
    total_vortices_cw = 0   # Clockwise (negative)

    for idx in sample_indices:
        vort_field = vorticity_fields[idx]
        count_field = count_fields[idx]

        # Only consider cells with agents
        mask = count_field > 0

        # Detect counter-clockwise vortices (positive vorticity)
        ccw_vortices = (vort_field > threshold) & mask
        labeled_ccw, num_ccw = label(ccw_vortices)
        total_vortices_ccw += num_ccw

        # Detect clockwise vortices (negative vorticity)
        cw_vortices = (vort_field < -threshold) & mask
        labeled_cw, num_cw = label(cw_vortices)
        total_vortices_cw += num_cw

    avg_ccw = total_vortices_ccw / len(sample_indices)
    avg_cw = total_vortices_cw / len(sample_indices)

    print(f"  Average vortices per timestep:")
    print(f"    Counter-clockwise: {avg_ccw:.1f}")
    print(f"    Clockwise: {avg_cw:.1f}")
    print(f"    Total: {avg_ccw + avg_cw:.1f}")
    print()

    # Rotation patterns
    mask = count_fields > 0
    all_vort = vorticity_fields[mask]

    ccw_percentage = np.sum(all_vort > threshold) / len(all_vort) * 100
    cw_percentage = np.sum(all_vort < -threshold) / len(all_vort) * 100
    laminar_percentage = 100 - ccw_percentage - cw_percentage

    print(f"  Flow Pattern Distribution:")
    print(f"    Laminar (low vorticity): {laminar_percentage:.1f}%")
    print(f"    Counter-clockwise rotation: {ccw_percentage:.1f}%")
    print(f"    Clockwise rotation: {cw_percentage:.1f}%")
    print()


def save_vorticity_fields(vorticity_data, filename='vorticity_fields.pkl'):
    """Save vorticity field data to file.

    Args:
        vorticity_data: Vorticity field data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving vorticity fields to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(vorticity_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Vorticity fields saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Load velocity field data
    velocity_data = load_velocity_fields('velocity_fields.pkl')

    # Compute vorticity fields
    vorticity_data = compute_all_vorticities(velocity_data)

    # Save results
    save_vorticity_fields(vorticity_data, 'vorticity_fields.pkl')

    print("="*60)
    print("VORTICITY COMPUTATION COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/5_density_field.py' to compute density field")
    print("  - Or run 'python analysis/visualize.py' to visualize vorticity field")
    print()
