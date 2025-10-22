# Nightclub Crowd Simulation - Technical Documentation

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Force-Based Movement Model](#force-based-movement-model)
4. [Agent Behavior](#agent-behavior)
5. [Analysis Methods](#analysis-methods)
6. [Configuration Parameters](#configuration-parameters)
7. [Results & Findings](#results--findings)

---

## Overview

This project implements a physics-based agent simulation of crowd dynamics in a nightclub environment. The simulation uses force-based movement where agents respond to vector forces (goal attraction, repulsion, momentum, flow-following, group cohesion) rather than traditional pathfinding algorithms.

### Core Concepts

- **300 agents** moving in a 30m × 20m nightclub
- **3 agent types**: Dancers (70%), Drinkers (15%), Wallflowers (15%)
- **5 zones**: Dance floor, DJ booth, Bar, Smoking area, Bathrooms
- **Social groups**: 60% of agents in groups of 2-5 members
- **Dynamic behavior**: Agents switch types over time with group voting

---

## Architecture

### Module Structure

```
Core Modules:
├── config.py           - Central configuration and parameters
├── environment.py      - Nightclub layout, zones, connections
├── agents.py           - Agent data structures and initialization
├── force_behavior.py   - Force-based movement calculations
├── force_simulation.py - Main simulation loop and animation
└── visualization.py    - Real-time plotting system

Analysis Pipeline:
├── 1_data_collection.py      - Record simulation data
├── 2_velocity_field.py       - Compute velocity fields
├── 3_divergence.py           - Flow divergence (∇·v)
├── 4_vorticity.py            - Rotational patterns (∇×v)
├── 5_density_field.py        - Crowd density maps
├── 6_streamlines.py          - Flow trajectories
├── 7_energy_analysis.py      - Kinetic/potential energy
├── 8_entropy_analysis.py     - Spatial entropy
└── 9_temperature_analysis.py - Crowd "temperature"
```

### Environment Layout

The nightclub is divided into polygon-based zones:

- **Dance Floor** (10,8) to (20,16) - Main activity area
- **DJ Booth** (12,5) to (18,8) - Front of dance floor
- **Bar** (8,16) to (22,19) - Behind dance floor
- **Smoking Area** (5,8) to (10,16) - Left of dance floor
- **Bathrooms** (20,8) to (25,16) - Right of dance floor

All zones are validated for no overlaps and proper connectivity.

---

## Force-Based Movement Model

### Core Equation

Each agent's velocity is computed as a weighted combination of force vectors:

```
v_t = w_g*(F_goal + F_dj + F_flow + F_group) + w_r*(F_repulsion + F_wall) + w_m*F_momentum

where:
  w_g = 0.6  (goal weight)
  w_r = 0.3  (repulsion weight)
  w_m = 0.1  (momentum weight)
```

### Force Components

#### 1. Goal Force (F_goal)
Attracts agent toward their preferred zone.

```python
F_goal = k_g * direction_to_zone_center

k_g = 2.0  # Goal force strength
```

When agent is already in preferred zone, F_goal = 0.

#### 2. Repulsion Force (F_repulsion)
Pushes agents away from each other to maintain personal space.

```python
if distance < d_safe:
    F_rep = η * (d_safe - distance)^p * direction_away
else:
    F_rep = 0

η = 5.0      # Repulsion strength
d_safe = 1.5 # Safe distance (meters)
p = 2.0      # Repulsion power
```

Only nearest neighbor within `d_safe` creates repulsion.

#### 3. Wall Repulsion (F_wall)
Keeps agents away from outer boundaries.

```python
For each wall (left, right, top, bottom):
    if distance_to_wall < d_wall:
        F_wall += η_wall * (d_wall - distance)^p * direction_inward

η_wall = 3.0  # Wall repulsion strength
d_wall = 2.0  # Wall distance threshold
```

#### 4. DJ Attraction (F_dj)
Dancers with high "gaina level" are attracted to the DJ booth.

```python
if agent.type == DANCER and in_dance_floor:
    F_dj = k_dj * gaina_level * direction_to_dj_front

k_dj = 1.0         # DJ attraction strength
gaina_level ∈ [0,1] # Random per agent
```

#### 5. Flow-Following Force (F_flow)
Agents follow nearby agents moving in the same direction.

```python
For each nearby agent:
    if distance < d_flow and speed > flow_min_speed:
        alignment = dot(goal_direction, other_direction)
        if alignment > flow_min_alignment:
            F_flow += k_flow * alignment * (speed/max_speed) * direction_to_other

k_flow = 2.0              # Flow strength
d_flow = 2.5              # Flow radius (meters)
flow_min_speed = 0.5      # Minimum speed to follow
flow_min_alignment = 0.7  # Minimum alignment (~45° cone)
```

#### 6. Group Cohesion Force (F_group)
Group members stay together via spring-like attraction.

```python
distance_to_group_center = |position - group_center|

if distance > d_group_max:
    F_group = 0  # Too far, no force
else:
    F_group = k_group * (distance - d_target) * direction_to_center

k_group = 3.0      # Group cohesion strength
d_target = 1.5     # Target separation
d_max = 3.0        # Maximum cohesion distance
```

#### 7. Momentum Force (F_momentum)
Maintains current velocity direction for smooth motion.

```python
F_momentum = β * v_previous

β = 1.0  # Momentum coefficient (0=no persistence, 1=full persistence)
```

### Speed Limiting

```python
v_combined = (sum of all forces)
speed = |v_combined|

if speed > max_speed:
    v_final = v_combined * (max_speed / speed)
else:
    v_final = v_combined

max_speed = 2.0  # meters/second
```

### Collision Handling

Hard collision detection prevents agents from overlapping:

```python
if distance_to_other < collision_radius:
    if my_speed < other_speed:
        wait_until = current_time + wait_time
        # Slower agent pauses briefly

collision_radius = 0.4  # meters
wait_time = 0.2         # seconds
```

---

## Agent Behavior

### Agent Types

Each agent has a preferred zone based on type:

| Type | Preferred Zone | Payoff in Zone | Behavior |
|------|---------------|----------------|----------|
| Dancer | Dance Floor | 10.0 | High-energy, attracted to DJ if high gaina |
| Drinker | Bar | 10.0 | Social, moderate activity |
| Wallflower | Smoking Area | 8.0 | Low-energy, prefer quiet spaces |

### Type Switching

Agents can switch types dynamically:

**Solo Agents:**
```python
if agent.has_reached_preferred_zone:
    if random() < type_switch_probability:
        agent.type = new_random_type()

type_switch_probability = 0.0025  # ~0.25% per step
```

**Group Members:**
```python
if initiating_agent wants to switch:
    for each group member:
        vote = random() < group_agree_probability

    if votes_for > votes_against:
        entire_group.type = new_type
    else:
        no_change  # Peer pressure

group_agree_probability = 0.4  # 40% chance to agree
```

### Payoff System

Payoff measures agent satisfaction (used for display/analysis):

```python
# Dancers
if in_dance_floor: payoff = 10.0
elif in_dj_booth: payoff = 8.0
else: payoff = 2.0

# Drinkers
if in_bar: payoff = 10.0
elif in_dance_floor: payoff = 6.0
else: payoff = 1.0

# Wallflowers
if in_smoking/bathroom: payoff = 8.0
elif at_edge_of_dance: payoff = 7.0
else: payoff = 4.0
```

---

## Analysis Methods

### Fluid Dynamics Analysis

The simulation treats crowds as a continuous fluid field.

#### Velocity Field
```python
# Grid-based averaging
grid_resolution = 0.5  # meters
for each cell (i, j):
    velocity[i,j] = average(velocities of agents in cell)
```

#### Divergence (∇·v)
Measures flow expansion/compression.

```python
divergence[i,j] = ∂vx/∂x + ∂vy/∂y

# Numerical approximation
div = (v_right - v_left) / dx + (v_up - v_down) / dy
```

**Interpretation:**
- div > 0: Source (agents spreading out)
- div < 0: Sink (agents converging)
- div ≈ 0: Incompressible flow

#### Vorticity (∇×v)
Measures rotational flow patterns.

```python
vorticity[i,j] = ∂vy/∂x - ∂vx/∂y

# Numerical approximation
vort = (vy_right - vy_left) / dx - (vx_up - vx_down) / dy
```

**Interpretation:**
- vort > 0: Counter-clockwise rotation
- vort < 0: Clockwise rotation
- |vort| large: Vortex/eddy present

#### Streamlines
Traces particle trajectories through the flow field.

```python
start_position = (x0, y0)
while not at_boundary:
    velocity = interpolate_velocity_field(position)
    position += velocity * dt
    record_position()
```

#### Density Field
Crowd concentration map.

```python
for each cell:
    density[i,j] = count(agents in cell) / cell_area

# Units: people/m²
```

**Thresholds:**
- < 0.5: Sparse
- 1-2: Comfortable
- 2-3: Dense
- > 4: Dangerous

### Thermodynamics Analysis

Treating agents as particles in a thermodynamic system.

#### Energy Components

**Kinetic Energy:**
```python
KE = 0.5 * Σ |velocity_i|²
# Assumes unit mass per agent
```

**Potential Energy:**
```python
PE_i = max_payoff - current_payoff
Total_PE = Σ PE_i
```

**Interaction Energy:**
```python
for each pair (i, j):
    if distance < d_safe:
        IE += 0.5 * k * (d_safe - distance)²

Total_Energy = KE + PE + IE
```

#### Spatial Entropy

Shannon entropy of agent distribution:

```python
for each grid cell i:
    p_i = count_i / total_agents

H = -Σ p_i * log2(p_i)
```

**Interpretation:**
- Low H: Agents clustered (ordered)
- High H: Agents spread uniformly (disordered)

#### Temperature

Average kinetic energy per agent:

```python
T = (1/N) * Σ 0.5 * |velocity_i|²
```

**Interpretation:**
- High T: Active, fast-moving crowd
- Low T: Calm, slow-moving crowd

---

## Configuration Parameters

All parameters in `config.py`:

### Population
```python
TOTAL_AGENTS = 300
DANCER_PROPORTION = 0.70
DRINKER_PROPORTION = 0.15
WALLFLOWER_PROPORTION = 0.15
SMOKER_PROBABILITY = 0.15
```

### Movement
```python
MAX_SPEED = 2.0                    # m/s
TIME_STEP = 0.1                    # seconds
TYPE_SWITCH_PROBABILITY = 0.0025   # per step
```

### Force Strengths
```python
K_G = 2.0       # Goal force
K_DJ = 1.0      # DJ attraction
K_FLOW = 2.0    # Flow-following
ETA = 5.0       # Repulsion strength
ETA_WALL = 3.0  # Wall repulsion
BETA = 1.0      # Momentum
```

### Distance Thresholds
```python
D_SAFE = 1.5           # Personal space (m)
D_WALL = 2.0           # Wall avoidance (m)
D_FLOW = 2.5           # Flow detection radius (m)
COLLISION_RADIUS = 0.4 # Hard collision (m)
P = 2.0                # Repulsion power
```

### Force Weights
```python
W_G = 0.6  # Goal component
W_R = 0.3  # Repulsion component
W_M = 0.1  # Momentum component
```

### Group Behavior
```python
GROUP_PROPORTION = 0.6       # 60% in groups
MIN_GROUP_SIZE = 2
MAX_GROUP_SIZE = 5
K_GROUP = 3.0                # Cohesion strength
D_GROUP_TARGET = 1.5         # Target separation (m)
D_GROUP_MAX = 3.0            # Max cohesion distance (m)
GROUP_AGREE_PROBABILITY = 0.4 # Vote probability
```

---

## Results & Findings

### Fluid Dynamics Results

**Compressible Flow:**
- Mean divergence: -0.054 1/s (negative = compression)
- Crowds do NOT behave like incompressible fluids
- Strong clustering in preferred zones

**High Vorticity:**
- Average: 68.7 vortices per timestep
- 42% of flow exhibits rotation
- Vortices form at zone boundaries and near DJ booth

**Short Streamlines:**
- 98.6% of streamlines < 1m long
- Agents reach goals quickly and settle
- Efficient pathfinding

**Extreme Density:**
- Mean: 4.29 people/m²
- Peak: 12.5 people/m²
- 100% of occupied cells exceed safety thresholds

### Thermodynamics Results

**Energy Minimization:**
- Total energy decreases 9.2% over time
- System evolves toward equilibrium
- Agents find stable configurations

**Entropy Increase:**
- Spatial entropy: +5.4%
- Type mixing entropy: +22.0%
- Consistent with 2nd Law of Thermodynamics

**Temperature Rise:**
- Initial T: ~0
- Final T: ~0.63
- System is driven/agitated (not cooling)
- Type switching injects energy

**Non-Thermal Equilibrium:**
- Energy distribution does NOT follow Boltzmann
- Agents have goals, not random thermal motion
- Fundamentally different from gas particles

### Key Insights

1. **Crowds are compressible fluids** - Unlike water, crowds compress and expand
2. **Vortices emerge naturally** - Rotational patterns form at congestion points
3. **Entropy always increases** - Despite goal forces, disorder grows
4. **Driven thermodynamic system** - Not in thermal equilibrium due to active agents
5. **Efficient navigation** - Force-based movement creates smooth, realistic paths

---

## Performance Notes

- **Real-time simulation**: 60 FPS with 300 agents
- **O(n²) complexity**: Neighbor search is brute-force
- **Scalability**: Suitable for 100-500 agents
- **Optimization opportunities**: Spatial hashing, GPU acceleration

---

## References

- Helbing, D., & Molnár, P. (1995). Social force model for pedestrian dynamics.
- Reynolds, C. W. (1987). Flocks, herds and schools: A distributed behavioral model.
- Statistical Mechanics (Boltzmann, Gibbs)
- Computational Fluid Dynamics principles

---

**End of Documentation**
