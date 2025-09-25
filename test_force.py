"""Simple test script for force-based approach."""

from force_simulation import ForceBasedSimulation
import matplotlib.pyplot as plt

def test_force_approach():
    """Test the force-based approach without user input."""
    print("Testing Force-Based Approach...")

    # Create force-based simulation
    sim = ForceBasedSimulation(
        total_agents=50,  # Smaller number for testing
        use_force_approach=True,
        time_step=0.1
    )

    # Run a few steps manually
    print("Running 20 simulation steps...")

    for step in range(20):
        sim.current_time = step * sim.time_step

        # Update all agents
        for agent in sim.agents:
            sim.behavior.update_agent_behavior(agent, sim.time_step, sim.agents)

        # Collect statistics every 5 steps
        if step % 5 == 0:
            stats = sim.behavior.get_behavior_statistics(sim.agents)

            # Count agents by zone
            zone_count = {}
            for agent in sim.agents:
                x, y = agent.get_position()
                zone = sim.environment.get_zone_by_point(x, y)
                if zone:
                    zone_count[zone.id] = zone_count.get(zone.id, 0) + 1

            print(f"Step {step}:")
            print(f"  Avg Payoff: {stats['average_payoff']:.2f}")
            print(f"  Avg Speed: {stats.get('average_speed', 0):.2f}")
            print(f"  Agents with Repulsion: {stats.get('agents_with_repulsion', 0)}")
            print(f"  Zone Distribution: Dance={zone_count.get('dance_main', 0)}, "
                  f"Bar={zone_count.get('bar_main', 0)}, "
                  f"Smoking={zone_count.get('smoking_area', 0)}")
            print()

    print("Force-based approach test completed!")
    return sim

def test_comparison():
    """Test both approaches side by side."""
    print("Testing Both Approaches...")

    # Test force-based
    print("\n=== FORCE-BASED ===")
    force_sim = test_force_approach()

    # Test payoff-based
    print("\n=== PAYOFF-BASED ===")
    payoff_sim = ForceBasedSimulation(
        total_agents=50,
        use_force_approach=False,
        time_step=0.1
    )

    print("Running 20 simulation steps...")
    for step in range(20):
        payoff_sim.current_time = step * payoff_sim.time_step

        # Update all agents (different call for payoff-based)
        for agent in payoff_sim.agents:
            payoff_sim.behavior.update_agent_behavior(agent, payoff_sim.time_step)

        # Collect statistics every 5 steps
        if step % 5 == 0:
            stats = payoff_sim.behavior.get_behavior_statistics(payoff_sim.agents)

            # Count agents by zone
            zone_count = {}
            for agent in payoff_sim.agents:
                x, y = agent.get_position()
                zone = payoff_sim.environment.get_zone_by_point(x, y)
                if zone:
                    zone_count[zone.id] = zone_count.get(zone.id, 0) + 1

            print(f"Step {step}:")
            print(f"  Avg Payoff: {stats['average_payoff']:.2f}")
            print(f"  Unhappy Agents: {stats['unhappy_agents']}")
            print(f"  Zone Distribution: Dance={zone_count.get('dance_main', 0)}, "
                  f"Bar={zone_count.get('bar_main', 0)}, "
                  f"Smoking={zone_count.get('smoking_area', 0)}")
            print()

    print("Comparison test completed!")

if __name__ == "__main__":
    test_comparison()