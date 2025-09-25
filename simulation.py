"""Real-time simulation module for nightclub simulation.

This module implements the main simulation loop with real-time visualization.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from typing import List, Dict, Optional
import time

from environment import Environment
from agents import Agent, AgentInitializer
from behavior import AgentBehavior
from visualization import SimulationVisualizer
import config


class RealTimeSimulation:
    """Main simulation class with real-time visualization."""

    def __init__(self, total_agents: int = 200,
                 type_switch_probability: float = 0.002,
                 movement_speed: float = 1.5,
                 time_step: float = 0.1):
        """Initialize the real-time simulation.

        Args:
            total_agents: Number of agents in simulation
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

        # Create behavior system
        self.behavior = AgentBehavior(
            environment=self.environment,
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

    def run_animated_simulation(self, interval: int = 50, save_animation: bool = False) -> None:
        """Run the simulation with real-time animation.

        Args:
            interval: Animation update interval in milliseconds
            save_animation: Whether to save animation as MP4 (requires ffmpeg)
        """
        print("Starting real-time animated simulation...")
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

        # Save animation if requested
        if save_animation:
            try:
                print("Saving animation as MP4...")
                self.animation.save('nightclub_simulation.mp4', writer='ffmpeg', fps=20)
                print("Animation saved as: nightclub_simulation.mp4")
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

        # Update all agents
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
        title = (f"Nightclub Simulation - Time: {self.current_time:.1f}s | "
                f"Avg Payoff: {stats['average_payoff']:.2f} | "
                f"Unhappy: {stats['unhappy_agents']}")
        self.ax.set_title(title, fontsize=14, fontweight='bold')

        # Force redraw
        self.fig.canvas.draw_idle()

    def _collect_statistics(self) -> None:
        """Collect statistics for analysis."""
        stats = self.behavior.get_behavior_statistics(self.agents)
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
                  f"Unhappy: {stats['unhappy_agents']} | "
                  f"Dance: {zone_occupancy.get('dance_main', 0)} | "
                  f"Bar: {zone_occupancy.get('bar_main', 0)} | "
                  f"Smoking: {zone_occupancy.get('smoking_area', 0)}")

    def run_step_by_step_simulation(self, max_steps: int = 100) -> None:
        """Run simulation step by step with manual control.

        Args:
            max_steps: Maximum number of steps to run
        """
        print("Step-by-step simulation mode")
        print("Press Enter to advance each step, 'q' to quit")
        print()

        for step in range(max_steps):
            # Update simulation
            self.current_time = step * self.time_step

            # Update all agents
            for agent in self.agents:
                self.behavior.update_agent_behavior(agent, self.time_step)

            # Update visualization
            self._update_visualization()

            # Show statistics
            stats = self.behavior.get_behavior_statistics(self.agents)
            print(f"Step {step}: Time {self.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f} | "
                  f"Unhappy: {stats['unhappy_agents']}")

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
            'total_time_simulated': self.current_time,
            'total_agents': len(self.agents),
            'initial_stats': self.stats_history[0] if self.stats_history else {},
            'final_stats': self.stats_history[-1] if self.stats_history else {},
            'average_payoff_over_time': [s['average_payoff'] for s in self.stats_history],
            'unhappy_agents_over_time': [s['unhappy_agents'] for s in self.stats_history],
        }

        return summary


def main():
    """Main function to run the real-time simulation."""
    print("NIGHTCLUB SIMULATION - STEP 3: REAL-TIME BEHAVIOR")
    print("=" * 50)

    # Create simulation
    sim = RealTimeSimulation(
        total_agents=200,  # Slightly fewer for better performance
        type_switch_probability=0.005,  # 0.5% chance per step
        movement_speed=2.0,
        time_step=0.1
    )

    print("Choose simulation mode:")
    print("1. Real-time animated simulation")
    print("2. Step-by-step manual simulation")

    try:
        choice = input("Enter choice (1 or 2): ").strip()

        if choice == "1":
            # Real-time animation
            sim.run_animated_simulation(interval=100)
        elif choice == "2":
            # Step-by-step
            sim.run_step_by_step_simulation(max_steps=50)
        else:
            print("Invalid choice, running real-time animation...")
            sim.run_animated_simulation(interval=100)

    except KeyboardInterrupt:
        print("\\nSimulation interrupted by user")

    # Show summary
    summary = sim.get_simulation_summary()
    if summary:
        print(f"\\nSimulation completed!")
        print(f"Total time: {summary['total_time_simulated']:.1f}s")
        print(f"Final average payoff: {summary['final_stats']['average_payoff']:.2f}")


if __name__ == "__main__":
    main()