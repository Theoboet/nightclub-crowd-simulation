"""Force-based simulation module for nightclub simulation.

This module implements a simulation using the force-based movement approach
while keeping the original payoff-based approach available for comparison.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from typing import List, Dict, Optional
import time

from environment import Environment
from agents import Agent, AgentInitializer
from force_behavior import ForceBehavior  # New force-based approach
from behavior import AgentBehavior         # Original payoff-based approach
from visualization import SimulationVisualizer
import config


class ForceBasedSimulation:
    """Simulation class using force-based movement."""

    def __init__(self, total_agents: int = 200,
                 type_switch_probability: float = 0.002,
                 max_speed: float = 2.0,
                 time_step: float = 0.1,
                 use_force_approach: bool = True):
        """Initialize the force-based simulation.

        Args:
            total_agents: Number of agents in simulation
            type_switch_probability: Probability of type switching per step
            max_speed: Maximum agent speed
            time_step: Simulation time step size
            use_force_approach: If True, use force-based movement; if False, use payoff-based
        """
        # Set random seed
        np.random.seed(config.RANDOM_SEED)

        # Create environment
        self.environment = Environment()

        # Initialize agents
        self.agent_initializer = AgentInitializer(self.environment, config.RANDOM_SEED)
        self.agents = self.agent_initializer.create_crowded_population(total_agents)

        # Create behavior system - choose approach
        self.use_force_approach = use_force_approach

        if use_force_approach:
            self.behavior = ForceBehavior(
                environment=self.environment,
                type_switch_probability=type_switch_probability,
                max_speed=max_speed
            )
            print("Using FORCE-BASED movement approach")
        else:
            self.behavior = AgentBehavior(
                environment=self.environment,
                type_switch_probability=type_switch_probability,
                movement_speed=max_speed
            )
            print("Using PAYOFF-BASED movement approach")

        # Simulation parameters
        self.time_step = time_step
        self.current_time = 0.0
        self.max_time = 60.0  # 60 seconds of simulation

        # Visualization
        self.visualizer = SimulationVisualizer(self.environment)
        self.fig = self.visualizer.fig
        self.ax = self.visualizer.ax

        # Animation
        self.animation = None

        # Statistics tracking
        self.stats_history = []

    def run_animated_simulation(self, interval: int = 50) -> None:
        """Run the simulation with real-time animation.

        Args:
            interval: Animation update interval in milliseconds
        """
        approach_name = "Force-Based" if self.use_force_approach else "Payoff-Based"
        print(f"Starting {approach_name} animated simulation...")
        print(f"Agents: {len(self.agents)}")
        print(f"Time step: {self.time_step}s")
        print(f"Animation interval: {interval}ms")
        print("Close the window to stop simulation.")
        print()

        # Create animation
        self.animation = animation.FuncAnimation(
            self.fig, self._update_frame,
            frames=int(self.max_time / self.time_step),
            interval=interval,
            blit=False,
            repeat=True
        )

        # Show animation
        plt.show()

    def _update_frame(self, frame: int) -> List:
        """Update function for animation frame.

        Args:
            frame: Current frame number

        Returns:
            List of artists for blitting
        """
        # Update simulation time
        self.current_time = frame * self.time_step

        # Stop if max time reached
        if self.current_time >= self.max_time:
            return []

        # Update all agents - different call signature for force-based approach
        if self.use_force_approach:
            for agent in self.agents:
                self.behavior.update_agent_behavior(agent, self.time_step, self.agents)
        else:
            for agent in self.agents:
                self.behavior.update_agent_behavior(agent, self.time_step)

        # Update visualization
        self._update_visualization()

        # Collect statistics every 10 frames
        if frame % 10 == 0:
            self._collect_statistics()

        return []

    def _update_visualization(self) -> None:
        """Update the visualization with current agent positions."""
        # Clear the axes
        self.ax.clear()

        # Redraw environment
        self.visualizer.setup_plot()
        self.visualizer.draw_environment()

        # Convert agents to visualization format
        agent_data = []
        for agent in self.agents:
            x, y = agent.get_position()
            agent_data.append({
                'x': x,
                'y': y,
                'type': agent.type.value,
                'gender': agent.gender.value
            })

        # Draw agents
        self.visualizer.draw_agents(agent_data)

        # Add time and statistics to title
        stats = self.behavior.get_behavior_statistics(self.agents)
        approach_name = "Force-Based" if self.use_force_approach else "Payoff-Based"

        title = f"{approach_name} - Time: {self.current_time:.1f}s | Avg Payoff: {stats['average_payoff']:.2f}"

        # Add force-specific stats if using force approach
        if self.use_force_approach and hasattr(stats, 'average_speed'):
            title += f" | Avg Speed: {stats.get('average_speed', 0):.2f}"
            title += f" | Repulsion: {stats.get('agents_with_repulsion', 0)}"
        else:
            title += f" | Unhappy: {stats['unhappy_agents']}"

        self.ax.set_title(title, fontsize=12, fontweight='bold')

        # Force redraw
        self.fig.canvas.draw_idle()

    def _collect_statistics(self) -> None:
        """Collect statistics for analysis."""
        stats = self.behavior.get_behavior_statistics(self.agents)
        stats['time'] = self.current_time
        stats['approach'] = 'force' if self.use_force_approach else 'payoff'

        # Add zone occupancy
        zone_occupancy = {}
        for agent in self.agents:
            x, y = agent.get_position()
            zone = self.environment.get_zone_by_point(x, y)
            if zone:
                zone_occupancy[zone.id] = zone_occupancy.get(zone.id, 0) + 1

        stats['zone_occupancy'] = zone_occupancy
        self.stats_history.append(stats)

        # Print periodic updates
        if len(self.stats_history) % 5 == 0:  # Every 5 collections
            approach_name = "Force" if self.use_force_approach else "Payoff"
            print(f"[{approach_name}] Time: {self.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f} | "
                  f"Dance: {zone_occupancy.get('dance_main', 0)} | "
                  f"Bar: {zone_occupancy.get('bar_main', 0)} | "
                  f"Smoking: {zone_occupancy.get('smoking_area', 0)}")

    def run_step_by_step_simulation(self, max_steps: int = 100) -> None:
        """Run simulation step by step with manual control.

        Args:
            max_steps: Maximum number of steps to run
        """
        approach_name = "Force-Based" if self.use_force_approach else "Payoff-Based"
        print(f"Step-by-step {approach_name} simulation mode")
        print("Press Enter to advance each step, 'q' to quit")
        print()

        for step in range(max_steps):
            # Update simulation
            self.current_time = step * self.time_step

            # Update all agents
            if self.use_force_approach:
                for agent in self.agents:
                    self.behavior.update_agent_behavior(agent, self.time_step, self.agents)
            else:
                for agent in self.agents:
                    self.behavior.update_agent_behavior(agent, self.time_step)

            # Update visualization
            self._update_visualization()

            # Show statistics
            stats = self.behavior.get_behavior_statistics(self.agents)
            print(f"Step {step}: Time {self.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f}")

            if self.use_force_approach:
                print(f"  Avg Speed: {stats.get('average_speed', 0):.2f} | "
                      f"Agents with Repulsion: {stats.get('agents_with_repulsion', 0)}")
            else:
                print(f"  Unhappy Agents: {stats['unhappy_agents']}")

            # Wait for user input
            user_input = input("Press Enter for next step, 'q' to quit: ").strip().lower()
            if user_input == 'q':
                break

            plt.pause(0.1)  # Small pause to update display

    def get_simulation_summary(self) -> Dict:
        """Get summary statistics of the simulation.

        Returns:
            Dictionary with simulation summary
        """
        if not self.stats_history:
            return {}

        summary = {
            'approach': 'force-based' if self.use_force_approach else 'payoff-based',
            'total_time_simulated': self.current_time,
            'total_agents': len(self.agents),
            'initial_stats': self.stats_history[0] if self.stats_history else {},
            'final_stats': self.stats_history[-1] if self.stats_history else {},
            'average_payoff_over_time': [s['average_payoff'] for s in self.stats_history],
        }

        if self.use_force_approach:
            summary['average_speed_over_time'] = [s.get('average_speed', 0) for s in self.stats_history]
            summary['repulsion_events_over_time'] = [s.get('agents_with_repulsion', 0) for s in self.stats_history]
        else:
            summary['unhappy_agents_over_time'] = [s['unhappy_agents'] for s in self.stats_history]

        return summary


def compare_approaches():
    """Run both approaches for comparison."""
    print("COMPARISON MODE: Running both Force-Based and Payoff-Based approaches")
    print("=" * 70)

    # Test parameters
    test_agents = 150
    test_time_steps = 200

    # Run force-based approach
    print("\n1. Running Force-Based Approach...")
    force_sim = ForceBasedSimulation(
        total_agents=test_agents,
        use_force_approach=True,
        time_step=0.1
    )

    # Run payoff-based approach
    print("\n2. Running Payoff-Based Approach...")
    payoff_sim = ForceBasedSimulation(
        total_agents=test_agents,
        use_force_approach=False,
        time_step=0.1
    )

    print("\nBoth simulations initialized. Choose visualization mode:")
    print("1. Force-based animated")
    print("2. Payoff-based animated")
    print("3. Force-based step-by-step")
    print("4. Payoff-based step-by-step")

    try:
        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            force_sim.run_animated_simulation(interval=100)
        elif choice == "2":
            payoff_sim.run_animated_simulation(interval=100)
        elif choice == "3":
            force_sim.run_step_by_step_simulation(max_steps=50)
        elif choice == "4":
            payoff_sim.run_step_by_step_simulation(max_steps=50)
        else:
            print("Invalid choice, running force-based animation...")
            force_sim.run_animated_simulation(interval=100)

    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")


def main():
    """Main function to run the force-based simulation."""
    print("NIGHTCLUB SIMULATION - FORCE-BASED MOVEMENT APPROACH")
    print("=" * 55)

    print("Choose mode:")
    print("1. Force-based approach only")
    print("2. Payoff-based approach only")
    print("3. Compare both approaches")

    try:
        mode_choice = input("Enter choice (1-3): ").strip()

        if mode_choice == "1":
            sim = ForceBasedSimulation(use_force_approach=True)
            print("\nChoose visualization:")
            print("1. Real-time animated")
            print("2. Step-by-step")
            viz_choice = input("Enter choice (1-2): ").strip()

            if viz_choice == "2":
                sim.run_step_by_step_simulation()
            else:
                sim.run_animated_simulation()

        elif mode_choice == "2":
            sim = ForceBasedSimulation(use_force_approach=False)
            print("\nChoose visualization:")
            print("1. Real-time animated")
            print("2. Step-by-step")
            viz_choice = input("Enter choice (1-2): ").strip()

            if viz_choice == "2":
                sim.run_step_by_step_simulation()
            else:
                sim.run_animated_simulation()

        elif mode_choice == "3":
            compare_approaches()

        else:
            print("Invalid choice, running force-based approach...")
            sim = ForceBasedSimulation(use_force_approach=True)
            sim.run_animated_simulation()

    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")


if __name__ == "__main__":
    main()