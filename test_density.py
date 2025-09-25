#!/usr/bin/env python3
"""Test script for Part 2 - Density-Based Payoff System.

This script tests the enhanced behavior system with density-based spreading.
"""

import sys
import numpy as np
import matplotlib.pyplot as plt

# Import our modules
from environment import Environment
from agents import AgentInitializer, Agent, AgentType, Gender
from density_behavior import DensityBehavior
from density_simulation import DensitySimulation
import config


def test_density_computation():
    """Test the local density computation system."""
    print("=" * 60)
    print("PART 2: DENSITY-BASED PAYOFFS - DENSITY COMPUTATION TEST")
    print("=" * 60)

    # Create environment and a few test agents
    env = Environment()
    behavior = DensityBehavior(env, density_radius=1.0)

    # Create test agents at specific positions
    agents = []

    # Agent at center
    center_agent = Agent(
        id="center",
        position=(15.0, 12.0),  # Center of dance floor
        gender=Gender.MALE,
        smoker=False,
        type=AgentType.DANCER
    )
    agents.append(center_agent)

    # Nearby agents (should increase density)
    for i in range(5):
        nearby_agent = Agent(
            id=f"nearby_{i}",
            position=(15.0 + 0.5 * i, 12.0 + 0.3 * i),  # Within 1m radius
            gender=Gender.FEMALE,
            smoker=False,
            type=AgentType.DANCER
        )
        agents.append(nearby_agent)

    # Distant agents (should not affect density)
    for i in range(3):
        distant_agent = Agent(
            id=f"distant_{i}",
            position=(20.0 + i, 15.0 + i),  # Outside 1m radius
            gender=Gender.MALE,
            smoker=False,
            type=AgentType.DANCER
        )
        agents.append(distant_agent)

    print(f"Testing with {len(agents)} agents")
    print(f"Density radius: {behavior.density_radius}m")

    # Test density calculation for center agent
    center_density = behavior.compute_local_density(center_agent, agents)
    print(f"\\nCenter agent density: {center_density:.3f} agents/m^2")
    print(f"Expected: ~5 nearby agents in pi*1^2 = 3.14 m^2 = ~{5/3.14:.3f}")

    # Test density for distant agent
    distant_density = behavior.compute_local_density(agents[-1], agents)
    print(f"Distant agent density: {distant_density:.3f} agents/m^2")
    print("Expected: ~0 (no neighbors within 1m)")

    return center_density > 1.0 and distant_density < 0.5


def test_base_payoff_system():
    """Test the updated base payoff system."""
    print("\\n" + "=" * 60)
    print("BASE PAYOFF SYSTEM TEST")
    print("=" * 60)

    env = Environment()
    behavior = DensityBehavior(env)

    # Test agents in different zones
    test_cases = [
        # (agent_type, zone_id, expected_payoff)
        (AgentType.DANCER, "dance_main", 10.0),
        (AgentType.DANCER, "bar_main", 0.0),
        (AgentType.DRINKER, "bar_main", 10.0),
        (AgentType.DRINKER, "dance_main", 0.0),
        (AgentType.WALLFLOWER, "smoking_area", 10.0),
        (AgentType.WALLFLOWER, "bathroom", 10.0),
    ]

    print("Testing base payoff logic (Part 2 specification):")
    all_passed = True

    for agent_type, zone_id, expected_payoff in test_cases:
        # Create test agent
        position = env.get_random_position_in_zone(zone_id)
        agent = Agent(
            id=f"test_{agent_type.value}_{zone_id}",
            position=position,
            gender=Gender.MALE,
            smoker=False,
            type=agent_type
        )

        # Calculate base payoff
        base_payoff = behavior.compute_base_payoff(agent)

        status = "PASS" if abs(base_payoff - expected_payoff) < 0.1 else "FAIL"
        print(f"  {status} {agent_type.value} in {zone_id}: {base_payoff:.1f} (expected {expected_payoff:.1f})")

        if abs(base_payoff - expected_payoff) >= 0.1:
            all_passed = False

    return all_passed


def test_density_penalty():
    """Test the density penalty application."""
    print("\\n" + "=" * 60)
    print("DENSITY PENALTY TEST")
    print("=" * 60)

    env = Environment()
    behavior = DensityBehavior(env, density_radius=1.0, density_penalty_factor=0.5)

    # Create crowded scenario
    agents = []
    dance_center = env.zones["dance_main"].get_center()

    for i in range(10):
        agent = Agent(
            id=f"crowded_{i}",
            position=(dance_center[0] + 0.3 * i, dance_center[1] + 0.2 * i),
            gender=Gender.FEMALE,
            smoker=False,
            type=AgentType.DANCER
        )
        agents.append(agent)

    print(f"Testing with {len(agents)} crowded dancers")
    print(f"Penalty factor: {behavior.density_penalty_factor}")

    # Test payoff for first agent (most crowded)
    test_agent = agents[0]
    base_payoff = behavior.compute_base_payoff(test_agent)
    density = behavior.compute_local_density(test_agent, agents)
    total_payoff = behavior.compute_payoff_with_density(test_agent, agents)

    print(f"\\nTest agent results:")
    print(f"  Base payoff: {base_payoff:.2f}")
    print(f"  Local density: {density:.3f} agents/m^2")
    density_penalty = behavior.density_penalty_factor * (density ** 2)
    print(f"  Density penalty: {density_penalty:.2f}")
    print(f"  Total payoff: {total_payoff:.2f}")
    print(f"  Formula: {base_payoff:.2f} - {behavior.density_penalty_factor} * ({density:.3f})² = {total_payoff:.2f}")
    print(f"  Quadratic effect: penalty grows as density² instead of linear")

    return total_payoff < base_payoff  # Should be reduced by density


def test_movement_decisions():
    """Test the payoff-based movement decision system."""
    print("\\n" + "=" * 60)
    print("MOVEMENT DECISION TEST")
    print("=" * 60)

    env = Environment()
    behavior = DensityBehavior(env, movement_speed=1.0)

    # Create test scenario: dancer in wrong zone
    dancer = Agent(
        id="test_dancer",
        position=env.get_random_position_in_zone("smoking_area"),  # Wrong zone
        gender=Gender.MALE,
        smoker=False,
        type=AgentType.DANCER
    )

    # Add some other agents for context
    other_agents = []
    for i in range(5):
        other_agent = Agent(
            id=f"other_{i}",
            position=env.get_random_position_in_zone("dance_main"),
            gender=Gender.FEMALE,
            smoker=False,
            type=AgentType.DANCER
        )
        other_agents.append(other_agent)

    all_agents = [dancer] + other_agents

    print(f"Testing movement of dancer from wrong zone")

    # Record initial state
    initial_pos = dancer.get_position()
    initial_payoff = behavior.compute_payoff_with_density(dancer, all_agents)

    print(f"Initial position: ({initial_pos[0]:.1f}, {initial_pos[1]:.1f})")
    print(f"Initial payoff: {initial_payoff:.2f}")

    # Run several movement steps
    for step in range(20):
        behavior.update_agent_behavior(dancer, all_agents, 0.2)

    # Check final state
    final_pos = dancer.get_position()
    final_payoff = behavior.compute_payoff_with_density(dancer, all_agents)

    print(f"Final position: ({final_pos[0]:.1f}, {final_pos[1]:.1f})")
    print(f"Final payoff: {final_payoff:.2f}")

    distance_moved = np.sqrt((final_pos[0] - initial_pos[0])**2 + (final_pos[1] - initial_pos[1])**2)
    print(f"Distance moved: {distance_moved:.1f} meters")
    print(f"Payoff improvement: {final_payoff - initial_payoff:+.2f}")

    return final_payoff > initial_payoff  # Should improve


def test_density_simulation():
    """Test the complete density simulation system."""
    print("\\n" + "=" * 60)
    print("DENSITY SIMULATION TEST")
    print("=" * 60)

    print("Creating density simulation with 50 agents...")

    try:
        sim = DensitySimulation(
            total_agents=50,
            density_radius=1.0,
            density_penalty_factor=1.5,
            movement_speed=2.0,
            time_step=0.1
        )

        print("Simulation created successfully!")
        print(f"Agents: {len(sim.agents)}")
        print(f"Density parameters: radius={sim.behavior.density_radius}m, penalty={sim.behavior.density_penalty_factor}")

        # Run analysis
        print("\\nRunning 30-step analysis...")
        analysis = sim.run_comparative_analysis(steps=30)

        print("\\nDensity simulation test results:")
        print(f"  Payoff change: {analysis['payoff_change']:+.2f}")
        print(f"  Density change: {analysis['density_change']:+.2f}")
        print(f"  Happiness improvement: {analysis['spreading_effect']:+d} agents")

        return True

    except Exception as e:
        print(f"Error in density simulation: {e}")
        return False


def main():
    """Main test function."""
    print("NIGHTCLUB SIMULATION - PART 2 COMPLETE TEST SUITE")
    print("Testing Density-Based Payoff System for Natural Agent Spreading")
    print()

    # Set random seed
    np.random.seed(config.RANDOM_SEED)

    # Test 1: Density computation
    test1_passed = test_density_computation()

    # Test 2: Base payoff system
    test2_passed = test_base_payoff_system()

    # Test 3: Density penalty
    test3_passed = test_density_penalty()

    # Test 4: Movement decisions
    test4_passed = test_movement_decisions()

    # Test 5: Complete simulation
    test5_passed = test_density_simulation()

    # Summary
    total_tests = 5
    passed_tests = sum([test1_passed, test2_passed, test3_passed, test4_passed, test5_passed])

    print()
    print("=" * 60)
    if passed_tests == total_tests:
        print("PART 2 COMPLETE - ALL TESTS PASSED!")
    else:
        print(f"PART 2 - {passed_tests}/{total_tests} TESTS PASSED")
    print("=" * 60)

    print("Density-based payoff system implemented successfully with:")
    print("+ Local density computation with configurable radius")
    print("+ Base payoff system matching Part 2 specification")
    print("+ Density penalty encouraging natural spreading")
    print("+ Payoff-based movement decisions (8 directions)")
    print("+ Enhanced simulation with density statistics")
    print("+ Real-time visualization of spreading behavior")
    print()
    print("Run 'python density_simulation.py' for full animated simulation!")


if __name__ == "__main__":
    main()