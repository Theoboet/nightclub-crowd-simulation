#!/usr/bin/env python3
"""Demo script for Step 1 - Environment Setup with Visual Display.

This script demonstrates the nightclub environment with visual representation.
"""

import numpy as np

# Import our modules
from environment import Environment
from visualization import SimulationVisualizer
import config


def main():
    """Main demo function."""
    print("NIGHTCLUB SIMULATION - STEP 1 DEMONSTRATION")
    print("=" * 50)

    # Set random seed for reproducibility
    np.random.seed(config.RANDOM_SEED)

    # Create environment
    env = Environment()
    print(f"Environment: {env.width} x {env.height} meters")
    print(f"Zones: {len(env.zones)}")
    print(f"Connections: {len(env.connections)}")

    # Validate environment
    errors = env.validate()
    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print(f"  - {error}")
        return
    else:
        print("Environment validation: PASSED")

    # Create visualizer
    visualizer = SimulationVisualizer(env)

    # Draw environment
    visualizer.draw_environment()

    # Add sample agents for demonstration
    sample_agents = [
        # Dancers on dance floor
        {'x': 15, 'y': 12, 'type': 'dancer', 'gender': 'female'},
        {'x': 12, 'y': 10, 'type': 'dancer', 'gender': 'male'},
        {'x': 18, 'y': 14, 'type': 'dancer', 'gender': 'female'},
        {'x': 14, 'y': 11, 'type': 'dancer', 'gender': 'male'},
        # DJ at DJ booth
        {'x': 15, 'y': 6.5, 'type': 'dj', 'gender': 'male'},
        # Drinkers at bar
        {'x': 15, 'y': 17, 'type': 'drinker', 'gender': 'male'},
        {'x': 18, 'y': 17.5, 'type': 'drinker', 'gender': 'female'},
        {'x': 12, 'y': 17, 'type': 'drinker', 'gender': 'female'},
        # Smokers in smoking area
        {'x': 7, 'y': 12, 'type': 'smoker', 'gender': 'male'},
        {'x': 8, 'y': 10, 'type': 'smoker', 'gender': 'female'},
        # People in bathrooms
        {'x': 22, 'y': 12, 'type': 'socializer', 'gender': 'female'},
    ]

    visualizer.draw_agents(sample_agents)

    # Save the visualization
    visualizer.save_plot('nightclub_layout.png')
    print("Visualization saved as: nightclub_layout.png")

    print("\nStep 1 Features Demonstrated:")
    print("+ Modular environment design")
    print("+ Zone data structure (id, role, polygon)")
    print("+ Connection data structure (from, to, type, width)")
    print("+ Environment validation routines")
    print("+ Visual display system")
    print("+ Sample agent placement")

    print("\nReady for Step 2: Agent Initialization!")


if __name__ == "__main__":
    main()