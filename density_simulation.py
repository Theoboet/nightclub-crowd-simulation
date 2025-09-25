"""Density-based real-time simulation module.

This module implements the enhanced simulation with density-based payoffs.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from typing import List, Dict, Optional
import time

from environment import Environment
from agents import Agent, AgentInitializer
from density_behavior import DensityBehavior
from visualization import SimulationVisualizer
import config


class DensitySimulation:
    """Enhanced simulation with density-based agent behavior."""

    def __init__(self, total_agents: int = 200,
                 density_radius: float = 1.0,
                 density_penalty_factor: float = 0.005,
                 type_switch_probability: float = 0.001,
                 movement_speed: float = 3.0,
                 time_step: float = 0.1):
        """Initialize the density-based simulation.

        Args:
            total_agents: Number of agents in simulation
            density_radius: Radius for density calculation (meters)
            density_penalty_factor: Alpha value for density penalty
            type_switch_probability: Probability of type switching per step
            movement_speed: Agent movement speed (meters per time step)
            time_step: Simulation time step size
        """
        # Set random seed
        np.random.seed(config.RANDOM_SEED)

        # Create environment
        self.environment = Environment()

        # Initialize agents
        self.agent_initializer = AgentInitializer(self.environment, config.RANDOM_SEED)
        self.agents = self.agent_initializer.create_crowded_population(total_agents)

        # Create density-based behavior system
        self.behavior = DensityBehavior(
            environment=self.environment,
            density_radius=density_radius,
            density_penalty_factor=density_penalty_factor,
            type_switch_probability=type_switch_probability,
            movement_speed=movement_speed
        )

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

    def run_animated_simulation(self, interval: int = 100, save_animation: bool = False) -> None:
        """Run the simulation with real-time animation.

        Args:
            interval: Animation update interval in milliseconds
            save_animation: Whether to save animation as MP4
        """
        print("Starting density-based real-time simulation...")
        print(f"Agents: {len(self.agents)}")
        print(f"Density radius: {self.behavior.density_radius}m")
        print(f"Density penalty factor: {self.behavior.density_penalty_factor}")
        print(f"Time step: {self.time_step}s")
        print("Watch agents spread out naturally based on density!")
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

        # Save animation if requested
        if save_animation:
            try:
                print("Saving animation as MP4...")
                self.animation.save('density_simulation.mp4', writer='ffmpeg', fps=15)
                print("Animation saved as: density_simulation.mp4")
            except Exception as e:
                print(f"Could not save animation: {e}")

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

        # Update all agents using density-based behavior
        for agent in self.agents:
            self.behavior.update_agent_behavior(agent, self.agents, self.time_step)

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
        stats = self.behavior.get_density_statistics(self.agents)
        title = (f"Density-Based Simulation - Time: {self.current_time:.1f}s | "
                f"Avg Payoff: {stats['average_payoff']:.2f} | "
                f"Avg Density: {stats['average_density']:.2f} | "
                f"Unhappy: {stats['unhappy_agents']}")
        self.ax.set_title(title, fontsize=12, fontweight='bold')

        # Force redraw
        self.fig.canvas.draw_idle()

    def _collect_statistics(self) -> None:
        """Collect statistics for analysis."""
        stats = self.behavior.get_density_statistics(self.agents)
        stats['time'] = self.current_time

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
            print(f"Time: {self.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f} | "
                  f"Avg Density: {stats['average_density']:.2f} | "
                  f"Unhappy: {stats['unhappy_agents']} | "
                  f"Dance: {zone_occupancy.get('dance_main', 0)} | "
                  f"Bar: {zone_occupancy.get('bar_main', 0)}")

    def run_comparative_analysis(self, steps: int = 100) -> Dict:
        """Run a comparative analysis showing density effects.

        Args:
            steps: Number of simulation steps to run

        Returns:
            Dictionary with analysis results
        """
        print("Running comparative analysis of density effects...")

        initial_stats = self.behavior.get_density_statistics(self.agents)
        print(f"Initial: Avg payoff {initial_stats['average_payoff']:.2f}, "
              f"Avg density {initial_stats['average_density']:.2f}")

        # Run simulation for specified steps
        for step in range(steps):
            self.current_time = step * self.time_step

            # Update all agents
            for agent in self.agents:
                self.behavior.update_agent_behavior(agent, self.agents, self.time_step)

            # Log stats every 20 steps
            if step % 20 == 0:
                stats = self.behavior.get_density_statistics(self.agents)
                print(f"Step {step}: Payoff {stats['average_payoff']:.2f}, "
                      f"Density {stats['average_density']:.2f}, "
                      f"Unhappy {stats['unhappy_agents']}")

        final_stats = self.behavior.get_density_statistics(self.agents)

        analysis = {
            'initial_stats': initial_stats,
            'final_stats': final_stats,
            'payoff_change': final_stats['average_payoff'] - initial_stats['average_payoff'],
            'density_change': final_stats['average_density'] - initial_stats['average_density'],
            'spreading_effect': initial_stats['unhappy_agents'] - final_stats['unhappy_agents']
        }

        print(f"\\nAnalysis Results:")
        print(f"Payoff change: {analysis['payoff_change']:+.2f}")
        print(f"Density change: {analysis['density_change']:+.2f}")
        print(f"Agents became happier: {analysis['spreading_effect']:+d}")

        return analysis

    def get_simulation_summary(self) -> Dict:
        """Get summary statistics of the simulation."""
        if not self.stats_history:
            return {}

        summary = {
            'total_time_simulated': self.current_time,
            'total_agents': len(self.agents),
            'density_radius': self.behavior.density_radius,
            'penalty_factor': self.behavior.density_penalty_factor,
            'initial_stats': self.stats_history[0] if self.stats_history else {},
            'final_stats': self.stats_history[-1] if self.stats_history else {},
            'payoff_progression': [s['average_payoff'] for s in self.stats_history],
            'density_progression': [s['average_density'] for s in self.stats_history],
            'unhappy_progression': [s['unhappy_agents'] for s in self.stats_history],
        }

        return summary


def main():
    """Main function to run the density-based simulation."""
    print("NIGHTCLUB SIMULATION - PART 2: DENSITY-BASED PAYOFFS")
    print("=" * 55)

    # Create simulation with density parameters
    sim = DensitySimulation(
        total_agents=150,  # Good for density analysis
        density_radius=1.2,  # 1.2 meter radius for neighbor counting
        density_penalty_factor=1.5,  # Strong penalty for crowding
        type_switch_probability=0.005,  # Moderate switching
        movement_speed=2.0,
        time_step=0.1
    )

    print("Choose simulation mode:")
    print("1. Real-time animated simulation")
    print("2. Comparative analysis (no animation)")
    print("3. Step-by-step analysis")

    try:
        choice = input("Enter choice (1, 2, or 3): ").strip()

        if choice == "1":
            # Real-time animation
            sim.run_animated_simulation(interval=120)
        elif choice == "2":
            # Comparative analysis
            analysis = sim.run_comparative_analysis(steps=200)
            print("\\nDensity-based spreading analysis completed!")
        elif choice == "3":
            # Step by step
            print("Running 50 steps with detailed output...")
            for step in range(50):
                sim.current_time = step * sim.time_step

                for agent in sim.agents:
                    sim.behavior.update_agent_behavior(agent, sim.agents, sim.time_step)

                if step % 10 == 0:
                    stats = sim.behavior.get_density_statistics(sim.agents)
                    print(f"Step {step}: Payoff {stats['average_payoff']:.2f}, "
                          f"Density {stats['average_density']:.2f}")

                    # Show zone densities
                    for zone_name, zone_data in stats['density_by_zone'].items():
                        print(f"  {zone_name}: {zone_data['agents']} agents, "
                              f"density {zone_data['average_density']:.2f}")

                input("Press Enter for next step...")
        else:
            print("Invalid choice, running real-time animation...")
            sim.run_animated_simulation(interval=120)

    except KeyboardInterrupt:
        print("\\nSimulation interrupted by user")

    # Show summary
    summary = sim.get_simulation_summary()
    if summary:
        print(f"\\nSimulation completed!")
        print(f"Total time: {summary['total_time_simulated']:.1f}s")
        if 'final_stats' in summary:
            print(f"Final average payoff: {summary['final_stats']['average_payoff']:.2f}")
            print(f"Final average density: {summary['final_stats']['average_density']:.2f}")


if __name__ == "__main__":
    main()