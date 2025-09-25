"""Density-based behavior module for nightclub simulation.

This module implements Part 2: Density-Based Payoff System
- Local density computation with search radius
- Density-aware payoffs to encourage spreading
- Payoff-based movement decisions
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
import random
import math

from environment import Environment
from agents import Agent, AgentType
import config


class DensityBehavior:
    """Enhanced behavior system with density-based payoffs."""

    def __init__(self, environment: Environment,
                 density_radius: float = 1.0,
                 density_penalty_factor: float = 0.005,
                 type_switch_probability: float = 0.001,
                 movement_speed: float = 3.0):
        """Initialize density-based behavior system.

        Args:
            environment: The nightclub environment
            density_radius: Radius for counting neighbors (meters)
            density_penalty_factor: Alpha value for density penalty
            type_switch_probability: Probability of type switching per time step
            movement_speed: Movement speed in meters per time step
        """
        self.environment = environment
        self.density_radius = density_radius
        self.density_penalty_factor = density_penalty_factor
        self.type_switch_probability = type_switch_probability
        self.movement_speed = movement_speed

    def compute_local_density(self, agent: Agent, all_agents: List[Agent]) -> float:
        """Compute local density around an agent.

        Args:
            agent: Agent to compute density for
            all_agents: List of all agents in simulation

        Returns:
            Local density value (neighbors per unit area)
        """
        agent_x, agent_y = agent.get_position()
        neighbor_count = 0

        # Count neighbors within radius
        for other_agent in all_agents:
            if other_agent.id == agent.id:
                continue

            other_x, other_y = other_agent.get_position()
            distance = math.sqrt((agent_x - other_x)**2 + (agent_y - other_y)**2)

            if distance < self.density_radius:
                neighbor_count += 1

        # Normalize by area (π * r²)
        area = math.pi * (self.density_radius ** 2)
        density = neighbor_count / area

        return density

    def compute_base_payoff(self, agent: Agent) -> float:
        """Compute base payoff for agent based on zone and type.

        Args:
            agent: Agent to compute payoff for

        Returns:
            Base payoff value before density penalty
        """
        x, y = agent.get_position()
        current_zone = self.environment.get_zone_by_point(x, y)

        if current_zone is None:
            return 0.0  # No payoff if not in any zone

        zone_role = current_zone.role

        # Base payoff logic from Part 2 specification
        if agent.type == AgentType.DANCER:
            if zone_role == 'dance':
                return 10.0  # Dancefloor
            else:
                return 0.0   # Other zones

        elif agent.type == AgentType.DRINKER:
            if zone_role == 'bar':
                return 10.0  # Bar
            else:
                return 0.0   # Other zones

        elif agent.type == AgentType.WALLFLOWER:
            # Wallflowers prefer edges and quieter areas
            if zone_role in ['smoking', 'bathroom']:
                return 10.0  # Edges/corridors
            elif zone_role == 'dance':
                # Check if at edge of dance floor
                center_x, center_y = current_zone.get_center()
                distance_from_center = math.sqrt((x - center_x)**2 + (y - center_y)**2)
                # If near edge of dance floor, good payoff
                if distance_from_center > 3.0:
                    return 10.0
                else:
                    return 0.0  # Not at edge
            else:
                return 0.0

        return 0.0

    def compute_payoff_with_density(self, agent: Agent, all_agents: List[Agent]) -> float:
        """Compute total payoff including quadratic density penalty.

        Args:
            agent: Agent to compute payoff for
            all_agents: List of all agents for density calculation

        Returns:
            Total payoff after density penalty
        """
        base_payoff = self.compute_base_payoff(agent)
        local_density = self.compute_local_density(agent, all_agents)

        # Apply QUADRATIC density penalty: payoff = base - α * density²
        # This keeps penalty low for moderate density but skyrockets when very crowded
        density_penalty = self.density_penalty_factor * (local_density ** 2)
        total_payoff = base_payoff - density_penalty

        return total_payoff

    def sample_movement_directions(self, num_directions: int = 8) -> List[Tuple[float, float]]:
        """Sample candidate movement directions.

        Args:
            num_directions: Number of directions to sample

        Returns:
            List of (dx, dy) unit vectors
        """
        directions = []

        # Sample evenly spaced angles around the circle
        for i in range(num_directions):
            angle = (2 * math.pi * i) / num_directions
            dx = math.cos(angle)
            dy = math.sin(angle)
            directions.append((dx, dy))

        return directions

    def evaluate_movement_direction(self, agent: Agent, direction: Tuple[float, float],
                                  all_agents: List[Agent], step_size: float) -> float:
        """Evaluate payoff for moving in a specific direction.

        Args:
            agent: Agent to evaluate movement for
            direction: (dx, dy) direction vector
            all_agents: All agents for density calculation
            step_size: Size of movement step

        Returns:
            Expected payoff at new position
        """
        current_x, current_y = agent.get_position()

        # Calculate new position
        dx, dy = direction
        new_x = current_x + dx * step_size
        new_y = current_y + dy * step_size

        # Check if new position is within bounds
        if (new_x < 0 or new_x > self.environment.width or
            new_y < 0 or new_y > self.environment.height):
            return -float('inf')  # Invalid position

        # Check if new position is in a valid zone
        new_zone = self.environment.get_zone_by_point(new_x, new_y)
        if new_zone is None:
            return -float('inf')  # Invalid zone

        # Temporarily move agent to evaluate payoff
        original_pos = agent.get_position()
        agent.set_position(new_x, new_y)

        # Calculate payoff at new position
        expected_payoff = self.compute_payoff_with_density(agent, all_agents)

        # Restore original position
        agent.set_position(original_pos[0], original_pos[1])

        return expected_payoff

    def update_agent_behavior(self, agent: Agent, all_agents: List[Agent], time_step: float) -> None:
        """Update a single agent's behavior using density-based payoffs.

        Args:
            agent: Agent to update
            all_agents: List of all agents for density calculation
            time_step: Current time step
        """
        # Update current payoff
        current_payoff = self.compute_payoff_with_density(agent, all_agents)
        agent.payoff = current_payoff

        # Check for type switching
        if self._should_switch_type(agent):
            self._switch_agent_type(agent)

        # Make movement decision based on payoff
        self._move_agent_by_payoff(agent, all_agents, time_step)

        # Update payoff again after movement
        agent.payoff = self.compute_payoff_with_density(agent, all_agents)

    def _should_switch_type(self, agent: Agent) -> bool:
        """Determine if agent should switch type.

        Args:
            agent: Agent to check

        Returns:
            True if agent should switch type
        """
        return random.random() < self.type_switch_probability

    def _switch_agent_type(self, agent: Agent) -> None:
        """Switch agent to a different type.

        Args:
            agent: Agent to switch
        """
        # Get all possible types except current
        available_types = [t for t in AgentType if t != agent.type]
        new_type = random.choice(available_types)
        agent.type = new_type

    def _move_agent_by_payoff(self, agent: Agent, all_agents: List[Agent], time_step: float) -> None:
        """Move agent based on payoff maximization.

        Args:
            agent: Agent to move
            all_agents: All agents for density calculation
            time_step: Time step for movement
        """
        # Sample movement directions
        directions = self.sample_movement_directions(num_directions=8)

        # Calculate movement step size
        step_size = self.movement_speed * time_step

        # Evaluate each direction
        best_payoff = -float('inf')
        best_direction = None

        # Also evaluate staying in place
        current_payoff = self.compute_payoff_with_density(agent, all_agents)
        best_payoff = current_payoff

        # Special case: if agent has very low payoff, be much more aggressive about moving
        if current_payoff <= 2.0:  # Increased threshold
            # Much lower threshold for movement when in wrong zone
            best_payoff = current_payoff - 5.0  # Very aggressive

        for direction in directions:
            expected_payoff = self.evaluate_movement_direction(agent, direction, all_agents, step_size)

            if expected_payoff > best_payoff:
                best_payoff = expected_payoff
                best_direction = direction

        # Move in best direction if it's better than staying
        if best_direction is not None:
            current_x, current_y = agent.get_position()
            dx, dy = best_direction

            new_x = current_x + dx * step_size
            new_y = current_y + dy * step_size

            # Final validation before moving
            if (0 <= new_x <= self.environment.width and
                0 <= new_y <= self.environment.height):

                new_zone = self.environment.get_zone_by_point(new_x, new_y)
                if new_zone is not None:
                    agent.set_position(new_x, new_y)
                else:
                    # Try smaller step if zone is invalid
                    small_step = step_size * 0.3
                    small_x = current_x + dx * small_step
                    small_y = current_y + dy * small_step

                    if (0 <= small_x <= self.environment.width and
                        0 <= small_y <= self.environment.height):
                        small_zone = self.environment.get_zone_by_point(small_x, small_y)
                        if small_zone is not None:
                            agent.set_position(small_x, small_y)

    def get_density_statistics(self, all_agents: List[Agent]) -> Dict:
        """Get statistics about density and payoffs.

        Args:
            all_agents: List of all agents

        Returns:
            Dictionary with density statistics
        """
        stats = {
            'total_agents': len(all_agents),
            'average_density': 0.0,
            'average_payoff': 0.0,
            'unhappy_agents': 0,
            'density_by_zone': {},
            'payoff_by_type': {}
        }

        if not all_agents:
            return stats

        # Calculate statistics
        total_density = 0.0
        total_payoff = 0.0
        type_payoffs = {}
        type_counts = {}

        for agent in all_agents:
            # Calculate density and payoff
            density = self.compute_local_density(agent, all_agents)
            payoff = self.compute_payoff_with_density(agent, all_agents)

            total_density += density
            total_payoff += payoff

            if payoff <= 0:
                stats['unhappy_agents'] += 1

            # Track by type
            agent_type = agent.type.value
            if agent_type not in type_payoffs:
                type_payoffs[agent_type] = 0.0
                type_counts[agent_type] = 0

            type_payoffs[agent_type] += payoff
            type_counts[agent_type] += 1

            # Track by zone
            x, y = agent.get_position()
            zone = self.environment.get_zone_by_point(x, y)
            if zone:
                zone_name = zone.id
                if zone_name not in stats['density_by_zone']:
                    stats['density_by_zone'][zone_name] = {'agents': 0, 'total_density': 0.0}

                stats['density_by_zone'][zone_name]['agents'] += 1
                stats['density_by_zone'][zone_name]['total_density'] += density

        # Calculate averages
        stats['average_density'] = total_density / len(all_agents)
        stats['average_payoff'] = total_payoff / len(all_agents)

        # Calculate average payoff by type
        for agent_type in type_payoffs:
            if type_counts[agent_type] > 0:
                stats['payoff_by_type'][agent_type] = type_payoffs[agent_type] / type_counts[agent_type]

        # Calculate average density by zone
        for zone_name in stats['density_by_zone']:
            zone_data = stats['density_by_zone'][zone_name]
            if zone_data['agents'] > 0:
                zone_data['average_density'] = zone_data['total_density'] / zone_data['agents']
            else:
                zone_data['average_density'] = 0.0

        return stats