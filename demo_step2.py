#!/usr/bin/env python3
"""Demo script for Step 2 - Agent Initialization with Crowded Simulation."""

import numpy as np
from environment import Environment
from agents import AgentInitializer
from visualization import SimulationVisualizer
import config


def main():
    """Main demo function."""
    print("NIGHTCLUB SIMULATION - STEP 2 DEMO")
    print("=" * 40)

    # Set random seed for reproducibility
    np.random.seed(config.RANDOM_SEED)

    # Create environment and agents
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)

    print("Creating crowded simulation with 300 agents...")
    agents = initializer.create_crowded_population(total_agents=300)

    # Get statistics
    stats = initializer.get_agent_statistics(agents)
    print(f"Created {stats['total_agents']} agents")
    print(f"Average payoff: {stats['average_payoff']:.2f}")

    print("\nAgent distribution:")
    for agent_type, count in stats['by_type'].items():
        print(f"  {agent_type}: {count}")

    print("\nZone occupancy:")
    for zone, count in stats['by_zone'].items():
        print(f"  {zone}: {count} agents")

    # Create visualization
    visualizer = SimulationVisualizer(env)
    visualizer.draw_environment()

    # Convert agents to visualization format
    agent_data = []
    for agent in agents:
        x, y = agent.get_position()
        agent_data.append({
            'x': x,
            'y': y,
            'type': agent.type.value,
            'gender': agent.gender.value
        })

    visualizer.draw_agents(agent_data)
    visualizer.save_plot('step2_crowded_demo.png')

    print("\nVisualization saved as: step2_crowded_demo.png")
    print("Step 2 complete: Crowded agent initialization with payoff system!")


if __name__ == "__main__":
    main()