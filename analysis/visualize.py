"""Interactive visualization script for fluid dynamics analysis.

This script provides a menu-driven interface to visualize different aspects
of the crowd flow analysis: velocity fields, divergence, vorticity, density, and streamlines.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt
import pickle


def display_menu():
    """Display the visualization menu."""
    print()
    print("="*60)
    print("FLUID DYNAMICS VISUALIZATION MENU")
    print("="*60)
    print()
    print("Available visualizations:")
    print("  1. Velocity Field (vector arrows)")
    print("  2. Divergence Field (heatmap)")
    print("  3. Vorticity/Curl Field (heatmap)")
    print("  4. Density Field (heatmap)")
    print("  5. Streamlines (flow paths)")
    print("  6. Combined View (velocity + divergence)")
    print("  7. Animation (velocity field over time)")
    print("  0. Exit")
    print()


def load_data_file(filename):
    """Load a data file from results directory."""
    filepath = os.path.join('results', filename)

    if not os.path.exists(filepath):
        print(f"Error: {filepath} not found!")
        print(f"Please run the corresponding analysis script first.")
        return None

    with open(filepath, 'rb') as f:
        data = pickle.load(f)

    return data


def visualize_velocity_field(timestep=None):
    """Visualize velocity field as vector arrows.

    Args:
        timestep: Specific timestep to visualize (if None, use middle)
    """
    print("\nLoading velocity field data...")
    data = load_data_file('velocity_fields.pkl')
    if data is None:
        return

    velocity_fields = data['velocity_fields']
    grid_x = data['grid_x']
    grid_y = data['grid_y']
    timestamps = data['timestamps']

    # Select timestep
    if timestep is None:
        timestep = len(velocity_fields) // 2  # Middle timestep

    vel_field = velocity_fields[timestep]
    t = timestamps[timestep]

    # Create meshgrid for quiver plot
    X, Y = np.meshgrid(grid_x, grid_y, indexing='ij')
    U = vel_field[:, :, 0]
    V = vel_field[:, :, 1]

    # Compute speed for coloring
    speed = np.sqrt(U**2 + V**2)

    # Plot
    fig, ax = plt.subplots(figsize=(12, 10))

    # Quiver plot
    quiver = ax.quiver(X, Y, U, V, speed, cmap='viridis', scale=20, alpha=0.8)

    ax.set_title(f'Velocity Field at t={t:.1f}s', fontsize=14, fontweight='bold')
    ax.set_xlabel('X position (m)', fontsize=12)
    ax.set_ylabel('Y position (m)', fontsize=12)
    ax.set_aspect('equal')
    plt.colorbar(quiver, label='Speed (m/s)', ax=ax)

    # Save figure
    output_path = os.path.join('results', f'velocity_field_t{t:.1f}s.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.show()


def visualize_divergence(timestep=None):
    """Visualize divergence field as heatmap.

    Args:
        timestep: Specific timestep to visualize (if None, use middle)
    """
    print("\nLoading divergence field data...")
    data = load_data_file('divergence_fields.pkl')
    if data is None:
        return

    divergence_fields = data['divergence_fields']
    grid_x = data['grid_x']
    grid_y = data['grid_y']
    timestamps = data['timestamps']

    # Select timestep
    if timestep is None:
        timestep = len(divergence_fields) // 2

    div_field = divergence_fields[timestep]
    t = timestamps[timestep]

    # Plot
    fig, ax = plt.subplots(figsize=(12, 10))

    # Heatmap (transposed for correct orientation)
    im = ax.imshow(div_field.T, origin='lower', cmap='RdBu_r',
                   extent=[grid_x[0], grid_x[-1], grid_y[0], grid_y[-1]],
                   vmin=-1.0, vmax=1.0)

    ax.set_title(f'Divergence Field at t={t:.1f}s\n(Red=Expansion, Blue=Compression)',
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('X position (m)', fontsize=12)
    ax.set_ylabel('Y position (m)', fontsize=12)
    ax.set_aspect('equal')
    plt.colorbar(im, label='Divergence (1/s)', ax=ax)

    # Save figure
    output_path = os.path.join('results', f'divergence_field_t{t:.1f}s.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.show()


def visualize_vorticity(timestep=None):
    """Visualize vorticity field as heatmap.

    Args:
        timestep: Specific timestep to visualize (if None, use middle)
    """
    print("\nLoading vorticity field data...")
    data = load_data_file('vorticity_fields.pkl')
    if data is None:
        return

    vorticity_fields = data['vorticity_fields']
    grid_x = data['grid_x']
    grid_y = data['grid_y']
    timestamps = data['timestamps']

    # Select timestep
    if timestep is None:
        timestep = len(vorticity_fields) // 2

    vort_field = vorticity_fields[timestep]
    t = timestamps[timestep]

    # Plot
    fig, ax = plt.subplots(figsize=(12, 10))

    # Heatmap
    im = ax.imshow(vort_field.T, origin='lower', cmap='coolwarm',
                   extent=[grid_x[0], grid_x[-1], grid_y[0], grid_y[-1]],
                   vmin=-2.0, vmax=2.0)

    ax.set_title(f'Vorticity Field at t={t:.1f}s\n(Red=Counter-clockwise, Blue=Clockwise)',
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('X position (m)', fontsize=12)
    ax.set_ylabel('Y position (m)', fontsize=12)
    ax.set_aspect('equal')
    plt.colorbar(im, label='Vorticity (1/s)', ax=ax)

    # Save figure
    output_path = os.path.join('results', f'vorticity_field_t{t:.1f}s.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.show()


def visualize_density(timestep=None):
    """Visualize density field as heatmap.

    Args:
        timestep: Specific timestep to visualize (if None, use middle)
    """
    print("\nLoading density field data...")
    data = load_data_file('density_fields.pkl')
    if data is None:
        return

    density_fields = data['density_fields']
    grid_x = data['grid_x']
    grid_y = data['grid_y']
    timestamps = data['timestamps']

    # Select timestep
    if timestep is None:
        timestep = len(density_fields) // 2

    density_field = density_fields[timestep]
    t = timestamps[timestep]

    # Plot
    fig, ax = plt.subplots(figsize=(12, 10))

    # Heatmap
    im = ax.imshow(density_field.T, origin='lower', cmap='hot_r',
                   extent=[grid_x[0], grid_x[-1], grid_y[0], grid_y[-1]],
                   vmin=0, vmax=4.0)

    ax.set_title(f'Density Field at t={t:.1f}s', fontsize=14, fontweight='bold')
    ax.set_xlabel('X position (m)', fontsize=12)
    ax.set_ylabel('Y position (m)', fontsize=12)
    ax.set_aspect('equal')
    plt.colorbar(im, label='Density (people/m²)', ax=ax)

    # Save figure
    output_path = os.path.join('results', f'density_field_t{t:.1f}s.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.show()


def visualize_streamlines(timestep_idx=None):
    """Visualize streamlines.

    Args:
        timestep_idx: Index into streamlines data (if None, use middle)
    """
    print("\nLoading streamline data...")
    data = load_data_file('streamlines.pkl')
    if data is None:
        return

    streamlines_data = data['streamlines_data']
    grid_x = data['grid_x']
    grid_y = data['grid_y']

    # Select timestep
    if timestep_idx is None:
        timestep_idx = len(streamlines_data) // 2

    sl_data = streamlines_data[timestep_idx]
    t = sl_data['time']
    streamlines = sl_data['streamlines']

    # Plot
    fig, ax = plt.subplots(figsize=(12, 10))

    # Plot each streamline
    for streamline in streamlines:
        if len(streamline) > 1:
            xs, ys = zip(*streamline)
            ax.plot(xs, ys, 'b-', alpha=0.5, linewidth=1)

    ax.set_title(f'Streamlines at t={t:.1f}s', fontsize=14, fontweight='bold')
    ax.set_xlabel('X position (m)', fontsize=12)
    ax.set_ylabel('Y position (m)', fontsize=12)
    ax.set_xlim(grid_x[0], grid_x[-1])
    ax.set_ylim(grid_y[0], grid_y[-1])
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)

    # Save figure
    output_path = os.path.join('results', f'streamlines_t{t:.1f}s.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.show()


def visualize_combined(timestep=None):
    """Visualize velocity field and divergence side by side.

    Args:
        timestep: Specific timestep to visualize (if None, use middle)
    """
    print("\nLoading velocity and divergence data...")
    vel_data = load_data_file('velocity_fields.pkl')
    div_data = load_data_file('divergence_fields.pkl')

    if vel_data is None or div_data is None:
        return

    velocity_fields = vel_data['velocity_fields']
    divergence_fields = div_data['divergence_fields']
    grid_x = vel_data['grid_x']
    grid_y = vel_data['grid_y']
    timestamps = vel_data['timestamps']

    # Select timestep
    if timestep is None:
        timestep = len(velocity_fields) // 2

    vel_field = velocity_fields[timestep]
    div_field = divergence_fields[timestep]
    t = timestamps[timestep]

    # Create meshgrid
    X, Y = np.meshgrid(grid_x, grid_y, indexing='ij')
    U = vel_field[:, :, 0]
    V = vel_field[:, :, 1]
    speed = np.sqrt(U**2 + V**2)

    # Plot side by side
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))

    # Velocity field
    quiver = ax1.quiver(X, Y, U, V, speed, cmap='viridis', scale=20, alpha=0.8)
    ax1.set_title(f'Velocity Field at t={t:.1f}s', fontsize=12, fontweight='bold')
    ax1.set_xlabel('X position (m)')
    ax1.set_ylabel('Y position (m)')
    ax1.set_aspect('equal')
    plt.colorbar(quiver, label='Speed (m/s)', ax=ax1)

    # Divergence field
    im = ax2.imshow(div_field.T, origin='lower', cmap='RdBu_r',
                    extent=[grid_x[0], grid_x[-1], grid_y[0], grid_y[-1]],
                    vmin=-1.0, vmax=1.0)
    ax2.set_title(f'Divergence Field at t={t:.1f}s', fontsize=12, fontweight='bold')
    ax2.set_xlabel('X position (m)')
    ax2.set_ylabel('Y position (m)')
    ax2.set_aspect('equal')
    plt.colorbar(im, label='Divergence (1/s)', ax=ax2)

    plt.tight_layout()

    # Save figure
    output_path = os.path.join('results', f'combined_view_t{t:.1f}s.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_path}")

    plt.show()


def create_animation():
    """Create an animation of velocity field over time."""
    print("\nCreating velocity field animation...")
    print("(This may take a moment...)")

    data = load_data_file('velocity_fields.pkl')
    if data is None:
        return

    velocity_fields = data['velocity_fields']
    grid_x = data['grid_x']
    grid_y = data['grid_y']
    timestamps = data['timestamps']

    # Sample every 10th frame to reduce computation
    sample_rate = 10
    sampled_indices = range(0, len(velocity_fields), sample_rate)

    from matplotlib.animation import FuncAnimation

    X, Y = np.meshgrid(grid_x, grid_y, indexing='ij')

    fig, ax = plt.subplots(figsize=(12, 10))

    def update(frame_idx):
        ax.clear()

        idx = sampled_indices[frame_idx]
        vel_field = velocity_fields[idx]
        t = timestamps[idx]

        U = vel_field[:, :, 0]
        V = vel_field[:, :, 1]
        speed = np.sqrt(U**2 + V**2)

        quiver = ax.quiver(X, Y, U, V, speed, cmap='viridis', scale=20, alpha=0.8)
        ax.set_title(f'Velocity Field - t={t:.1f}s', fontsize=14, fontweight='bold')
        ax.set_xlabel('X position (m)', fontsize=12)
        ax.set_ylabel('Y position (m)', fontsize=12)
        ax.set_aspect('equal')

        return quiver,

    anim = FuncAnimation(fig, update, frames=len(sampled_indices), interval=200, blit=False)

    print("Displaying animation...")
    print("(Close window to continue)")
    plt.show()


def main():
    """Main function with interactive menu."""
    print()
    print("FLUID DYNAMICS VISUALIZATION TOOL")
    print("Make sure you have run the analysis scripts first:")
    print("  1. python analysis/1_data_collection.py")
    print("  2. python analysis/2_velocity_field.py")
    print("  3. python analysis/3_divergence.py")
    print("  4. python analysis/4_vorticity.py")
    print("  5. python analysis/5_density_field.py")
    print("  6. python analysis/6_streamlines.py")

    while True:
        display_menu()

        try:
            choice = input("Enter your choice (0-7): ").strip()

            if choice == '0':
                print("\nExiting visualization tool. Goodbye!")
                break

            elif choice == '1':
                visualize_velocity_field()

            elif choice == '2':
                visualize_divergence()

            elif choice == '3':
                visualize_vorticity()

            elif choice == '4':
                visualize_density()

            elif choice == '5':
                visualize_streamlines()

            elif choice == '6':
                visualize_combined()

            elif choice == '7':
                create_animation()

            else:
                print("\nInvalid choice. Please enter a number between 0 and 7.")

        except KeyboardInterrupt:
            print("\n\nInterrupted. Exiting...")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please make sure the required data files exist.")


if __name__ == "__main__":
    main()
