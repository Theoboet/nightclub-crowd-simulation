"""Visualization module for the nightclub simulation.

This module provides functions to visualize the environment and agents.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
from typing import List, Dict, Optional
import numpy as np

from environment import Environment, Zone
import config


class SimulationVisualizer:
    """Main class for visualizing the nightclub simulation."""

    def __init__(self, environment: Environment):
        """Initialize the visualizer with an environment."""
        self.environment = environment
        self.fig, self.ax = plt.subplots(figsize=config.FIGURE_SIZE)
        self.setup_plot()

    def setup_plot(self) -> None:
        """Set up the basic plot configuration."""
        self.ax.set_xlim(0, self.environment.width)
        self.ax.set_ylim(0, self.environment.height)
        self.ax.set_aspect('equal')
        self.ax.set_title('Nightclub Simulation', fontsize=16, fontweight='bold')
        self.ax.set_xlabel('X Position (meters)', fontsize=12)
        self.ax.set_ylabel('Y Position (meters)', fontsize=12)
        self.ax.grid(True, alpha=0.3)

    def draw_environment(self) -> None:
        """Draw the environment zones and connections."""
        # Clear previous drawings
        self.ax.clear()
        self.setup_plot()

        # Draw zones
        for zone_id, zone in self.environment.zones.items():
            self._draw_zone(zone)

        # Draw connections
        self._draw_connections()

        # Add legend
        self._add_legend()

    def _draw_zone(self, zone: Zone) -> None:
        """Draw a single zone."""
        # Get zone color
        color = config.ZONE_COLORS.get(zone.role, '#CCCCCC')

        # Extract polygon coordinates
        if hasattr(zone.polygon.exterior, 'coords'):
            coords = list(zone.polygon.exterior.coords)
            xs, ys = zip(*coords)

            # Draw filled polygon
            self.ax.fill(xs, ys, color=color, alpha=0.7,
                        edgecolor='black', linewidth=1.5)

            # Add zone label at center
            center = zone.get_center()
            self.ax.text(center[0], center[1], f"{zone.role}\\n{zone.id}",
                        ha='center', va='center', fontweight='bold',
                        fontsize=8, bbox=dict(boxstyle="round,pad=0.3",
                        facecolor='white', alpha=0.8))

    def _draw_connections(self) -> None:
        """Draw connections between zones."""
        drawn_connections = set()

        for connection in self.environment.connections:
            # Avoid drawing duplicate bidirectional connections
            connection_key = tuple(sorted([connection.from_zone, connection.to_zone]))
            if connection_key in drawn_connections:
                continue
            drawn_connections.add(connection_key)

            # Get zone centers
            if (connection.from_zone in self.environment.zones and
                connection.to_zone in self.environment.zones):

                from_zone = self.environment.zones[connection.from_zone]
                to_zone = self.environment.zones[connection.to_zone]

                from_center = from_zone.get_center()
                to_center = to_zone.get_center()

                # Draw connection line
                line_style = self._get_connection_style(connection.type)
                self.ax.plot([from_center[0], to_center[0]],
                           [from_center[1], to_center[1]],
                           **line_style, alpha=0.6)

    def _get_connection_style(self, connection_type: str) -> Dict:
        """Get the line style for a connection type."""
        styles = {
            'direct': {'color': 'green', 'linewidth': 3, 'linestyle': '-'},
            'corridor': {'color': 'blue', 'linewidth': 2, 'linestyle': '--'},
            'restricted': {'color': 'red', 'linewidth': 1, 'linestyle': ':'}
        }
        return styles.get(connection_type, {'color': 'gray', 'linewidth': 1})

    def _add_legend(self) -> None:
        """Add legend for zones and connections."""
        # Zone legend
        zone_legend_elements = []
        for zone_type, color in config.ZONE_COLORS.items():
            zone_legend_elements.append(
                patches.Patch(color=color, label=zone_type.capitalize())
            )

        # Connection legend
        connection_legend_elements = [
            plt.Line2D([0], [0], color='green', linewidth=3, label='Direct'),
            plt.Line2D([0], [0], color='blue', linewidth=2, linestyle='--', label='Corridor'),
            plt.Line2D([0], [0], color='red', linewidth=1, linestyle=':', label='Restricted')
        ]

        # Create legends
        zone_legend = self.ax.legend(handles=zone_legend_elements,
                                   loc='upper left', bbox_to_anchor=(1.02, 1),
                                   title='Zone Types')
        self.ax.add_artist(zone_legend)

        connection_legend = self.ax.legend(handles=connection_legend_elements,
                                         loc='upper left', bbox_to_anchor=(1.02, 0.6),
                                         title='Connections')

    def draw_agents(self, agents: List[Dict]) -> None:
        """Draw agents on the visualization.

        Args:
            agents: List of agent dictionaries with keys: x, y, type, gender
        """
        # Agent type colors
        agent_colors = {
            'dancer': 'red',
            'drinker': 'blue',
            'wallflower': 'green',
            'smoker': 'orange',
            'dj': 'purple'
        }

        # Agent type markers
        agent_markers = {
            'male': 'o',
            'female': 's'
        }

        # Group agents by type and gender for efficient plotting
        agent_groups = {}
        for agent in agents:
            key = (agent.get('type', 'unknown'), agent.get('gender', 'unknown'))
            if key not in agent_groups:
                agent_groups[key] = {'x': [], 'y': []}
            agent_groups[key]['x'].append(agent['x'])
            agent_groups[key]['y'].append(agent['y'])

        # Plot each group
        for (agent_type, gender), positions in agent_groups.items():
            color = agent_colors.get(agent_type, 'gray')
            marker = agent_markers.get(gender, 'o')

            self.ax.scatter(positions['x'], positions['y'],
                          c=color, marker=marker, s=50, alpha=0.8,
                          edgecolors='black', linewidth=0.5)

    def save_plot(self, filename: str) -> None:
        """Save the current plot to file."""
        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')

    def show(self) -> None:
        """Display the plot."""
        plt.tight_layout()
        plt.show()

    def update_visualization(self, agents: Optional[List[Dict]] = None) -> None:
        """Update the visualization with current state."""
        self.draw_environment()
        if agents:
            self.draw_agents(agents)
        plt.draw()
        plt.pause(0.01)  # Small pause to allow plot to update


def create_test_visualization(environment: Environment) -> None:
    """Create a test visualization of the environment."""
    visualizer = SimulationVisualizer(environment)

    # Draw environment only
    visualizer.draw_environment()

    # Add some test agents for demonstration
    test_agents = [
        {'x': 15, 'y': 12, 'type': 'dancer', 'gender': 'female'},
        {'x': 12, 'y': 10, 'type': 'dancer', 'gender': 'male'},
        {'x': 15, 'y': 17, 'type': 'drinker', 'gender': 'male'},
        {'x': 18, 'y': 17, 'type': 'drinker', 'gender': 'female'},
        {'x': 4, 'y': 12, 'type': 'socializer', 'gender': 'female'},
        {'x': 6, 'y': 14, 'type': 'socializer', 'gender': 'male'},
        {'x': 4, 'y': 3, 'type': 'smoker', 'gender': 'male'},
    ]

    visualizer.draw_agents(test_agents)
    visualizer.show()


if __name__ == "__main__":
    # Create and test the visualization
    env = Environment()

    # Validate environment
    errors = env.validate()
    if errors:
        print("Environment validation errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("Environment validation passed!")
        create_test_visualization(env)