"""Step 1: Collect simulation data for fluid dynamics analysis.

This script runs the nightclub simulation and collects agent positions and velocities
over time, saving the data for subsequent analysis.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle
from datetime import datetime

from environment import Environment
from agents import Agent, AgentInitializer
from force_behavior import ForceBehavior
import config


def run_simulation_and_collect_data(duration=60.0, time_step=0.1, total_agents=300):
    """Run simulation and collect agent data at each timestep.

    Args:
        duration: Simulation duration in seconds
        time_step: Time step size in seconds
        total_agents: Number of agents in simulation

    Returns:
        dict: Collected data with timestamps, positions, velocities, and metadata
    """
    print("="*60)
    print("FLUID DYNAMICS ANALYSIS - DATA COLLECTION")
    print("="*60)
    print(f"Duration: {duration}s")
    print(f"Time step: {time_step}s")
    print(f"Total agents: {total_agents}")
    print(f"Expected data points: {int(duration/time_step)}")
    print()

    # Set random seed for reproducibility
    np.random.seed(config.RANDOM_SEED)

    # Create environment
    print("Creating environment...")
    environment = Environment()

    # Initialize agents
    print("Initializing agents...")
    agent_initializer = AgentInitializer(environment, config.RANDOM_SEED)
    agents, groups = agent_initializer.create_crowded_population(
        total_agents=total_agents,
        dancer_proportion=config.DANCER_PROPORTION,
        drinker_proportion=config.DRINKER_PROPORTION,
        wallflower_proportion=config.WALLFLOWER_PROPORTION
    )

    # Create behavior system
    print("Creating force-based behavior system...")
    behavior = ForceBehavior(
        environment=environment,
        type_switch_probability=config.TYPE_SWITCH_PROBABILITY,
        max_speed=config.MAX_SPEED,
        k_g=config.K_G,
        k_dj=config.K_DJ,
        k_flow=config.K_FLOW,
        eta=config.ETA,
        eta_wall=config.ETA_WALL,
        beta=config.BETA,
        d_safe=config.D_SAFE,
        d_wall=config.D_WALL,
        d_flow=config.D_FLOW,
        collision_radius=config.COLLISION_RADIUS,
        wait_time=config.WAIT_TIME,
        p=config.P,
        flow_min_speed=config.FLOW_MIN_SPEED,
        flow_min_alignment=config.FLOW_MIN_ALIGNMENT,
        w_g=config.W_G,
        w_r=config.W_R,
        w_m=config.W_M
    )
    # Store groups in behavior system
    behavior.groups = groups

    # Data storage
    data = {
        'timestamps': [],
        'agent_data': [],  # List of agent states at each timestep
        'metadata': {
            'duration': duration,
            'time_step': time_step,
            'total_agents': total_agents,
            'environment_width': environment.width,
            'environment_height': environment.height,
            'config': {
                'K_G': config.K_G,
                'K_DJ': config.K_DJ,
                'K_FLOW': config.K_FLOW,
                'ETA': config.ETA,
                'ETA_WALL': config.ETA_WALL,
                'BETA': config.BETA,
                'D_SAFE': config.D_SAFE,
                'MAX_SPEED': config.MAX_SPEED,
            },
            'collection_date': datetime.now().isoformat()
        }
    }

    # Run simulation
    print()
    print("Running simulation...")
    print("-"*60)

    num_steps = int(duration / time_step)
    current_time = 0.0

    for step in range(num_steps):
        # Collect current state
        agent_states = []
        for agent in agents:
            x, y = agent.get_position()
            velocity = behavior.agent_velocities.get(agent.id, np.array([0.0, 0.0]))

            agent_states.append({
                'id': agent.id,
                'x': x,
                'y': y,
                'vx': velocity[0],
                'vy': velocity[1],
                'type': agent.type.value,
                'gaina': agent.gaina_level
            })

        data['timestamps'].append(current_time)
        data['agent_data'].append(agent_states)

        # Update simulation
        for agent in agents:
            behavior.update_agent_behavior(agent, time_step, agents, current_time)

        current_time += time_step

        # Progress indicator
        if (step + 1) % 100 == 0:
            progress = (step + 1) / num_steps * 100
            print(f"Progress: {progress:.1f}% ({step+1}/{num_steps} steps, t={current_time:.1f}s)")

    print("-"*60)
    print(f"Simulation complete! Collected {len(data['timestamps'])} timesteps")
    print()

    return data


def save_data(data, filename='simulation_data.pkl'):
    """Save collected data to file.

    Args:
        data: Collected simulation data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving data to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(data, f)

    # Print summary
    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Data saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()
    print("Data structure:")
    print(f"  - Timestamps: {len(data['timestamps'])} points")
    print(f"  - Agent data: {len(data['agent_data'])} timesteps")
    print(f"  - Agents per timestep: {len(data['agent_data'][0])}")
    print(f"  - Environment: {data['metadata']['environment_width']}m x {data['metadata']['environment_height']}m")
    print()


if __name__ == "__main__":
    # Configuration
    DURATION = 60.0  # seconds
    TIME_STEP = 0.1  # seconds
    TOTAL_AGENTS = 300

    # Run simulation and collect data
    data = run_simulation_and_collect_data(
        duration=DURATION,
        time_step=TIME_STEP,
        total_agents=TOTAL_AGENTS
    )

    # Save to file
    save_data(data)

    print("="*60)
    print("DATA COLLECTION COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  1. Run 'python analysis/2_velocity_field.py' to analyze velocity field")
    print("  2. Or run 'python analysis/visualize.py' for interactive visualization")
    print()
