#!/usr/bin/env python3
"""Demo script for Part 2 - Density-Based Agent Behavior."""

import numpy as np
from density_simulation import DensitySimulation
import config


def main():
    """Main demo function."""
    print("NIGHTCLUB SIMULATION - PART 2 DEMO")
    print("Density-Based Payoff System for Natural Agent Spreading")
    print("=" * 55)

    # Create simulation with zone preference prioritized
    sim = DensitySimulation(
        total_agents=120,  # Crowded for demo
        density_radius=1.2,  # Wider radius
        density_penalty_factor=0.01,  # Extremely weak density penalty
        movement_speed=4.0,  # Fast movement to preferred zones
        time_step=0.1
    )

    print(f"Created simulation with {len(sim.agents)} agents")
    print("Density System Features:")
    print(f"+ Density radius: {sim.behavior.density_radius}m")
    print(f"+ Penalty factor: {sim.behavior.density_penalty_factor}")
    print("+ Agents move to maximize payoff = base_payoff - penalty * density²")
    print("+ Watch agents spread out naturally in their preferred zones!")
    print()

    # Show initial statistics
    initial_stats = sim.behavior.get_density_statistics(sim.agents)
    print("Initial Statistics:")
    print(f"  Average payoff: {initial_stats['average_payoff']:.2f}")
    print(f"  Average density: {initial_stats['average_density']:.3f}")
    print(f"  Unhappy agents: {initial_stats['unhappy_agents']}")

    print("\nDensity by zone:")
    for zone_name, zone_data in initial_stats['density_by_zone'].items():
        print(f"  {zone_name}: {zone_data['agents']} agents, "
              f"avg density {zone_data['average_density']:.3f}")

    print()
    print("Starting real-time simulation...")
    print("Expected behavior:")
    print("- Agents stay in zones matching their type (Dancers->Dance, Drinkers->Bar)")
    print("- Within each zone, agents spread out to avoid high density areas")
    print("- No artificial collision avoidance - purely payoff-driven movement")
    print("- Close window to end simulation")
    print()

    # Run the simulation
    try:
        sim.run_animated_simulation(interval=100)  # 100ms for smooth animation
    except KeyboardInterrupt:
        print("Simulation interrupted")
    except Exception as e:
        print(f"Simulation error: {e}")

    # Show final statistics if we have them
    summary = sim.get_simulation_summary()
    if summary and 'final_stats' in summary:
        final = summary['final_stats']
        print("\nFinal Statistics:")
        print(f"  Average payoff: {final['average_payoff']:.2f}")
        print(f"  Average density: {final['average_density']:.3f}")
        print(f"  Unhappy agents: {final['unhappy_agents']}")

        # Show improvement
        payoff_change = final['average_payoff'] - initial_stats['average_payoff']
        density_change = final['average_density'] - initial_stats['average_density']
        print(f"\nChanges:")
        print(f"  Payoff change: {payoff_change:+.2f}")
        print(f"  Density change: {density_change:+.3f}")

    print("\nPart 2 Complete: Density-based spreading implemented!")


if __name__ == "__main__":
    main()