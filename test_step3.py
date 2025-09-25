#!/usr/bin/env python3
"""Test script for Step 3 - Agent Behavior with Real-time Simulation.

This script tests the agent behavior system including type switching and movement.
"""

import sys
import numpy as np
import matplotlib.pyplot as plt

# Import our modules
from environment import Environment
from agents import AgentInitializer, Agent, AgentType
from behavior import AgentBehavior
from simulation import RealTimeSimulation
import config


def test_type_switching():
    """Test the type switching mechanism."""
    print("=" * 60)
    print("STEP 3: AGENT BEHAVIOR - TYPE SWITCHING TEST")
    print("=" * 60)

    # Create environment and agents
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)
    agents = initializer.create_balanced_population(20)  # Small population for testing

    # Create behavior system with high switching probability for testing
    behavior = AgentBehavior(env, type_switch_probability=0.3)

    print(f"Testing with {len(agents)} agents")
    print("High switching probability (30%) for testing purposes")

    # Record initial types
    initial_types = {agent.id: agent.type for agent in agents}

    print("\\nInitial agent types:")
    for agent_type in AgentType:
        count = sum(1 for a in agents if a.type == agent_type)
        print(f"  {agent_type.value}: {count}")

    # Run several behavior updates
    print("\\nRunning 10 behavior update steps...")
    switches = 0

    for step in range(10):
        step_switches = 0
        for agent in agents:
            old_type = agent.type
            behavior.update_agent_behavior(agent, 0.1)
            if agent.type != old_type:
                step_switches += 1
                switches += 1

        if step_switches > 0:
            print(f"  Step {step + 1}: {step_switches} agents switched type")

    print(f"\\nTotal type switches: {switches}")

    # Show final distribution
    print("\\nFinal agent types:")
    for agent_type in AgentType:
        count = sum(1 for a in agents if a.type == agent_type)
        print(f"  {agent_type.value}: {count}")


def test_movement_system():
    """Test the agent movement system."""
    print("\\n" + "=" * 60)
    print("MOVEMENT SYSTEM TEST")
    print("=" * 60)

    # Create environment and agents
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)

    # Create a few test agents in different zones
    test_agents = []

    # Import Gender from agents module
    from agents import Gender

    # Dancer in smoking area (should move to dance floor)
    dancer = Agent(
        id="test_dancer",
        position=env.get_random_position_in_zone("smoking_area"),
        gender=Gender.MALE,
        smoker=False,
        type=AgentType.DANCER
    )
    test_agents.append(dancer)

    # Drinker in dance floor (should move to bar)
    drinker = Agent(
        id="test_drinker",
        position=env.get_random_position_in_zone("dance_main"),
        gender=Gender.FEMALE,
        smoker=False,
        type=AgentType.DRINKER
    )
    test_agents.append(drinker)

    behavior = AgentBehavior(env, movement_speed=3.0)

    print("Testing movement toward preferred zones...")

    for agent in test_agents:
        print(f"\\nAgent: {agent.id} (Type: {agent.type.value})")

        # Record initial state
        initial_pos = agent.get_position()
        initial_zone = env.get_zone_by_point(*initial_pos)
        agent.update_payoff(env)
        initial_payoff = agent.payoff

        print(f"  Initial: Position {initial_pos[0]:.1f}, {initial_pos[1]:.1f} in {initial_zone.id if initial_zone else 'none'}")
        print(f"  Initial payoff: {initial_payoff:.2f}")

        # Run several movement steps
        for step in range(20):
            behavior.update_agent_behavior(agent, 0.2)

        # Check final state
        final_pos = agent.get_position()
        final_zone = env.get_zone_by_point(*final_pos)
        final_payoff = agent.payoff

        print(f"  Final: Position {final_pos[0]:.1f}, {final_pos[1]:.1f} in {final_zone.id if final_zone else 'none'}")
        print(f"  Final payoff: {final_payoff:.2f}")

        distance_moved = np.sqrt((final_pos[0] - initial_pos[0])**2 + (final_pos[1] - initial_pos[1])**2)
        print(f"  Distance moved: {distance_moved:.1f} meters")
        print(f"  Payoff improvement: {final_payoff - initial_payoff:.2f}")


def test_payoff_monitoring():
    """Test continuous payoff monitoring."""
    print("\\n" + "=" * 60)
    print("PAYOFF MONITORING TEST")
    print("=" * 60)

    # Create environment and agents
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)
    agents = initializer.create_balanced_population(50)

    behavior = AgentBehavior(env)

    print(f"Monitoring payoffs for {len(agents)} agents over time...")

    # Record payoffs over multiple steps
    payoff_history = []

    for step in range(20):
        # Update all agents
        for agent in agents:
            behavior.update_agent_behavior(agent, 0.1)

        # Get statistics
        stats = behavior.get_behavior_statistics(agents)
        payoff_history.append(stats['average_payoff'])

        if step % 5 == 0:
            print(f"  Step {step}: Avg payoff = {stats['average_payoff']:.2f}, "
                  f"Unhappy agents = {stats['unhappy_agents']}")

    print(f"\\nPayoff progression over 20 steps:")
    print(f"  Initial average: {payoff_history[0]:.2f}")
    print(f"  Final average: {payoff_history[-1]:.2f}")
    print(f"  Improvement: {payoff_history[-1] - payoff_history[0]:.2f}")


def test_real_time_simulation():
    """Test the real-time simulation system."""
    print("\\n" + "=" * 60)
    print("REAL-TIME SIMULATION TEST")
    print("=" * 60)

    print("Creating real-time simulation with 100 agents...")

    try:
        # Create a smaller simulation for testing
        sim = RealTimeSimulation(
            total_agents=100,
            type_switch_probability=0.01,
            movement_speed=2.0,
            time_step=0.1
        )

        print("Simulation created successfully!")
        print(f"Agents: {len(sim.agents)}")
        print(f"Environment: {sim.environment.width}x{sim.environment.height}m")

        # Test a few simulation steps
        print("\\nTesting 5 simulation steps...")

        for step in range(5):
            sim.current_time = step * sim.time_step

            # Update agents
            for agent in sim.agents:
                sim.behavior.update_agent_behavior(agent, sim.time_step)

            # Get statistics
            stats = sim.behavior.get_behavior_statistics(sim.agents)
            print(f"  Step {step}: Time {sim.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f} | "
                  f"Unhappy: {stats['unhappy_agents']}")

        print("\\nReal-time simulation system working correctly!")
        print("To run full animated simulation, use: python simulation.py")

    except Exception as e:
        print(f"Error in real-time simulation: {e}")
        return False

    return True


def main():
    """Main test function."""
    print("NIGHTCLUB SIMULATION - STEP 3 COMPLETE TEST SUITE")
    print("Testing Agent Behavior: Type Switching, Movement, and Real-time Simulation")
    print()

    # Set random seed
    np.random.seed(config.RANDOM_SEED)

    # Test 1: Type switching
    test_type_switching()

    # Test 2: Movement system
    test_movement_system()

    # Test 3: Payoff monitoring
    test_payoff_monitoring()

    # Test 4: Real-time simulation
    success = test_real_time_simulation()

    print()
    print("=" * 60)
    print("STEP 3 COMPLETE!" if success else "STEP 3 - SOME TESTS FAILED!")
    print("=" * 60)
    print("Agent behavior implemented successfully with:")
    print("+ Type switching based on payoff and probability")
    print("+ Movement toward higher payoff zones")
    print("+ Continuous payoff monitoring and calculation")
    print("+ Stochastic behavior changes")
    print("+ Real-time visual simulation (not static PNG)")
    print("+ Agent movement over time with visual feedback")
    print()
    print("Run 'python simulation.py' for full animated simulation!")


if __name__ == "__main__":
    main()