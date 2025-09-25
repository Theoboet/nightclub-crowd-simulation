"""Behavior module for nightclub simulation.

This module implements Step 3: Agent Behavior (Individual)
- Type switching based on payoff
- Movement toward higher payoff zones
- Stochastic behavior changes
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
import random

from environment import Environment
from agents import Agent, AgentType
import config


class AgentBehavior:
    """Class managing individual agent behavior and decision making."""

    def __init__(self, environment: Environment,
                 type_switch_probability: float = 0.01,
                 movement_speed: float = 2.0):
        """Initialize behavior system.

        Args:
            environment: The nightclub environment
            type_switch_probability: Probability of type switching per time step
            movement_speed: Movement speed in meters per time step
        """
        self.environment = environment
        self.type_switch_probability = type_switch_probability
        self.movement_speed = movement_speed

    def update_agent_behavior(self, agent: Agent, time_step: float) -> None:
        """Update a single agent's behavior for one time step.

        Args:
            agent: Agent to update
            time_step: Current time step
        """
        # Update payoff based on current position
        agent.update_payoff(self.environment)

        # Check for type switching
        if self._should_switch_type(agent):
            self._switch_agent_type(agent)

        # Move toward preferred zone
        self._move_agent(agent, time_step)

        # Update payoff again after movement
        agent.update_payoff(self.environment)

    def _should_switch_type(self, agent: Agent) -> bool:
        """Determine if agent should switch type based on payoff and probability.

        Args:
            agent: Agent to check

        Returns:
            True if agent should switch type
        """
        # Base switching probability
        if random.random() > self.type_switch_probability:
            return False

        # Additional logic: switch if payoff is very low
        if agent.payoff < 3.0:
            # Higher chance to switch if unhappy
            return random.random() < 0.1  # 10% chance when unhappy

        return True

    def _switch_agent_type(self, agent: Agent) -> None:
        """Switch agent to a different type.

        Args:
            agent: Agent to switch
        """
        # Get all possible types except current
        available_types = [t for t in AgentType if t != agent.type]

        # Choose new type randomly
        new_type = random.choice(available_types)

        # Special logic: if agent is in a specific zone, prefer matching type
        x, y = agent.get_position()
        current_zone = self.environment.get_zone_by_point(x, y)

        if current_zone:
            if current_zone.role == 'dance' and AgentType.DANCER in available_types:
                new_type = AgentType.DANCER
            elif current_zone.role == 'bar' and AgentType.DRINKER in available_types:
                new_type = AgentType.DRINKER
            elif current_zone.role in ['smoking', 'bathroom'] and AgentType.WALLFLOWER in available_types:
                new_type = AgentType.WALLFLOWER

        agent.type = new_type

        # Immediately update payoff and start moving toward new preferred zone
        agent.update_payoff(self.environment)
        self._move_agent(agent, 0.1)  # Give immediate movement toward new target

    def _move_agent(self, agent: Agent, time_step: float) -> None:
        """Move agent toward their preferred zone.

        Args:
            agent: Agent to move
            time_step: Time step for movement calculation
        """
        # Get preferred zone for current type
        target_zone_id = self._get_preferred_zone(agent.type)

        if target_zone_id not in self.environment.zones:
            return

        target_zone = self.environment.zones[target_zone_id]
        target_center = target_zone.get_center()

        # Current position
        current_x, current_y = agent.get_position()

        # Calculate direction to target
        dx = target_center[0] - current_x
        dy = target_center[1] - current_y
        distance = np.sqrt(dx**2 + dy**2)

        # If already very close, don't move
        if distance < 1.0:
            return

        # Normalize direction and apply movement speed
        if distance > 0:
            dx = (dx / distance) * self.movement_speed * time_step
            dy = (dy / distance) * self.movement_speed * time_step

            # Calculate new position
            new_x = current_x + dx
            new_y = current_y + dy

            # Check if new position is valid (within bounds)
            if (0 <= new_x <= self.environment.width and
                0 <= new_y <= self.environment.height):

                # Check if new position is in a valid zone
                new_zone = self.environment.get_zone_by_point(new_x, new_y)
                if new_zone is not None:
                    agent.set_position(new_x, new_y)
                else:
                    # Try to move along valid path - simplified approach
                    self._move_along_valid_path(agent, target_center, time_step)

    def _move_along_valid_path(self, agent: Agent, target: Tuple[float, float], time_step: float) -> None:
        """Move agent along a valid path when direct movement fails.

        Args:
            agent: Agent to move
            target: Target position
            time_step: Time step
        """
        current_x, current_y = agent.get_position()

        # Try smaller steps in different directions
        directions = [
            (1, 0), (-1, 0), (0, 1), (0, -1),  # Cardinal directions
            (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)  # Diagonal
        ]

        step_size = self.movement_speed * time_step * 0.5  # Smaller steps

        for dx, dy in directions:
            new_x = current_x + dx * step_size
            new_y = current_y + dy * step_size

            # Check bounds
            if (0 <= new_x <= self.environment.width and
                0 <= new_y <= self.environment.height):

                # Check if position is valid
                zone = self.environment.get_zone_by_point(new_x, new_y)
                if zone is not None:
                    agent.set_position(new_x, new_y)
                    break

    def _get_preferred_zone(self, agent_type: AgentType) -> str:
        """Get preferred zone for agent type.

        Args:
            agent_type: Type of agent

        Returns:
            Zone ID of preferred zone
        """
        preferences = {
            AgentType.DANCER: "dance_main",
            AgentType.DRINKER: "bar_main",
            AgentType.WALLFLOWER: "smoking_area"
        }
        return preferences.get(agent_type, "dance_main")

    def find_best_payoff_zone(self, agent: Agent) -> Optional[str]:
        """Find the zone that would give the agent the highest payoff.

        Args:
            agent: Agent to analyze

        Returns:
            Zone ID with highest payoff, or None
        """
        best_zone = None
        best_payoff = -1.0

        for zone_id, zone in self.environment.zones.items():
            # Temporarily calculate payoff if agent were in this zone
            center = zone.get_center()

            # Save current position
            original_pos = agent.get_position()

            # Temporarily move to zone center
            agent.set_position(center[0], center[1])

            # Calculate potential payoff
            potential_payoff = agent.calculate_payoff(self.environment)

            # Restore original position
            agent.set_position(original_pos[0], original_pos[1])

            if potential_payoff > best_payoff:
                best_payoff = potential_payoff
                best_zone = zone_id

        return best_zone

    def get_behavior_statistics(self, agents: List[Agent]) -> Dict:
        """Get statistics about agent behavior.

        Args:
            agents: List of agents

        Returns:
            Dictionary with behavior statistics
        """
        stats = {
            'total_agents': len(agents),
            'average_payoff': 0.0,
            'payoff_by_type': {},
            'unhappy_agents': 0,
            'agents_by_preferred_zone': {}
        }

        if not agents:
            return stats

        # Calculate payoff statistics
        total_payoff = sum(agent.payoff for agent in agents)
        stats['average_payoff'] = total_payoff / len(agents)

        # Payoff by type
        type_payoffs = {}
        type_counts = {}

        for agent in agents:
            agent_type = agent.type.value
            if agent_type not in type_payoffs:
                type_payoffs[agent_type] = 0.0
                type_counts[agent_type] = 0

            type_payoffs[agent_type] += agent.payoff
            type_counts[agent_type] += 1

            # Count unhappy agents (low payoff)
            if agent.payoff < 5.0:
                stats['unhappy_agents'] += 1

        for agent_type in type_payoffs:
            if type_counts[agent_type] > 0:
                stats['payoff_by_type'][agent_type] = type_payoffs[agent_type] / type_counts[agent_type]

        # Agents by preferred zone
        for agent in agents:
            preferred = self._get_preferred_zone(agent.type)
            stats['agents_by_preferred_zone'][preferred] = stats['agents_by_preferred_zone'].get(preferred, 0) + 1

        return stats