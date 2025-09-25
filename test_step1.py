#!/usr/bin/env python3
"""Test script for Step 1 - Environment Setup with Visual Display.

This script demonstrates the nightclub environment with visual representation.
"""

import sys
import numpy as np

# Import our modules
from environment import Environment
from visualization import SimulationVisualizer, create_test_visualization
import config


def test_environment_validation():
    """Test the environment validation system."""
    print("=" * 60)
    print("STEP 1: ENVIRONMENT SETUP - VALIDATION TEST")
    print("=" * 60)

    # Set random seed for reproducibility
    np.random.seed(config.RANDOM_SEED)

    # Create environment
    env = Environment()

    print(f"Environment dimensions: {env.width} x {env.height} meters")
    print(f"Number of zones: {len(env.zones)}")
    print(f"Number of connections: {len(env.connections)}")

    # Validate environment
    print("\\nValidating environment...")
    errors = env.validate()

    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("VALIDATION PASSED: Environment is valid!")

    # Print zone information
    print("\\n" + "-" * 40)
    print("ZONE INFORMATION:")
    print("-" * 40)

    for zone_id, zone in env.zones.items():
        center = zone.get_center()
        area = zone.get_area()
        connected_zones = env.get_connected_zones(zone_id)

        print(f"Zone: {zone_id}")
        print(f"  Role: {zone.role}")
        print(f"  Center: ({center[0]:.1f}, {center[1]:.1f})")
        print(f"  Area: {area:.1f} m²")
        print(f"  Connected to: {connected_zones}")
        print()

    return True


def test_point_queries():
    """Test point-in-zone queries."""
    print("-" * 40)
    print("POINT QUERY TESTS:")
    print("-" * 40)

    env = Environment()

    # Test specific points
    test_points = [
        (15, 12),  # Should be in dance floor
        (15, 17),  # Should be in main bar
        (4, 12),   # Should be in left lounge
        (25, 3),   # Should be in secondary bar
        (4, 3),    # Should be in smoking area
    ]

    for x, y in test_points:
        zone = env.get_zone_by_point(x, y)
        if zone:
            print(f"Point ({x}, {y}) is in zone: {zone.id} ({zone.role})")
        else:
            print(f"Point ({x}, {y}) is not in any zone")


def test_random_positions():
    """Test random position generation in zones."""
    print("-" * 40)
    print("RANDOM POSITION TESTS:")
    print("-" * 40)

    env = Environment()

    for zone_id in ['dance_main', 'bar_main', 'smoking_area']:
        try:
            x, y = env.get_random_position_in_zone(zone_id)
            # Verify the position is actually in the zone
            zone = env.get_zone_by_point(x, y)
            if zone and zone.id == zone_id:
                print(f"Random position in {zone_id}: ({x:.2f}, {y:.2f}) - OK")
            else:
                print(f"Random position in {zone_id}: ({x:.2f}, {y:.2f}) - NOT IN ZONE!")
        except Exception as e:
            print(f"Error getting random position in {zone_id}: {e}")


def create_visual_demo():
    """Create visual demonstration of the environment."""
    print("-" * 40)
    print("CREATING VISUAL DEMONSTRATION...")
    print("-" * 40)

    try:
        # Create environment
        env = Environment()

        # Create test visualization
        print("Opening visualization window...")
        print("The nightclub layout will be displayed with:")
        print("- Different colored zones (dance floor, bars, lounges, etc.)")
        print("- Connections between zones")
        print("- Sample agents placed in different zones")
        print("- Legend showing zone types and connection types")
        print()
        print("Close the window to continue...")

        create_test_visualization(env)

        return True

    except Exception as e:
        print(f"Error creating visualization: {e}")
        print("Make sure matplotlib is installed: pip install matplotlib")
        return False


def main():
    """Main test function."""
    print("NIGHTCLUB SIMULATION - STEP 1 COMPLETE DEMONSTRATION")
    print("This demonstrates environment setup with visual display")
    print()

    # Test 1: Environment validation
    if not test_environment_validation():
        print("Environment validation failed. Exiting.")
        sys.exit(1)

    # Test 2: Point queries
    test_point_queries()

    # Test 3: Random positions
    test_random_positions()

    # Test 4: Visual demonstration
    print()
    input("Press Enter to open the visual demonstration...")
    create_visual_demo()

    print()
    print("=" * 60)
    print("STEP 1 COMPLETE!")
    print("=" * 60)
    print("Environment setup completed successfully with:")
    print("+ Modular design with separate environment module")
    print("+ Zone data structure (id, role, polygon)")
    print("+ Connection data structure (from, to, type, width)")
    print("+ Validation routines for zones and connections")
    print("+ Visual display system for simulation")
    print("+ Complete nightclub layout with 9 zones and connections")
    print()
    print("Ready for Step 2: Agent Initialization!")


if __name__ == "__main__":
    main()