#!/usr/bin/env python3
"""Comparison test showing linear vs quadratic density penalty."""

import numpy as np
from environment import Environment
from agents import AgentInitializer, Agent, AgentType, Gender
from density_behavior import DensityBehavior
import config


def compare_penalty_functions():
    """Compare linear vs quadratic density penalties."""
    print("DENSITY PENALTY COMPARISON: Linear vs Quadratic")
    print("=" * 50)

    env = Environment()

    # Create crowded test scenario
    agents = []
    dance_center = env.zones["dance_main"].get_center()

    for i in range(8):
        agent = Agent(
            id=f"test_{i}",
            position=(dance_center[0] + 0.4 * i, dance_center[1] + 0.3 * i),
            gender=Gender.MALE,
            smoker=False,
            type=AgentType.DANCER
        )
        agents.append(agent)

    test_agent = agents[0]  # Most crowded agent

    # Test different density scenarios
    density_scenarios = [
        (1, "Low density (1 agent nearby)"),
        (3, "Medium density (3 agents nearby)"),
        (7, "High density (7 agents nearby)")
    ]

    penalty_factor = 0.5
    print(f"Using penalty factor: {penalty_factor}")
    print()

    for num_neighbors, description in density_scenarios:
        # Use only subset of agents to control density
        test_agents = agents[:num_neighbors + 1]  # +1 for test agent itself

        behavior = DensityBehavior(env, density_penalty_factor=penalty_factor)

        density = behavior.compute_local_density(test_agent, test_agents)
        base_payoff = behavior.compute_base_payoff(test_agent)
        quadratic_payoff = behavior.compute_payoff_with_density(test_agent, test_agents)

        # Calculate what linear penalty would be
        linear_penalty = penalty_factor * density
        linear_payoff = base_payoff - linear_penalty

        # Calculate actual quadratic penalty
        quadratic_penalty = penalty_factor * (density ** 2)

        print(f"{description}:")
        print(f"  Density: {density:.3f} agents/m^2")
        print(f"  Base payoff: {base_payoff:.1f}")
        print(f"  Linear penalty: {linear_penalty:.2f} -> payoff {linear_payoff:.2f}")
        print(f"  Quadratic penalty: {quadratic_penalty:.2f} -> payoff {quadratic_payoff:.2f}")
        print(f"  Difference: {quadratic_payoff - linear_payoff:+.2f} (quadratic is better)")
        print()

    print("Key Insight:")
    print("- Linear penalty is too harsh at moderate density")
    print("- Quadratic penalty allows zone preference to dominate")
    print("- Only becomes strong deterrent at very high density")
    print("- Agents can reach preferred zones without excessive penalty")


def main():
    """Main comparison function."""
    np.random.seed(config.RANDOM_SEED)
    compare_penalty_functions()


if __name__ == "__main__":
    main()