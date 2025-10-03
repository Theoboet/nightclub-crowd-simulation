"""Force-based behavior module for nightclub simulation.

This module implements Approach 1: Force-Based Movement
- Movement as sum of vectors (goal, repulsion, momentum)
- Physics-like dynamics instead of payoff maximization
- Agents drift smoothly and avoid collisions
"""

from typing import List, Dict, Tuple, Optional
import numpy as np
import random
import math

from environment import Environment
from agents import Agent, AgentType
import config


class ForceBehavior:
    """Class managing force-based agent behavior and movement."""

    def __init__(self, environment: Environment,
                 type_switch_probability: float = 0.01,
                 max_speed: float = 2.0,
                 k_g: float = 1.0,      # Goal force strength
                 k_dj: float = 1.5,     # DJ attraction strength
                 eta: float = 5.0,      # Repulsion force strength
                 eta_wall: float = 3.0, # Wall repulsion force strength
                 beta: float = 0.7,     # Momentum coefficient
                 d_safe: float = 1.5,   # Safe distance for repulsion
                 d_wall: float = 2.0,   # Wall distance for repulsion
                 p: float = 2.0,        # Repulsion power
                 w_g: float = 0.6,      # Goal weight
                 w_r: float = 0.3,      # Repulsion weight
                 w_m: float = 0.1):     # Momentum weight
        """Initialize force-based behavior system.

        Args:
            environment: The nightclub environment
            type_switch_probability: Probability of type switching per time step
            max_speed: Maximum agent speed
            k_g: Goal vector strength coefficient
            k_dj: DJ attraction strength coefficient
            eta: Repulsion force strength from other agents
            eta_wall: Repulsion force strength from walls
            beta: Momentum coefficient (velocity persistence)
            d_safe: Safe distance threshold for agent repulsion
            d_wall: Safe distance threshold for wall repulsion
            p: Power for repulsion force calculation
            w_g: Weight for goal component
            w_r: Weight for repulsion component
            w_m: Weight for momentum component
        """
        self.environment = environment
        self.type_switch_probability = type_switch_probability
        self.max_speed = max_speed

        # Force parameters
        self.k_g = k_g
        self.k_dj = k_dj
        self.eta = eta
        self.eta_wall = eta_wall
        self.beta = beta
        self.d_safe = d_safe
        self.d_wall = d_wall
        self.p = p

        # Weights
        self.w_g = w_g
        self.w_r = w_r
        self.w_m = w_m

        # Store agent velocities
        self.agent_velocities = {}

    def update_agent_behavior(self, agent: Agent, time_step: float, all_agents: List[Agent]) -> None:
        """Update a single agent's behavior using force-based movement.

        Args:
            agent: Agent to update
            time_step: Current time step
            all_agents: List of all agents for neighbor calculation
        """
        # Update payoff for display purposes
        agent.update_payoff(self.environment)

        # Check for type switching
        if self._should_switch_type(agent):
            self._switch_agent_type(agent)

        # Apply force-based movement
        self._move_agent_force_based(agent, time_step, all_agents)

    def _should_switch_type(self, agent: Agent) -> bool:
        """Determine if agent should switch type based on probability.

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
        # Update payoff immediately after type change
        agent.update_payoff(self.environment)

    def _move_agent_force_based(self, agent: Agent, time_step: float, all_agents: List[Agent]) -> None:
        """Move agent using force-based approach.

        Args:
            agent: Agent to move
            time_step: Time step for movement calculation
            all_agents: All agents for neighbor detection
        """
        # Get current position and velocity
        x, y = agent.get_position()
        agent_id = agent.id

        # Get previous velocity (default to zero if first time)
        v_prev = self.agent_velocities.get(agent_id, np.array([0.0, 0.0]))

        # Step 1: Compute goal vector
        v_goal = self._compute_goal_vector(agent)

        # Step 2: Compute DJ attraction vector (for dancers with high gaina)
        v_dj = self._compute_dj_attraction(agent)

        # Step 3: Compute repulsion vector from other agents
        v_rep = self._compute_repulsion_vector(agent, all_agents)

        # Step 4: Compute wall repulsion vector
        v_wall = self._compute_wall_repulsion(agent)

        # Step 5: Compute momentum vector
        v_mom = self.beta * v_prev

        # Step 6: Combine forces (DJ attraction added to goal, wall repulsion added to regular repulsion)
        v_combined = (self.w_g * (v_goal + v_dj) +
                     self.w_r * (v_rep + v_wall) +
                     self.w_m * v_mom)

        # Step 5: Clamp to max speed
        v_new = self._clamp_to_max_speed(v_combined)

        # Step 6: Update position
        new_x = x + v_new[0] * time_step
        new_y = y + v_new[1] * time_step

        # Boundary check
        if (0 <= new_x <= self.environment.width and
            0 <= new_y <= self.environment.height):

            # Check if new position is in valid zone
            new_zone = self.environment.get_zone_by_point(new_x, new_y)
            if new_zone is not None:
                agent.set_position(new_x, new_y)
                self.agent_velocities[agent_id] = v_new
            else:
                # Try smaller step if direct movement fails
                self._try_smaller_step(agent, v_new, time_step)
        else:
            # Handle boundary collision with reflection
            self._handle_boundary_collision(agent, v_new, time_step)

    def _compute_goal_vector(self, agent: Agent) -> np.ndarray:
        """Compute goal force vector toward preferred zone.

        Args:
            agent: Agent to compute goal for

        Returns:
            Goal vector as numpy array
        """
        # Get current position
        x, y = agent.get_position()

        # Get target zone for agent type
        target_zone_id = self._get_preferred_zone(agent.type)

        if target_zone_id not in self.environment.zones:
            return np.array([0.0, 0.0])

        target_zone = self.environment.zones[target_zone_id]

        # Check if agent is already in their preferred zone
        current_zone = self.environment.get_zone_by_point(x, y)
        if current_zone and current_zone.id == target_zone_id:
            # Agent is already in desired zone - no goal force needed
            return np.array([0.0, 0.0])

        # Agent is not in preferred zone - guide them to zone center
        target_center = target_zone.get_center()

        # Direction to target
        dx = target_center[0] - x
        dy = target_center[1] - y
        distance = np.sqrt(dx**2 + dy**2)

        if distance < 0.1:  # Very close to target
            return np.array([0.0, 0.0])

        # Normalize and apply goal strength
        goal_hat = np.array([dx / distance, dy / distance])
        return self.k_g * goal_hat

    def _compute_dj_attraction(self, agent: Agent) -> np.ndarray:
        """Compute DJ attraction force for dancers based on gaina level.

        Args:
            agent: Agent to compute DJ attraction for

        Returns:
            DJ attraction vector as numpy array
        """
        # Only dancers are attracted to DJ
        if agent.type != AgentType.DANCER:
            return np.array([0.0, 0.0])

        # Get current position
        x, y = agent.get_position()

        # Check if agent is in dance floor
        current_zone = self.environment.get_zone_by_point(x, y)
        if not current_zone or current_zone.role != 'dance':
            return np.array([0.0, 0.0])

        # Get DJ booth location
        if 'dj_booth' not in self.environment.zones:
            return np.array([0.0, 0.0])

        dj_zone = self.environment.zones['dj_booth']
        dj_center = dj_zone.get_center()

        # Target point: front edge of dance floor near DJ
        # DJ is at bottom (y=5-8), so target y should be around 8-9
        target_x = dj_center[0]  # Center x of DJ booth
        target_y = 9.0  # Just in front of DJ booth

        # Direction to target
        dx = target_x - x
        dy = target_y - y
        distance = np.sqrt(dx**2 + dy**2)

        if distance < 0.5:  # Very close to target
            return np.array([0.0, 0.0])

        # Normalize direction
        direction = np.array([dx / distance, dy / distance])

        # Scale by gaina level (0.0 = no attraction, 1.0 = max attraction)
        attraction_strength = self.k_dj * agent.gaina_level

        return attraction_strength * direction

    def _compute_repulsion_vector(self, agent: Agent, all_agents: List[Agent]) -> np.ndarray:
        """Compute repulsion force from nearby agents.

        Args:
            agent: Agent to compute repulsion for
            all_agents: All agents in simulation

        Returns:
            Repulsion vector as numpy array
        """
        x, y = agent.get_position()

        # Find nearest neighbor
        min_distance = float('inf')
        nearest_direction = np.array([0.0, 0.0])

        for other_agent in all_agents:
            if other_agent.id == agent.id:
                continue

            ox, oy = other_agent.get_position()
            dx = x - ox
            dy = y - oy
            distance = np.sqrt(dx**2 + dy**2)

            if distance < min_distance and distance > 0:
                min_distance = distance
                nearest_direction = np.array([dx / distance, dy / distance])

        # Apply repulsion if too close
        if min_distance < self.d_safe:
            repulsion_magnitude = self.eta * ((self.d_safe - min_distance) ** self.p)
            return repulsion_magnitude * nearest_direction
        else:
            return np.array([0.0, 0.0])

    def _compute_wall_repulsion(self, agent: Agent) -> np.ndarray:
        """Compute repulsion force from outer walls of the nightclub.

        Args:
            agent: Agent to compute wall repulsion for

        Returns:
            Wall repulsion vector as numpy array
        """
        x, y = agent.get_position()

        # Calculate distance to each outer wall
        dist_left = x - 0
        dist_right = self.environment.width - x
        dist_bottom = y - 0
        dist_top = self.environment.height - y

        # Initialize repulsion vector
        v_wall = np.array([0.0, 0.0])

        # Left wall repulsion (push right)
        if dist_left < self.d_wall:
            magnitude = self.eta_wall * ((self.d_wall - dist_left) ** self.p)
            v_wall[0] += magnitude

        # Right wall repulsion (push left)
        if dist_right < self.d_wall:
            magnitude = self.eta_wall * ((self.d_wall - dist_right) ** self.p)
            v_wall[0] -= magnitude

        # Bottom wall repulsion (push up)
        if dist_bottom < self.d_wall:
            magnitude = self.eta_wall * ((self.d_wall - dist_bottom) ** self.p)
            v_wall[1] += magnitude

        # Top wall repulsion (push down)
        if dist_top < self.d_wall:
            magnitude = self.eta_wall * ((self.d_wall - dist_top) ** self.p)
            v_wall[1] -= magnitude

        return v_wall

    def _clamp_to_max_speed(self, velocity: np.ndarray) -> np.ndarray:
        """Clamp velocity to maximum speed.

        Args:
            velocity: Input velocity vector

        Returns:
            Clamped velocity vector
        """
        speed = np.linalg.norm(velocity)
        if speed > self.max_speed:
            return velocity * (self.max_speed / speed)
        return velocity

    def _try_smaller_step(self, agent: Agent, velocity: np.ndarray, time_step: float) -> None:
        """Try smaller step if full movement fails.

        Args:
            agent: Agent to move
            velocity: Desired velocity
            time_step: Time step
        """
        x, y = agent.get_position()

        # Try with reduced velocity
        for scale in [0.5, 0.25, 0.1]:
            scaled_v = velocity * scale
            new_x = x + scaled_v[0] * time_step
            new_y = y + scaled_v[1] * time_step

            if (0 <= new_x <= self.environment.width and
                0 <= new_y <= self.environment.height):

                zone = self.environment.get_zone_by_point(new_x, new_y)
                if zone is not None:
                    agent.set_position(new_x, new_y)
                    self.agent_velocities[agent.id] = scaled_v
                    return

        # If all attempts fail, keep current position and zero velocity
        self.agent_velocities[agent.id] = np.array([0.0, 0.0])

    def _handle_boundary_collision(self, agent: Agent, velocity: np.ndarray, time_step: float) -> None:
        """Handle collision with environment boundaries.

        Args:
            agent: Agent hitting boundary
            velocity: Current velocity
            time_step: Time step
        """
        x, y = agent.get_position()

        # Reflect velocity at boundaries
        v_new = velocity.copy()

        # Check which boundary would be hit
        new_x = x + velocity[0] * time_step
        new_y = y + velocity[1] * time_step

        if new_x < 0 or new_x > self.environment.width:
            v_new[0] = -v_new[0]  # Reflect x-component

        if new_y < 0 or new_y > self.environment.height:
            v_new[1] = -v_new[1]  # Reflect y-component

        # Apply damping to reflected velocity
        v_new *= 0.5

        # Try to move with reflected velocity
        self._try_smaller_step(agent, v_new, time_step)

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
            'agents_by_preferred_zone': {},
            'average_speed': 0.0,
            'agents_with_repulsion': 0
        }

        if not agents:
            return stats

        # Calculate payoff statistics
        total_payoff = sum(agent.payoff for agent in agents)
        stats['average_payoff'] = total_payoff / len(agents)

        # Calculate speed statistics
        total_speed = 0.0
        agents_with_repulsion = 0

        for agent in agents:
            agent_id = agent.id
            if agent_id in self.agent_velocities:
                speed = np.linalg.norm(self.agent_velocities[agent_id])
                total_speed += speed

                # Check if agent has repulsion (by checking nearby agents)
                x, y = agent.get_position()
                has_close_neighbor = False
                for other_agent in agents:
                    if other_agent.id != agent.id:
                        ox, oy = other_agent.get_position()
                        distance = np.sqrt((x-ox)**2 + (y-oy)**2)
                        if distance < self.d_safe:
                            has_close_neighbor = True
                            break

                if has_close_neighbor:
                    agents_with_repulsion += 1

        stats['average_speed'] = total_speed / len(agents)
        stats['agents_with_repulsion'] = agents_with_repulsion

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