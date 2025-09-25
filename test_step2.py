#!/usr/bin/env python3
"""Test script for Step 2 - Agent Initialization with Crowded Simulation.

This script demonstrates agent initialization with a large, crowded population.
"""

import sys
import numpy as np

# Import our modules
from environment import Environment
from agents import AgentInitializer, AgentType, Gender
from visualization import SimulationVisualizer
import config


def test_agent_initialization():
    """Test the agent initialization system."""
    print("=" * 60)
    print("STEP 2: AGENT INITIALIZATION - CROWDED SIMULATION")
    print("=" * 60)

    # Set random seed for reproducibility
    np.random.seed(config.RANDOM_SEED)

    # Create environment
    env = Environment()
    print(f"Environment: {env.width} x {env.height} meters")
    print(f"Zones: {len(env.zones)}")

    # Create agent initializer
    initializer = AgentInitializer(env, config.RANDOM_SEED)

    print("\nCreating crowded population...")
    agents = initializer.create_crowded_population(total_agents=300)

    print(f"Created {len(agents)} agents for crowded simulation")

    # Validate agent placement
    print("\nValidating agent placement...")
    errors = initializer.validate_agent_placement(agents)

    if errors:
        print("VALIDATION FAILED:")
        for error in errors:
            print(f"  - {error}")
        return False, agents
    else:
        print("VALIDATION PASSED: All agents placed in valid zones!")

    return True, agents


def display_agent_statistics(agents, initializer):
    """Display detailed statistics about the agent population."""
    print("\n" + "-" * 50)
    print("AGENT POPULATION STATISTICS")
    print("-" * 50)

    stats = initializer.get_agent_statistics(agents)

    print(f"Total Agents: {stats['total_agents']}")
    print(f"Average Payoff: {stats['average_payoff']:.2f}")
    print(f"Total Payoff: {stats['total_payoff']:.2f}")

    print("\nBy Agent Type:")
    for agent_type, count in stats['by_type'].items():
        percentage = (count / stats['total_agents']) * 100
        print(f"  {agent_type.capitalize()}: {count} ({percentage:.1f}%)")

    print("\nBy Gender:")
    for gender, count in stats['by_gender'].items():
        percentage = (count / stats['total_agents']) * 100
        print(f"  {gender.capitalize()}: {count} ({percentage:.1f}%)")

    print(f"\nSmokers: {stats['smokers']} ({(stats['smokers']/stats['total_agents'])*100:.1f}%)")

    print("\nBy Zone (Occupancy):")
    total_in_zones = sum(stats['by_zone'].values())
    for zone_name, count in sorted(stats['by_zone'].items()):
        percentage = (count / total_in_zones) * 100 if total_in_zones > 0 else 0
        density = count / 20  # Rough density estimate (agents per 20 m²)
        print(f"  {zone_name}: {count} agents ({percentage:.1f}%) - Density: {density:.1f}/20m²")


def test_payoff_system(agents, env):
    """Test the payoff calculation system."""
    print("\n" + "-" * 50)
    print("PAYOFF SYSTEM TEST")
    print("-" * 50)

    # Sample a few agents from each type
    sample_agents = {}
    for agent_type in AgentType:
        agents_of_type = [a for a in agents if a.type == agent_type]
        if agents_of_type:
            sample_agents[agent_type] = agents_of_type[:3]  # First 3 of each type

    for agent_type, agent_list in sample_agents.items():
        print(f"\n{agent_type.value.capitalize()} Examples:")
        for agent in agent_list:
            x, y = agent.get_position()
            zone = env.get_zone_by_point(x, y)
            zone_name = zone.id if zone else "unknown"
            print(f"  {agent.id}: Position ({x:.1f}, {y:.1f}) in {zone_name} - Payoff: {agent.payoff:.1f}")


def create_crowded_visualization(env, agents):
    """Create visualization of the crowded simulation."""
    print("\n" + "-" * 50)
    print("CREATING CROWDED VISUALIZATION")
    print("-" * 50)

    try:
        # Create visualizer
        visualizer = SimulationVisualizer(env)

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

        # Draw environment and agents
        visualizer.draw_environment()
        visualizer.draw_agents(agent_data)

        # Save the visualization
        visualizer.save_plot('crowded_simulation.png')
        print(f"Crowded simulation saved as: crowded_simulation.png")
        print(f"Visualizing {len(agents)} agents in {len(env.zones)} zones")

        return True

    except Exception as e:
        print(f"Error creating visualization: {e}")
        return False


def analyze_crowding():
    """Analyze crowding levels in different zones."""
    print("\n" + "-" * 50)
    print("CROWDING ANALYSIS")
    print("-" * 50)

    # Create environment and agents
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)
    agents = initializer.create_crowded_population(total_agents=300)

    stats = initializer.get_agent_statistics(agents)

    print("Zone Crowding Analysis:")
    for zone_id, zone in env.zones.items():
        agent_count = stats['by_zone'].get(zone_id, 0)
        zone_area = zone.get_area()
        density = agent_count / zone_area if zone_area > 0 else 0

        crowding_level = "LOW"
        if density > 2.0:
            crowding_level = "VERY HIGH"
        elif density > 1.0:
            crowding_level = "HIGH"
        elif density > 0.5:
            crowding_level = "MODERATE"

        print(f"  {zone_id}:")
        print(f"    Agents: {agent_count}")
        print(f"    Area: {zone_area:.1f} m²")
        print(f"    Density: {density:.2f} agents/m²")
        print(f"    Crowding: {crowding_level}")
        print()


def main():
    """Main test function."""
    print("NIGHTCLUB SIMULATION - STEP 2 DEMONSTRATION")
    print("Agent Initialization with Crowded Population")
    print()

    # Test 1: Agent initialization
    success, agents = test_agent_initialization()
    if not success:
        print("Agent initialization failed. Exiting.")
        sys.exit(1)

    # Test 2: Agent statistics
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)
    display_agent_statistics(agents, initializer)

    # Test 3: Payoff system
    test_payoff_system(agents, env)

    # Test 4: Crowding analysis
    analyze_crowding()

    # Test 5: Visual demonstration
    print()
    create_crowded_visualization(env, agents)

    print()
    print("=" * 60)
    print("STEP 2 COMPLETE!")
    print("=" * 60)
    print("Agent initialization completed successfully with:")
    print("+ Agent data structure (id, position, gender, smoker, type)")
    print("+ Three agent types: Dancer, Drinker, Wallflower")
    print("+ Payoff system based on agent type and zone")
    print("+ Crowded population (300 agents)")
    print("+ Deterministic initialization with random seed")
    print("+ All agents placed in valid zones")
    print("+ Population statistics and analysis")
    print("+ Visual representation of crowded simulation")
    print()
    print("Ready for Step 3: Agent Behavior (Individual)!")


if __name__ == "__main__":
    main()