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
from force_behavior import ForceBehavior  # Force-based approach
from visualization import SimulationVisualizer
import config


class ForceBasedSimulation:
    """Simulation class using force-based movement."""

    def __init__(self, total_agents: int = 200,
                 type_switch_probability: float = None,
                 max_speed: float = None,
                 time_step: float = None):
        """Initialize the force-based simulation.

        Args:
            total_agents: Number of agents in simulation
            type_switch_probability: Probability of type switching per step (defaults to config)
            max_speed: Maximum agent speed (defaults to config)
            time_step: Simulation time step size (defaults to config)
        """
        # Set random seed
        np.random.seed(config.RANDOM_SEED)

        # Create environment
        self.environment = Environment()

        # Initialize agents
        self.agent_initializer = AgentInitializer(self.environment, config.RANDOM_SEED)
        self.agents, groups = self.agent_initializer.create_crowded_population(
            total_agents=total_agents,
            dancer_proportion=config.DANCER_PROPORTION,
            drinker_proportion=config.DRINKER_PROPORTION,
            wallflower_proportion=config.WALLFLOWER_PROPORTION
        )

        # Use config values if not provided
        if type_switch_probability is None:
            type_switch_probability = config.TYPE_SWITCH_PROBABILITY
        if max_speed is None:
            max_speed = config.MAX_SPEED

        # Create force-based behavior system with config parameters
        self.behavior = ForceBehavior(
            environment=self.environment,
            type_switch_probability=type_switch_probability,
            max_speed=max_speed,
            k_g=config.K_G,
            k_dj=config.K_DJ,
            k_flow=config.K_FLOW,
            eta=config.ETA,
            eta_wall=config.ETA_WALL,
            beta=config.BETA,
            d_safe=config.D_SAFE,
            d_wall=config.D_WALL,
            d_flow=config.D_FLOW,
            collision_radius=config.COLLISION_RADIUS,
            wait_time=config.WAIT_TIME,
            p=config.P,
            flow_min_speed=config.FLOW_MIN_SPEED,
            flow_min_alignment=config.FLOW_MIN_ALIGNMENT,
            w_g=config.W_G,
            w_r=config.W_R,
            w_m=config.W_M
        )
        # Store groups in behavior system
        self.behavior.groups = groups
        print("Using FORCE-BASED movement approach")

        # Simulation parameters
        self.time_step = time_step if time_step is not None else config.TIME_STEP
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
        print("Starting Force-Based animated simulation...")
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

        # Update all agents using force-based approach
        for agent in self.agents:
            self.behavior.update_agent_behavior(agent, self.time_step, self.agents, self.current_time)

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

        title = f"Force-Based - Time: {self.current_time:.1f}s | Avg Payoff: {stats['average_payoff']:.2f}"
        title += f" | Avg Speed: {stats.get('average_speed', 0):.2f}"
        title += f" | Repulsion: {stats.get('agents_with_repulsion', 0)}"

        self.ax.set_title(title, fontsize=12, fontweight='bold')

        # Force redraw
        self.fig.canvas.draw_idle()

    def _collect_statistics(self) -> None:
        """Collect statistics for analysis."""
        stats = self.behavior.get_behavior_statistics(self.agents)
        stats['time'] = self.current_time
        stats['approach'] = 'force'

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
            print(f"[Force] Time: {self.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f} | "
                  f"Dance: {zone_occupancy.get('dance_main', 0)} | "
                  f"Bar: {zone_occupancy.get('bar_main', 0)} | "
                  f"Smoking: {zone_occupancy.get('smoking_area', 0)}")

    def run_step_by_step_simulation(self, max_steps: int = 100) -> None:
        """Run simulation step by step with manual control.

        Args:
            max_steps: Maximum number of steps to run
        """
        print("Step-by-step Force-Based simulation mode")
        print("Press Enter to advance each step, 'q' to quit")
        print()

        for step in range(max_steps):
            # Update simulation
            self.current_time = step * self.time_step

            # Update all agents
            for agent in self.agents:
                self.behavior.update_agent_behavior(agent, self.time_step, self.agents, self.current_time)

            # Update visualization
            self._update_visualization()

            # Show statistics
            stats = self.behavior.get_behavior_statistics(self.agents)
            print(f"Step {step}: Time {self.current_time:.1f}s | "
                  f"Avg Payoff: {stats['average_payoff']:.2f}")
            print(f"  Avg Speed: {stats.get('average_speed', 0):.2f} | "
                  f"Agents with Repulsion: {stats.get('agents_with_repulsion', 0)}")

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
            'approach': 'force-based',
            'total_time_simulated': self.current_time,
            'total_agents': len(self.agents),
            'initial_stats': self.stats_history[0] if self.stats_history else {},
            'final_stats': self.stats_history[-1] if self.stats_history else {},
            'average_payoff_over_time': [s['average_payoff'] for s in self.stats_history],
        }

        summary['average_speed_over_time'] = [s.get('average_speed', 0) for s in self.stats_history]
        summary['repulsion_events_over_time'] = [s.get('agents_with_repulsion', 0) for s in self.stats_history]

        return summary


def main():
    """Main function to run the force-based simulation."""
    print("NIGHTCLUB SIMULATION - FORCE-BASED MOVEMENT")
    print("=" * 45)

    print("Choose visualization mode:")
    print("1. Real-time animated simulation")
    print("2. Step-by-step manual simulation")

    try:
        choice = input("Enter choice (1 or 2): ").strip()

        # Create simulation (using config defaults)
        sim = ForceBasedSimulation(total_agents=config.TOTAL_AGENTS)

        if choice == "2":
            sim.run_step_by_step_simulation(max_steps=50)
        else:
            sim.run_animated_simulation(interval=100)

    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")

    except EOFError:
        print("No input provided, running animated simulation...")
        sim = ForceBasedSimulation()
        sim.run_animated_simulation()


if __name__ == "__main__":
    main()