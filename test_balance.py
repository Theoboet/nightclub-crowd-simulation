#!/usr/bin/env python3
"""Test script to verify zone preference dominates over density penalty."""

import numpy as np
from environment import Environment
from agents import AgentInitializer
from density_behavior import DensityBehavior
import config


def test_zone_preference_balance():
    """Test that zone preference dominates over density concerns."""
    print("TESTING ZONE PREFERENCE vs DENSITY PENALTY BALANCE")
    print("=" * 55)

    # Set random seed
    np.random.seed(config.RANDOM_SEED)

    # Create environment and agents
    env = Environment()
    initializer = AgentInitializer(env, config.RANDOM_SEED)
    agents = initializer.create_crowded_population(100)

    # Create behavior system with extremely weak density penalty
    behavior = DensityBehavior(env, density_penalty_factor=0.005, type_switch_probability=0.001)

    print(f"Testing with {len(agents)} agents")
    print(f"Density penalty factor: {behavior.density_penalty_factor} (weak)")
    print(f"Movement speed: {behavior.movement_speed} (fast)")

    # Get initial statistics
    initial_stats = behavior.get_density_statistics(agents)
    print(f"\nInitial state:")
    print(f"  Average payoff: {initial_stats['average_payoff']:.2f}")
    print(f"  Unhappy agents: {initial_stats['unhappy_agents']}")
    print(f"  Average density: {initial_stats['average_density']:.3f}")

    # Count agents in wrong zones initially
    wrong_zone_count = 0
    for agent in agents:
        base_payoff = behavior.compute_base_payoff(agent)
        if base_payoff <= 0:
            wrong_zone_count += 1

    print(f"  Agents in wrong zones: {wrong_zone_count}")

    # Run simulation for several steps
    print(f"\nRunning 50 simulation steps...")

    for step in range(50):
        for agent in agents:
            behavior.update_agent_behavior(agent, agents, 0.1)

        # Report progress every 10 steps
        if step % 10 == 0:
            stats = behavior.get_density_statistics(agents)

            # Count agents in wrong zones
            wrong_zone_count = 0
            for agent in agents:
                base_payoff = behavior.compute_base_payoff(agent)
                if base_payoff <= 0:
                    wrong_zone_count += 1

            print(f"  Step {step:2d}: Payoff {stats['average_payoff']:.2f}, "
                  f"Unhappy {stats['unhappy_agents']}, "
                  f"Wrong zones {wrong_zone_count}, "
                  f"Density {stats['average_density']:.3f}")

    # Final statistics
    final_stats = behavior.get_density_statistics(agents)

    # Count final wrong zone agents
    final_wrong_zone_count = 0
    for agent in agents:
        base_payoff = behavior.compute_base_payoff(agent)
        if base_payoff <= 0:
            final_wrong_zone_count += 1

    print(f"\nFinal state:")
    print(f"  Average payoff: {final_stats['average_payoff']:.2f}")
    print(f"  Unhappy agents: {final_stats['unhappy_agents']}")
    print(f"  Average density: {final_stats['average_density']:.3f}")
    print(f"  Agents in wrong zones: {final_wrong_zone_count}")

    # Analyze results
    payoff_improvement = final_stats['average_payoff'] - initial_stats['average_payoff']
    unhappy_improvement = initial_stats['unhappy_agents'] - final_stats['unhappy_agents']
    zone_improvement = wrong_zone_count - final_wrong_zone_count

    print(f"\nIMPROVEMENT ANALYSIS:")
    print(f"  Payoff change: {payoff_improvement:+.2f}")
    print(f"  Unhappy reduction: {unhappy_improvement:+d}")
    print(f"  Agents reached correct zones: {zone_improvement:+d}")

    # Success criteria
    success = (
        payoff_improvement > 0 and
        final_stats['unhappy_agents'] <= initial_stats['unhappy_agents'] and
        final_wrong_zone_count < wrong_zone_count
    )

    print(f"\nBALANCE TEST: {'SUCCESS' if success else 'NEEDS ADJUSTMENT'}")

    if success:
        print("+ Zone preference dominates - agents reach preferred zones")
        print("+ Payoff improves over time")
        print("+ Unhappiness does not grow")
    else:
        print("- Density penalty may still be too strong")
        print("- Consider reducing penalty factor further")

    return success


if __name__ == "__main__":
    test_zone_preference_balance()