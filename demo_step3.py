#!/usr/bin/env python3
"""Demo script for Step 3 - Real-time Agent Behavior Simulation."""

import numpy as np
from simulation import RealTimeSimulation
import config


def main():
    """Main demo function."""
    print("NIGHTCLUB SIMULATION - STEP 3 DEMO")
    print("Real-time Agent Behavior with Movement and Type Switching")
    print("=" * 60)

    # Create simulation with moderate settings for demo
    sim = RealTimeSimulation(
        total_agents=150,  # Good number for visibility
        type_switch_probability=0.01,  # 1% chance per step
        movement_speed=2.5,  # Visible movement
        time_step=0.1  # Smooth animation
    )

    print(f"Created simulation with {len(sim.agents)} agents")
    print("Features:")
    print("+ Agents move toward zones matching their type")
    print("+ Type switching based on payoff and probability")
    print("+ Real-time payoff monitoring")
    print("+ Visual feedback showing agent movement over time")
    print()

    print("Starting real-time animated simulation...")
    print("Watch agents move and change types dynamically!")
    print("Close the window to end simulation.")
    print()

    # Run the animated simulation
    try:
        sim.run_animated_simulation(interval=80)  # 80ms updates for smooth animation
    except KeyboardInterrupt:
        print("Simulation interrupted")
    except Exception as e:
        print(f"Simulation error: {e}")

    # Show final statistics
    summary = sim.get_simulation_summary()
    if summary:
        print("\nSimulation Summary:")
        print(f"Total time simulated: {summary['total_time_simulated']:.1f} seconds")
        if 'final_stats' in summary:
            final = summary['final_stats']
            print(f"Final average payoff: {final['average_payoff']:.2f}")
            print(f"Final unhappy agents: {final['unhappy_agents']}")

            # Show payoff progression
            if 'average_payoff_over_time' in summary and summary['average_payoff_over_time']:
                initial_payoff = summary['average_payoff_over_time'][0]
                final_payoff = summary['average_payoff_over_time'][-1]
                print(f"Payoff change: {final_payoff - initial_payoff:+.2f}")

    print("\nStep 3 Complete: Real-time agent behavior with visual simulation!")


if __name__ == "__main__":
    main()