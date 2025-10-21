"""Agents module for nightclub simulation.

This module defines agents and their initialization according to Step 2 requirements.
Based on the simplified agent specification with 3 types: Dancer, Drinker, Wallflower.
"""

from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass, field
import numpy as np
from enum import Enum

from environment import Environment
import config


class Group:
    """Represents a social group of agents who move together.

    Attributes:
        id: Unique group identifier
        member_ids: Set of agent IDs in this group
    """
    def __init__(self, group_id: str, member_ids: Optional[Set[str]] = None):
        self.id = group_id
        self.member_ids = member_ids if member_ids else set()

    def add_member(self, agent_id: str) -> None:
        """Add an agent to the group."""
        self.member_ids.add(agent_id)

    def remove_member(self, agent_id: str) -> None:
        """Remove an agent from the group."""
        self.member_ids.discard(agent_id)

    def get_center(self, agents: List['Agent']) -> Tuple[float, float]:
        """Calculate the center position of the group.

        Args:
            agents: List of all agents

        Returns:
            (x, y) center position
        """
        member_agents = [a for a in agents if a.id in self.member_ids]

        if not member_agents:
            return (0.0, 0.0)

        avg_x = sum(a.position[0] for a in member_agents) / len(member_agents)
        avg_y = sum(a.position[1] for a in member_agents) / len(member_agents)

        return (avg_x, avg_y)

    def size(self) -> int:
        """Get number of members in group."""
        return len(self.member_ids)


class AgentType(Enum):
    """Agent type enumeration based on specification."""
    DANCER = "dancer"
    DRINKER = "drinker"
    WALLFLOWER = "wallflower"


class Gender(Enum):
    """Gender enumeration."""
    MALE = "male"
    FEMALE = "female"


@dataclass
class Agent:
    """Represents an agent in the nightclub simulation.

    Attributes:
        id: Unique identifier for the agent
        position: Current (x, y) position
        gender: Agent's gender (male/female)
        smoker: Whether the agent smokes (label only, no effect yet)
        type: Current agent type (dancer, drinker, wallflower)
        payoff: Current reward value based on type and zone
        gaina_level: Level of "gaina" (0.0 to 1.0) - affects dancers' desire to be near DJ
        group_id: ID of the social group this agent belongs to (None if solo)
        has_reached_preferred_zone: Whether agent has reached their preferred zone at least once
    """
    id: str
    position: Tuple[float, float]
    gender: Gender
    smoker: bool
    type: AgentType
    payoff: float = 0.0
    gaina_level: float = 0.0
    group_id: Optional[str] = None
    has_reached_preferred_zone: bool = False

    def get_position(self) -> Tuple[float, float]:
        """Get current position."""
        return self.position

    def set_position(self, x: float, y: float) -> None:
        """Set new position."""
        self.position = (x, y)

    def calculate_payoff(self, environment: Environment) -> float:
        """Calculate payoff based on current position and type.

        Args:
            environment: The nightclub environment

        Returns:
            Payoff value for current position
        """
        x, y = self.position
        current_zone = environment.get_zone_by_point(x, y)

        if current_zone is None:
            return 0.0  # No payoff if not in any zone

        zone_role = current_zone.role

        # Payoff logic based on agent type and zone
        if self.type == AgentType.DANCER:
            if zone_role == 'dance':
                return 10.0  # High payoff on dance floor
            elif zone_role == 'dj':
                return 8.0   # Good payoff near DJ booth
            else:
                return 2.0   # Low payoff elsewhere

        elif self.type == AgentType.DRINKER:
            if zone_role == 'bar':
                return 10.0  # High payoff at bar
            elif zone_role == 'dance':
                return 6.0   # Moderate payoff on dance floor
            else:
                return 1.0   # Low payoff elsewhere

        elif self.type == AgentType.WALLFLOWER:
            # Wallflowers prefer edges and quieter areas
            if zone_role in ['smoking', 'bathroom']:
                return 8.0   # Good payoff in quieter areas
            elif zone_role == 'dance':
                # Check if at edge of dance floor (simplified)
                center_x, center_y = current_zone.get_center()
                distance_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                if distance_from_center > 3.0:  # Near edge
                    return 7.0
                else:
                    return 2.0  # Don't like center of dance floor
            else:
                return 4.0   # Moderate payoff elsewhere

        return 0.0

    def update_payoff(self, environment: Environment) -> None:
        """Update the agent's payoff based on current position."""
        self.payoff = self.calculate_payoff(environment)


class AgentInitializer:
    """Class for initializing agents in the simulation."""

    def __init__(self, environment: Environment, random_seed: Optional[int] = None):
        """Initialize the agent system.

        Args:
            environment: The nightclub environment
            random_seed: Random seed for reproducibility
        """
        self.environment = environment
        if random_seed is not None:
            np.random.seed(random_seed)

    def create_crowded_population(self, total_agents: int = 300,
                                  dancer_proportion: float = None,
                                  drinker_proportion: float = None,
                                  wallflower_proportion: float = None) -> Tuple[List[Agent], Dict[str, Group]]:
        """Create a large population of agents for a crowded simulation.

        Args:
            total_agents: Total number of agents to create (default: 300 for crowded)
            dancer_proportion: Proportion of dancers (defaults to config)
            drinker_proportion: Proportion of drinkers (defaults to config)
            wallflower_proportion: Proportion of wallflowers (defaults to config)

        Returns:
            List of initialized agents
        """
        import config

        agents = []

        # Use config values if not provided
        if dancer_proportion is None:
            dancer_proportion = config.DANCER_PROPORTION
        if drinker_proportion is None:
            drinker_proportion = config.DRINKER_PROPORTION
        if wallflower_proportion is None:
            wallflower_proportion = config.WALLFLOWER_PROPORTION

        # Define type ratios for a crowded nightclub
        type_ratios = {
            AgentType.DANCER: dancer_proportion,
            AgentType.DRINKER: drinker_proportion,
            AgentType.WALLFLOWER: wallflower_proportion
        }

        # Gender ratio (roughly 50-50 with slight female majority)
        gender_ratio_female = 0.52

        # Smoker probability (use config value)
        smoker_probability = config.SMOKER_PROBABILITY

        # Calculate number of agents per type
        type_counts = {}
        remaining_agents = total_agents

        for i, (agent_type, ratio) in enumerate(type_ratios.items()):
            if i == len(type_ratios) - 1:
                # Assign remaining agents to last type
                type_counts[agent_type] = remaining_agents
            else:
                count = int(total_agents * ratio)
                type_counts[agent_type] = count
                remaining_agents -= count

        # Create agents for each type
        agent_id = 0
        for agent_type, count in type_counts.items():
            for _ in range(count):
                # Assign gender
                gender = Gender.FEMALE if np.random.random() < gender_ratio_female else Gender.MALE

                # Assign smoker status
                is_smoker = np.random.random() < smoker_probability

                # Assign gaina level (random between 0.0 and 1.0)
                gaina = np.random.random()

                # Create agent
                agent = Agent(
                    id=f"agent_{agent_id:03d}",
                    position=(0.0, 0.0),  # Will be set by placement
                    gender=gender,
                    smoker=is_smoker,
                    type=agent_type,
                    gaina_level=gaina
                )

                # Place agent in appropriate zone
                self._place_agent_by_type(agent)

                # Calculate initial payoff
                agent.update_payoff(self.environment)

                agents.append(agent)
                agent_id += 1

        # Assign agents to groups
        groups = self._create_groups(agents)

        return agents, groups

    def _place_agent_by_type(self, agent: Agent) -> None:
        """Place an agent in a zone appropriate for their type.

        Args:
            agent: Agent to place
        """
        placement_zones = {
            AgentType.DANCER: ["dance_main", "dj_booth"],
            AgentType.DRINKER: ["bar_main", "dance_main"],
            AgentType.WALLFLOWER: ["smoking_area", "bathroom", "dance_main"]
        }

        # Get possible zones for this agent type
        possible_zones = placement_zones[agent.type]

        # Try zones in order of preference
        for zone_id in possible_zones:
            try:
                if zone_id in self.environment.zones:
                    position = self.environment.get_random_position_in_zone(zone_id)
                    agent.set_position(position[0], position[1])
                    return
            except (ValueError, KeyError):
                continue

        # Fallback to dance floor if all else fails
        try:
            position = self.environment.get_random_position_in_zone("dance_main")
            agent.set_position(position[0], position[1])
        except:
            # Last resort: center of environment
            agent.set_position(self.environment.width / 2, self.environment.height / 2)

    def _create_groups(self, agents: List[Agent]) -> Dict[str, Group]:
        """Assign agents to social groups.

        Args:
            agents: List of all agents

        Returns:
            Dictionary mapping group_id to Group objects
        """
        import random

        groups = {}

        # Calculate number of agents to put in groups
        num_grouped = int(len(agents) * config.GROUP_PROPORTION)
        num_solo = len(agents) - num_grouped

        # Shuffle agents
        shuffled = agents.copy()
        random.shuffle(shuffled)

        # Solo agents (first num_solo agents)
        for i in range(num_solo):
            shuffled[i].group_id = None

        # Group agents (remaining agents)
        grouped_agents = shuffled[num_solo:]
        group_id = 0

        while grouped_agents:
            # Random group size between MIN and MAX
            group_size = random.randint(config.MIN_GROUP_SIZE, config.MAX_GROUP_SIZE)
            group_size = min(group_size, len(grouped_agents))  # Don't exceed remaining

            # Create group
            group = Group(group_id=f"group_{group_id}")

            # Assign agents to this group
            for _ in range(group_size):
                if not grouped_agents:
                    break
                agent = grouped_agents.pop(0)
                agent.group_id = group.id
                group.add_member(agent.id)

            groups[group.id] = group
            group_id += 1

        print(f"Created {len(groups)} groups with {num_grouped} total members, {num_solo} solo agents")

        return groups

    def create_balanced_population(self, total_agents: int = 150) -> Tuple[List[Agent], Dict[str, Group]]:
        """Create a balanced population for testing.

        Args:
            total_agents: Total number of agents to create

        Returns:
            List of initialized agents
        """
        agents = []

        # Equal distribution for testing
        agents_per_type = total_agents // 3
        remaining = total_agents % 3

        agent_id = 0
        for i, agent_type in enumerate(AgentType):
            # Add extra agents to first types if there's a remainder
            count = agents_per_type + (1 if i < remaining else 0)

            for _ in range(count):
                gender = Gender.FEMALE if np.random.random() < 0.5 else Gender.MALE
                is_smoker = np.random.random() < 0.2

                agent = Agent(
                    id=f"agent_{agent_id:03d}",
                    position=(0.0, 0.0),
                    gender=gender,
                    smoker=is_smoker,
                    type=agent_type
                )

                self._place_agent_by_type(agent)
                agent.update_payoff(self.environment)
                agents.append(agent)
                agent_id += 1

        # Assign agents to groups
        groups = self._create_groups(agents)

        return agents, groups

    def validate_agent_placement(self, agents: List[Agent]) -> List[str]:
        """Validate that all agents are placed in valid zones.

        Args:
            agents: List of agents to validate

        Returns:
            List of validation errors
        """
        errors = []

        for agent in agents:
            x, y = agent.get_position()

            # Check if position is within environment bounds
            if (x < 0 or x > self.environment.width or
                y < 0 or y > self.environment.height):
                errors.append(f"Agent {agent.id} is outside environment bounds: ({x:.2f}, {y:.2f})")
                continue

            # Check if position is in a valid zone
            zone = self.environment.get_zone_by_point(x, y)
            if zone is None:
                errors.append(f"Agent {agent.id} is not in any zone: ({x:.2f}, {y:.2f})")

        return errors

    def get_agent_statistics(self, agents: List[Agent]) -> Dict:
        """Get statistics about the agent population.

        Args:
            agents: List of agents

        Returns:
            Dictionary with population statistics
        """
        stats = {
            'total_agents': len(agents),
            'by_type': {},
            'by_gender': {},
            'smokers': 0,
            'by_zone': {},
            'average_payoff': 0.0,
            'total_payoff': 0.0
        }

        # Count by type
        for agent_type in AgentType:
            stats['by_type'][agent_type.value] = sum(1 for a in agents if a.type == agent_type)

        # Count by gender
        for gender in Gender:
            stats['by_gender'][gender.value] = sum(1 for a in agents if a.gender == gender)

        # Count smokers
        stats['smokers'] = sum(1 for a in agents if a.smoker)

        # Count by zone and calculate payoff stats
        total_payoff = 0.0
        for agent in agents:
            x, y = agent.get_position()
            zone = self.environment.get_zone_by_point(x, y)
            if zone:
                zone_name = zone.id
                stats['by_zone'][zone_name] = stats['by_zone'].get(zone_name, 0) + 1

            total_payoff += agent.payoff

        stats['total_payoff'] = total_payoff
        stats['average_payoff'] = total_payoff / len(agents) if agents else 0.0

        return stats