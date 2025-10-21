# Simulation Improvements Based on Analysis Findings

## Summary of Key Findings

### Fluid Dynamics Analysis
1. **Compressible Flow** (mean divergence = -0.054 1/s)
   - Crowd is NOT incompressible like water
   - Agents cluster heavily in certain zones
   - 100% of occupied cells have dangerous density (≥4 people/m²)

2. **High Vorticity** (68.7 vortices/timestep average)
   - 42% of flow is rotational
   - Strong swirling patterns around DJ booth and bar

3. **Short Streamlines** (98.6% < 1m)
   - Agents reach equilibrium quickly and stop moving
   - Very efficient pathfinding to goals

4. **Extreme Density Clustering**
   - Mean density: 4.29 people/m²
   - Peak density: 12.5 people/m²
   - Almost all occupied space is overcrowded

### Thermodynamics Analysis
1. **Energy Minimization** (-9.2%)
   - System evolves toward stable equilibrium
   - Agents find preferred zones and settle

2. **Entropy Increase** (+5.4% spatial, +22.0% type mixing)
   - Consistent with 2nd Law
   - Agents spread out and mix over time

3. **Temperature Increase** (0 → 0.63)
   - System is driven/agitated, not cooling
   - Type switching creates "heat"

4. **Non-Thermal Equilibrium**
   - Boltzmann distribution rejected
   - Agents have goals, not random motion

---

## Proposed Improvements

### 1. **Dynamic Personal Space Based on Density**
**Problem**: Agents tolerate extreme densities (12.5 people/m²) without realism

**Finding**: 100% of occupied cells exceed safe density thresholds

**Solution**: Make repulsion force scale with local density
```python
# In force_behavior.py or agents.py
def compute_repulsion_force_density_aware(agent, nearby_agents):
    """Repulsion force that increases in crowded areas."""

    # Count nearby agents within radius
    nearby_count = len(nearby_agents)
    local_density = nearby_count / (np.pi * PERCEPTION_RADIUS**2)

    # Density-dependent repulsion strength
    # Normal: k=5.0, Crowded (>4 ppl/m²): k=10.0, Extreme (>8 ppl/m²): k=20.0
    if local_density > 8.0:
        k_repulsion = 20.0  # Strong discomfort
    elif local_density > 4.0:
        k_repulsion = 10.0  # Moderate discomfort
    else:
        k_repulsion = 5.0   # Normal

    # Compute repulsion with adaptive strength
    total_force = np.array([0.0, 0.0])
    for other in nearby_agents:
        direction = agent.position - other.position
        distance = np.linalg.norm(direction)

        if 0 < distance < agent.personal_space:
            force_magnitude = k_repulsion * (agent.personal_space - distance) / distance
            total_force += force_magnitude * direction

    return total_force
```

**Expected Impact**: Agents avoid extreme clustering, more realistic density distribution

---

### 2. **Vortex-Breaking Behavior**
**Problem**: 68.7 vortices per timestep - agents get stuck in circular flows

**Finding**: 42% of flow is rotational (high vorticity)

**Solution**: Add vortex detection and avoidance
```python
# In force_behavior.py
def detect_local_vortex(agent, velocity_history, window=5):
    """Check if agent is stuck in circular motion."""

    if len(velocity_history) < window:
        return False

    recent_velocities = velocity_history[-window:]

    # Calculate angular momentum (measure of rotation)
    angular_momentum = 0
    for i in range(len(recent_velocities)-1):
        v1 = recent_velocities[i]
        v2 = recent_velocities[i+1]
        # Cross product in 2D: v1.x * v2.y - v1.y * v2.x
        angular_momentum += v1[0] * v2[1] - v1[1] * v2[0]

    # If high angular momentum, agent is rotating
    if abs(angular_momentum) > VORTEX_THRESHOLD:
        return True

    return False

def apply_vortex_breaking_force(agent):
    """Add random perturbation to escape vortex."""

    # Small random force perpendicular to current velocity
    if np.linalg.norm(agent.velocity) > 0.1:
        perp_direction = np.array([-agent.velocity[1], agent.velocity[0]])
        perp_direction /= np.linalg.norm(perp_direction)

        # Random left or right
        sign = np.random.choice([-1, 1])
        force = sign * 2.0 * perp_direction

        return force

    return np.array([0.0, 0.0])
```

**Expected Impact**: Fewer agents stuck in circular patterns, smoother flow to destinations

---

### 3. **Temperature-Driven Type Switching**
**Problem**: Type switching is random, doesn't reflect crowd "temperature" (activity level)

**Finding**: Temperature increases over time (system gets more agitated)

**Solution**: Make type switching probability dependent on local temperature
```python
# In agents.py or config.py
def compute_type_switch_probability(local_temperature, base_prob=0.0025):
    """Higher temperature -> more likely to switch (more agitation)."""

    # Temperature ranges from ~0 to ~1 in our simulation
    # At T=0 (calm): use base probability
    # At T=1 (agitated): double the probability

    temperature_factor = 1.0 + local_temperature
    adjusted_prob = base_prob * temperature_factor

    return min(adjusted_prob, 0.01)  # Cap at 1%

# In simulation step
def update_agent_type(agent, local_kinetic_energy):
    """Update agent type based on local activity level."""

    # Local temperature = average KE of nearby agents
    local_temp = local_kinetic_energy / NUM_NEARBY_AGENTS

    switch_prob = compute_type_switch_probability(local_temp)

    if np.random.random() < switch_prob:
        # Switch type logic
        pass
```

**Expected Impact**: More realistic behavioral changes - agents change goals when environment is chaotic

---

### 4. **Entropy-Based Zone Saturation**
**Problem**: Agents keep trying to enter already-crowded zones

**Finding**: Entropy increases as agents spread out, but density is still extreme in popular zones

**Solution**: Make zone attractiveness decrease with occupancy
```python
# In environment.py or agents.py
def compute_zone_attractiveness(zone, agent_type, current_occupancy, max_capacity):
    """Reduce attractiveness of saturated zones."""

    # Base payoff
    base_payoff = zone.get_payoff(agent_type)

    # Saturation penalty
    occupancy_ratio = current_occupancy / max_capacity

    if occupancy_ratio > 1.0:
        # Overcrowded: severe penalty
        saturation_penalty = 5.0 * (occupancy_ratio - 1.0)
    elif occupancy_ratio > 0.8:
        # Nearly full: moderate penalty
        saturation_penalty = 2.0 * (occupancy_ratio - 0.8)
    else:
        # Normal: no penalty
        saturation_penalty = 0

    adjusted_payoff = max(0, base_payoff - saturation_penalty)

    return adjusted_payoff

# When computing goal selection
def select_best_zone(agent, zones, zone_occupancy):
    """Select zone considering both preference and crowding."""

    best_zone = None
    best_score = -float('inf')

    for zone in zones:
        attractiveness = compute_zone_attractiveness(
            zone,
            agent.type,
            zone_occupancy[zone.id],
            zone.max_capacity
        )

        if attractiveness > best_score:
            best_score = attractiveness
            best_zone = zone

    return best_zone
```

**Expected Impact**: More even distribution across zones, reduced peak densities

---

### 5. **Energy-Dissipation Friction**
**Problem**: Agents maintain constant energy in equilibrium - no realistic energy loss

**Finding**: Energy minimizes but remains high (1812 units), temperature doesn't cool

**Solution**: Add velocity damping (friction) to simulate energy dissipation
```python
# In force_behavior.py
def apply_friction_force(agent, friction_coefficient=0.1):
    """Friction opposes motion, dissipates energy."""

    # Friction force proportional to velocity (linear drag)
    # F_friction = -b * v

    if np.linalg.norm(agent.velocity) > 0:
        friction_force = -friction_coefficient * agent.velocity
        return friction_force

    return np.array([0.0, 0.0])

# In agent update
def update_agent_with_friction(agent, forces, dt):
    """Update agent with friction included."""

    # Add friction to total forces
    friction = apply_friction_force(agent, friction_coefficient=0.1)
    total_force = forces + friction

    # Update velocity and position
    agent.velocity += total_force * dt
    agent.position += agent.velocity * dt
```

**Expected Impact**: System "cools down" over time, reaches true equilibrium with lower temperature

---

### 6. **Streamline-Guided Movement (ALREADY IMPLEMENTED - IMPROVEMENTS)**
**Current Status**: Already have `_compute_flow_force()` in force_behavior.py:355-427

**Your Insight**: In nightclubs, people navigate through crowds by following "highways" where others are already moving, especially since dancers occupy fixed zones and don't want to be disturbed.

**Current Implementation Analysis**:
- ✓ Agents follow nearby agents moving in similar direction (alignment-based)
- ✓ Only follow fast-moving agents (`FLOW_MIN_SPEED = 0.5`)
- ✓ Only follow agents within cone (`FLOW_MIN_ALIGNMENT = 0.7` ≈ 45°)
- ✓ Strength weighted by alignment, speed, and distance falloff
- Current parameters: `K_FLOW = 1.0`, `D_FLOW = 2.5m`, `W_G = 0.6` (goal weight dominates)

**Finding**: Streamlines are short (98.6% < 1m) because agents reach goals quickly and stop

**Proposed Improvements**:

#### 6a. **Increase Flow-Following Strength in Crowded Areas**
Agents should follow flow MORE when density is high (harder to navigate):

```python
# In force_behavior.py, modify _compute_flow_force()
def _compute_flow_force(self, agent: Agent, all_agents: List[Agent], goal_vector: np.ndarray) -> np.ndarray:
    """Compute flow-following force - attraction to nearby agents moving in similar direction.

    NEW: Scale strength by local density - follow more in crowds.
    """
    # If agent has no goal, they don't follow anyone
    goal_magnitude = np.linalg.norm(goal_vector)
    if goal_magnitude < 0.01:
        return np.array([0.0, 0.0])

    # Normalize goal direction
    goal_direction = goal_vector / goal_magnitude

    x, y = agent.get_position()
    agent_id = agent.id

    # NEW: Count local density to scale flow-following strength
    nearby_count = 0
    nearby_radius = 3.0  # Count agents within 3m

    for other in all_agents:
        if other.id == agent_id:
            continue
        ox, oy = other.get_position()
        dist = np.sqrt((ox-x)**2 + (oy-y)**2)
        if dist < nearby_radius:
            nearby_count += 1

    # Density-dependent flow strength multiplier
    # Low density (<5 people): k_flow = 1.0 (normal)
    # Medium density (5-10): k_flow = 1.5
    # High density (>10): k_flow = 2.5 (follow flow strongly!)
    if nearby_count > 10:
        flow_multiplier = 2.5
    elif nearby_count > 5:
        flow_multiplier = 1.5
    else:
        flow_multiplier = 1.0

    k_flow_adjusted = self.k_flow * flow_multiplier

    # Accumulate attraction to nearby moving agents
    flow_force = np.array([0.0, 0.0])

    for other_agent in all_agents:
        if other_agent.id == agent_id:
            continue

        # Get other agent's position and velocity
        ox, oy = other_agent.get_position()

        # Calculate distance
        dx = ox - x
        dy = oy - y
        distance = np.sqrt(dx**2 + dy**2)

        # Only consider nearby agents
        if distance > self.d_flow or distance < 0.1:
            continue

        # Get other agent's velocity (momentum)
        other_velocity = self.agent_velocities.get(other_agent.id, np.array([0.0, 0.0]))
        other_speed = np.linalg.norm(other_velocity)

        # Only follow agents that are moving fast enough
        if other_speed < self.flow_min_speed:
            continue

        # Normalize other agent's direction
        other_direction = other_velocity / other_speed

        # Calculate alignment between goal and other's movement
        alignment = np.dot(goal_direction, other_direction)

        # Only follow if moving in similar direction
        if alignment < self.flow_min_alignment:
            continue

        # Calculate attraction toward this agent
        direction_to_other = np.array([dx / distance, dy / distance])

        # Weight by alignment and speed (NOW WITH DENSITY MULTIPLIER)
        strength = k_flow_adjusted * alignment * (other_speed / self.max_speed)

        # Falloff with distance
        distance_factor = 1.0 - (distance / self.d_flow)

        flow_force += strength * distance_factor * direction_to_other

    return flow_force
```

**Expected Impact**:
- In crowded dance floor, agents form stronger "highways"
- Navigation becomes more realistic - people follow established paths
- Longer streamlines when crowd is dense

#### 6b. **Zone-Specific Flow Behavior**
Different zones should have different flow behaviors:

```python
# In config.py - add new parameters
FLOW_STRENGTH_BY_ZONE = {
    'dance': 0.5,      # Dance floor: weak flow (people dancing, not moving)
    'bar': 1.5,        # Bar area: medium flow (people queuing, moving through)
    'smoking': 1.0,    # Smoking: normal flow
    'bathroom': 2.0,   # Bathroom: strong flow (narrow corridor, must follow)
    'dj': 0.3,         # DJ booth: very weak (people standing still)
}

# In force_behavior.py
def _compute_flow_force(self, agent: Agent, all_agents: List[Agent], goal_vector: np.ndarray) -> np.ndarray:
    """Flow force with zone-specific behavior."""

    # ... existing code ...

    # NEW: Get zone-specific flow multiplier
    x, y = agent.get_position()
    current_zone = self.environment.get_zone_by_point(x, y)

    if current_zone and current_zone.role in config.FLOW_STRENGTH_BY_ZONE:
        zone_multiplier = config.FLOW_STRENGTH_BY_ZONE[current_zone.role]
    else:
        zone_multiplier = 1.0

    k_flow_adjusted = self.k_flow * flow_multiplier * zone_multiplier

    # ... rest of code ...
```

**Expected Impact**:
- Bathroom corridors have strong flow-following (realistic queuing)
- Dance floor has weak flow (dancers stay put, others navigate around)
- Bar has medium flow (people moving to/from bar)

#### 6c. **"Occupied Zone" Detection - Don't Disturb Dancers**
Your key insight: dancers occupy space and don't want to move. Others should navigate AROUND them.

```python
# In agents.py - add state tracking
class Agent:
    def __init__(self, ...):
        # ... existing code ...
        self.is_stationary = False  # Track if agent is "settled" in zone
        self.time_in_zone = 0.0     # How long agent has been in current zone

# In force_behavior.py
def update_stationary_status(self, agent: Agent, time_step: float):
    """Track if agent is settled in their preferred zone."""

    x, y = agent.get_position()
    current_zone = self.environment.get_zone_by_point(x, y)
    preferred_zone = self._get_preferred_zone(agent.type)

    # Check if in preferred zone
    if current_zone and current_zone.id == preferred_zone:
        agent.time_in_zone += time_step

        # If been here >5 seconds and moving slowly, mark as stationary
        velocity = self.agent_velocities.get(agent.id, np.array([0.0, 0.0]))
        speed = np.linalg.norm(velocity)

        if agent.time_in_zone > 5.0 and speed < 0.3:
            agent.is_stationary = True
    else:
        # Not in preferred zone - reset
        agent.time_in_zone = 0.0
        agent.is_stationary = False

def _compute_flow_force(self, agent: Agent, all_agents: List[Agent], goal_vector: np.ndarray) -> np.ndarray:
    """Flow force - only follow MOVING agents, ignore stationary dancers."""

    # ... existing code ...

    for other_agent in all_agents:
        if other_agent.id == agent_id:
            continue

        # NEW: Skip stationary agents (they're not creating flow)
        if hasattr(other_agent, 'is_stationary') and other_agent.is_stationary:
            continue

        # ... rest of existing flow-following logic ...
```

**Expected Impact**:
- Dancers settle into dance floor and become "obstacles"
- Moving agents navigate around stationary dancers
- More realistic club dynamics - dance floor is "occupied territory"

#### 6d. **Bidirectional Flow Avoidance**
Avoid following flows that oppose your goal:

```python
# Already implemented! Line 409-413:
# alignment = np.dot(goal_direction, other_direction)
# if alignment < self.flow_min_alignment:
#     continue

# IMPROVEMENT: Actively avoid counter-flows
def _compute_flow_force(self, agent: Agent, all_agents: List[Agent], goal_vector: np.ndarray) -> np.ndarray:
    """Flow force with counter-flow avoidance."""

    # ... existing code ...

    for other_agent in all_agents:
        # ... existing distance and velocity checks ...

        alignment = np.dot(goal_direction, other_direction)

        # NEW: If someone is moving AGAINST your direction, avoid them
        if alignment < -0.5:  # Moving opposite direction
            # Add repulsion perpendicular to their path
            # This creates "yield" behavior in narrow spaces
            perpendicular = np.array([-other_direction[1], other_direction[0]])

            # Push to the side
            avoidance_force = 0.5 * perpendicular * (1.0 - distance / self.d_flow)
            flow_force += avoidance_force
            continue

        # Only follow if moving in similar direction
        if alignment < self.flow_min_alignment:
            continue

        # ... existing flow-following code ...
```

**Expected Impact**:
- Agents yield to oncoming traffic
- Emergent "lanes" in corridors (like highway traffic)
- Less head-on collisions

---

**Recommended Parameter Adjustments** (in config.py):

```python
# Current values
K_FLOW = 1.0          # Keep base value
D_FLOW = 2.5          # Consider increasing to 3.5 (look farther ahead)
FLOW_MIN_SPEED = 0.5  # Keep (works well)
FLOW_MIN_ALIGNMENT = 0.7  # Keep (45° cone is good)

# New values to test
K_FLOW = 1.5          # Slightly stronger flow-following
D_FLOW = 3.5          # Look farther for flow patterns
W_G = 0.5             # Reduce goal weight slightly (from 0.6)
W_R = 0.3             # Keep repulsion weight
W_M = 0.2             # Increase momentum (from 0.1) - smoother following
```

**Testing Strategy**:
1. Implement 6a (density-based flow strength) first - biggest impact
2. Run streamline analysis again - expect longer streamlines in high-density areas
3. Add 6c (stationary status) - should see clearer "highways" around dancers
4. Visualize with `analysis/6_streamlines.py` - streamlines should follow corridors and avoid dance floor interior

---

### 7. **Boltzmann-Inspired Energy Distribution**
**Problem**: All agents have similar energy levels - unrealistic uniformity

**Finding**: Energy distribution doesn't follow Boltzmann (rejected)

**Solution**: We DON'T want to force Boltzmann - but we can add more variety
```python
# In agents.py initialization
def initialize_agent_with_personality(agent_type):
    """Give agents different energy/activity levels."""

    # Random "personality" factor
    # Low energy agents (20%): prefer calmer zones, move slower
    # Medium energy agents (60%): normal behavior
    # High energy agents (20%): more active, faster movement

    energy_personality = np.random.choice(
        ['low', 'medium', 'high'],
        p=[0.2, 0.6, 0.2]
    )

    if energy_personality == 'low':
        max_speed = 1.5  # Slower
        preference_boost_quiet_zones = 2.0
    elif energy_personality == 'high':
        max_speed = 3.0  # Faster
        preference_boost_active_zones = 2.0
    else:
        max_speed = 2.0  # Normal

    return {
        'max_speed': max_speed,
        'energy_personality': energy_personality
    }
```

**Expected Impact**: More realistic diversity in agent behavior and movement patterns

---

## Implementation Priority

### High Priority (Most Impact)
1. **Dynamic Personal Space Based on Density** - Fixes unrealistic overcrowding
2. **Entropy-Based Zone Saturation** - Reduces extreme clustering
3. **Energy-Dissipation Friction** - Makes thermodynamics more realistic

### Medium Priority
4. **Vortex-Breaking Behavior** - Improves flow quality
5. **Temperature-Driven Type Switching** - More realistic behavioral changes

### Low Priority (Nice to Have)
6. **Streamline-Guided Movement** - Emergent flow patterns
7. **Boltzmann-Inspired Energy Distribution** - Agent personality diversity

---

## Testing Strategy

After implementing improvements:

1. **Re-run all analyses** (fluid dynamics + thermodynamics)
2. **Compare metrics**:
   - Density: Should decrease (target: <4 people/m² average)
   - Vorticity: Should decrease (target: <40 vortices/timestep)
   - Streamlines: Should lengthen (target: >5% over 5m)
   - Temperature: Should cool down over time
   - Energy: Should dissipate more realistically

3. **Visual validation**:
   - Run visualization scripts to see if behavior "looks right"
   - Check if agents spread out more evenly

---

## Next Steps

Which improvements would you like to implement first? I recommend starting with:
1. Dynamic personal space (density-based repulsion)
2. Zone saturation penalties
3. Friction/energy dissipation

These three will have the biggest impact on realism.
