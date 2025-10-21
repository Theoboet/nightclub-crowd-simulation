## 1. Fluid Dynamics Analysis (Physics-Based)

### Crowd as Fluid Flow - Complete Beginner's Guide

---

## 🌊 The Big Idea

**What if we treated a crowd of people like water flowing through a pipe?**

Instead of tracking individual people (agents), we can zoom out and analyze the crowd as if it were a continuous fluid - like water, air, or honey. This is surprising because crowds are made of discrete individuals, but when there are enough people, the collective behavior starts to look like fluid flow!

### Why This Is Cool

1. **It's unexpected** - applying physics equations used for rivers and air currents to people in a nightclub
2. **It's mathematically rigorous** - we can use centuries of fluid dynamics theory
3. **It's practically useful** - helps understand crowd safety, congestion, evacuation planning
4. **It's visual** - creates beautiful flow visualizations

---

## 📊 Core Concepts Explained Simply

### 1. Velocity Field

**Simple Explanation:**
Imagine dividing the nightclub into a grid of small squares (like a chessboard). For each square, we calculate the **average direction and speed** of all people in that square. This creates a "flow map" of the crowd.

**What it looks like:**
Arrows pointing in different directions:
- Long arrows = people moving fast
- Short arrows = people moving slowly
- Arrow direction = where people are heading

**How we calculate it:**
```
For each grid cell (i, j):
  1. Find all agents in that cell
  2. Average their velocities: v_avg = (v1 + v2 + ... + vn) / n
  3. Draw arrow at cell center with direction = v_avg direction, length = v_avg magnitude
```

**Example:**
If 10 people in a square are all walking toward the bar at 1.5 m/s, that square gets an arrow pointing toward the bar with length proportional to 1.5.

**Insight we gain:**
- Where is the crowd flowing?
- Are there "highways" of fast movement?
- Where do flows collide?

---

### 2. Divergence (∇ · v) - Is the Crowd Compressing or Spreading?

**Simple Explanation:**
Divergence measures if people are **converging into a region** (positive divergence) or **spreading out from a region** (negative divergence).

**Water Analogy:**
- **Positive divergence** = like a fountain spraying water outward (source)
- **Negative divergence** = like a drain sucking water in (sink)
- **Zero divergence** = water flowing through a pipe (incompressible flow)

**In our nightclub:**
- **Positive divergence** at bar entrance = people spreading out as they leave
- **Negative divergence** at dance floor = people converging/crowding
- **Zero divergence** in corridors = steady flow (people in = people out)

**Mathematical Definition:**
```
∇ · v = ∂vx/∂x + ∂vy/∂y

Translation: How much is velocity changing as you move through space?
```

**How we calculate it (discrete version):**
```
For cell (i, j):
  divergence = (v_right - v_left) / dx + (v_up - v_down) / dy

Where v_right is velocity in cell to the right, v_left is velocity in cell to the left, etc.
```

**Why it matters:**
- **Incompressible flow** (divergence ≈ 0 everywhere) means crowd density stays constant → safer, more predictable
- **High negative divergence** = danger! People piling up, potential crushing
- Can detect congestion hot spots before they become critical

**Research Question:**
Do crowds naturally behave like incompressible fluids? Or are there compressible "pressure waves" when panic spreads?

---

### 3. Curl/Vorticity (∇ × v) - Are People Going in Circles?

**Simple Explanation:**
Curl measures **rotational flow** - is the crowd swirling around a point? Think whirlpools in water.

**Visual Analogy:**
- High curl = people walking in circles (like a mosh pit)
- Zero curl = straight-line flow (like people in a corridor)
- Negative curl = clockwise rotation
- Positive curl = counter-clockwise rotation

**In 2D (our case), curl is a single number:**
```
curl(v) = ∂vy/∂x - ∂vx/∂y

Translation: How much does the flow rotate as you move through space?
```

**How we calculate it:**
```
For cell (i, j):
  curl = (vy_right - vy_left) / dx - (vx_up - vx_down) / dy
```

**Where we expect to see vortices in nightclub:**
1. **Near pillars/obstacles** - people flow around them → rotational patterns
2. **Zone boundaries** - dancers entering/leaving floor, creating circular eddies
3. **DJ booth front** - high-gaina dancers converging, might create swirl
4. **Doorways** - counter-flows (in/out) create rotation

**Why it matters:**
- Vortices indicate **inefficient flow** (people blocking each other)
- High vorticity = turbulent, chaotic movement
- Low vorticity = smooth, laminar flow
- Can identify bottlenecks and bad venue design

**Research Question:**
At what crowd density do vortices spontaneously form? Can we predict their locations?

---

### 4. Streamlines - Following the Flow

**Simple Explanation:**
If you dropped a leaf into the crowd and let it drift with the flow, what path would it take? That's a streamline.

**How we calculate them:**
```
Start at point (x0, y0)
Repeat:
  1. Look up velocity v at current position
  2. Take small step in direction of v
  3. Record new position
  Until you hit a wall or complete a loop
```

**What they show:**
- **Smooth, parallel lines** = laminar flow (organized)
- **Tangled, crossing lines** = turbulent flow (chaotic)
- **Lines that loop** = vortices
- **Lines that suddenly end** = sinks (crowd accumulation)

**Cool visualization:**
Animate the streamlines like flowing rivers - color them by speed (blue=slow, red=fast)

---

### 5. Density Field (ρ) - Where Are People Crowded?

**Simple Explanation:**
For each grid cell, count how many people are in it. This gives a "heat map" of crowding.

**Calculation:**
```
For cell (i, j):
  density(i,j) = number of agents in cell / area of cell

Units: people per square meter (people/m²)
```

**Typical values:**
- **< 0.5 people/m²** = sparse, free movement
- **1-2 people/m²** = comfortable crowding
- **2-3 people/m²** = dense, restricted movement
- **> 4 people/m²** = dangerous, potential crushing

**Why it matters:**
- Density creates "pressure" (people push when crowded)
- High-density gradients (rapid changes) = people pushing hard
- Can derive **crowd pressure field**: `P = f(ρ)` (pressure increases with density)

---

## 🔬 Advanced Analysis: Testing Fluid Dynamics Laws

### Incompressible Flow Test

**Hypothesis:** Crowds behave like incompressible fluids (density stays constant)

**Test:**
```python
# Calculate divergence everywhere
div_field = compute_divergence(velocity_field)

# Statistical test
mean_divergence = np.mean(np.abs(div_field))
std_divergence = np.std(div_field)

# If mean ≈ 0 and std is small → incompressible
# If mean > 0 significantly → crowd is expanding/compressing
```

**Expected Result:**
In well-designed spaces with free flow, divergence should be near zero. In congested areas, we'll see negative divergence (compression).

---

### Vorticity Clustering Analysis

**Question:** Where do vortices form, and why?

**Method:**
1. Calculate vorticity (curl) at every point
2. Find regions with |curl| > threshold
3. Cluster these high-vorticity regions
4. Correlate with:
   - Nearby obstacles (walls, DJ booth)
   - Zone boundaries
   - Crowd density
   - Agent type distributions

**Visualization:**
Overlay vorticity heat map on nightclub layout. Are vortices at predictable locations?

---

### Reynolds Number Analogy

**The Reynolds Number (Re)** predicts if flow will be laminar (smooth) or turbulent (chaotic):

```
Re = (inertial forces) / (viscous forces)
   = ρ * v * L / μ

ρ = density
v = velocity
L = characteristic length scale
μ = viscosity
```

**For crowds:**
- **ρ** = crowd density (people/m²)
- **v** = average walking speed
- **L** = corridor width or zone size
- **μ** = "social viscosity" (how much people resist pushing past each other)

**Hypothesis:**
- **Low Re** (< 2000): Laminar flow - orderly, predictable movement
- **High Re** (> 4000): Turbulent flow - chaotic, vortices, unpredictable

**Test:**
```python
# Calculate Re for different zones
rho = agent_density  # people/m²
v = avg_velocity     # m/s
L = zone_width       # m
mu = calibrated_social_viscosity  # to be estimated

Re = rho * v * L / mu

# Compare flow patterns in high-Re vs low-Re zones
```

**Research Question:**
Can we define a "critical Reynolds number" for crowd flow? Does turbulence emerge at predictable thresholds?

---

## 🎯 Concrete Implementation Plan

### Step 1: Data Collection
Run simulation for 60 seconds, record every 0.1s:
- Agent positions (x, y)
- Agent velocities (vx, vy)
- Agent types

Output: Time series of agent states

---

### Step 2: Grid-Based Field Computation

**Create spatial grid:**
```python
grid_resolution = 0.5  # meters per cell
grid_x = np.arange(0, environment_width, grid_resolution)
grid_y = np.arange(0, environment_height, grid_resolution)
```

**For each timestep, compute:**
```python
def compute_velocity_field(agents, grid_x, grid_y):
    """
    Bin agents into grid cells and average their velocities
    """
    velocity_field = np.zeros((len(grid_x), len(grid_y), 2))
    count_field = np.zeros((len(grid_x), len(grid_y)))

    for agent in agents:
        # Find which cell agent belongs to
        i = int(agent.x / grid_resolution)
        j = int(agent.y / grid_resolution)

        # Accumulate velocity
        velocity_field[i, j, 0] += agent.vx
        velocity_field[i, j, 1] += agent.vy
        count_field[i, j] += 1

    # Average (avoid division by zero)
    mask = count_field > 0
    velocity_field[mask] /= count_field[mask, np.newaxis]

    return velocity_field

def compute_density_field(agents, grid_x, grid_y):
    """
    Count agents per cell
    """
    density_field = np.zeros((len(grid_x), len(grid_y)))

    for agent in agents:
        i = int(agent.x / grid_resolution)
        j = int(agent.y / grid_resolution)
        density_field[i, j] += 1

    # Convert to density (people per m²)
    cell_area = grid_resolution ** 2
    density_field /= cell_area

    return density_field
```

---

### Step 3: Compute Derivatives (Divergence & Curl)

```python
def compute_divergence(velocity_field, dx, dy):
    """
    Divergence: ∂vx/∂x + ∂vy/∂y
    """
    vx = velocity_field[:, :, 0]
    vy = velocity_field[:, :, 1]

    # Numerical derivatives (central difference)
    dvx_dx = np.gradient(vx, dx, axis=0)
    dvy_dy = np.gradient(vy, dy, axis=1)

    divergence = dvx_dx + dvy_dy
    return divergence

def compute_curl(velocity_field, dx, dy):
    """
    Curl (2D): ∂vy/∂x - ∂vx/∂y
    """
    vx = velocity_field[:, :, 0]
    vy = velocity_field[:, :, 1]

    dvy_dx = np.gradient(vy, dx, axis=0)
    dvx_dy = np.gradient(vx, dy, axis=1)

    curl = dvy_dx - dvx_dy
    return curl
```

---

### Step 4: Visualization

**Velocity Field with Arrows:**
```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 10))

# Quiver plot (arrows)
X, Y = np.meshgrid(grid_x, grid_y)
U = velocity_field[:, :, 0]
V = velocity_field[:, :, 1]

ax.quiver(X, Y, U, V, scale=20, color='blue', alpha=0.6)
ax.set_title('Crowd Velocity Field')
ax.set_xlabel('X position (m)')
ax.set_ylabel('Y position (m)')
plt.show()
```

**Divergence Heat Map:**
```python
fig, ax = plt.subplots(figsize=(12, 10))

div_field = compute_divergence(velocity_field, grid_resolution, grid_resolution)

# Divergence colormap (red=source, blue=sink)
im = ax.imshow(div_field.T, origin='lower', cmap='RdBu_r',
               extent=[0, environment_width, 0, environment_height])
ax.set_title('Divergence Field (Red=Expansion, Blue=Compression)')
plt.colorbar(im, label='Divergence (1/s)')
plt.show()
```

**Vorticity Heat Map:**
```python
fig, ax = plt.subplots(figsize=(12, 10))

curl_field = compute_curl(velocity_field, grid_resolution, grid_resolution)

im = ax.imshow(curl_field.T, origin='lower', cmap='coolwarm',
               extent=[0, environment_width, 0, environment_height])
ax.set_title('Vorticity Field (Rotation Strength)')
plt.colorbar(im, label='Vorticity (1/s)')
plt.show()
```

**Streamlines:**
```python
fig, ax = plt.subplots(figsize=(12, 10))

# Streamline plot
ax.streamplot(X, Y, U, V, color=np.sqrt(U**2 + V**2),
              cmap='viridis', linewidth=1.5, density=2)
ax.set_title('Crowd Flow Streamlines (colored by speed)')
plt.show()
```

---

### Step 5: Statistical Analysis

**Incompressibility Test:**
```python
# Collect divergence over entire simulation
all_divergences = []

for t in timesteps:
    velocity_field = compute_velocity_field(agents_at_time[t], grid_x, grid_y)
    div_field = compute_divergence(velocity_field, dx, dy)
    all_divergences.append(div_field.flatten())

all_div = np.concatenate(all_divergences)

# Statistical summary
print(f"Mean divergence: {np.mean(all_div):.4f} ± {np.std(all_div):.4f}")
print(f"Median divergence: {np.median(all_div):.4f}")

# Hypothesis test: is mean significantly different from 0?
from scipy import stats
t_stat, p_value = stats.ttest_1samp(all_div, 0)
print(f"t-test: t={t_stat:.3f}, p={p_value:.4f}")

if p_value < 0.05:
    print("Crowd is NOT incompressible (compressible flow)")
else:
    print("Crowd behaves like incompressible fluid")
```

**Vortex Detection:**
```python
# Find regions with high |curl|
vorticity_threshold = 0.5  # 1/s

high_vorticity_regions = np.abs(curl_field) > vorticity_threshold
num_vortices = measure.label(high_vorticity_regions).max()

print(f"Detected {num_vortices} vortex regions")

# Correlate with features
for vortex_id in range(1, num_vortices + 1):
    vortex_mask = (labels == vortex_id)
    vortex_center = center_of_mass(vortex_mask)

    # Check proximity to obstacles, zone boundaries
    # ...
```

---

## 📈 Expected Results & Insights

### What We'll Discover:

1. **Incompressibility:**
   - Expect divergence ≈ 0 in open areas (dance floor center)
   - Negative divergence at bar (people converging)
   - Positive divergence at exits

2. **Vortices:**
   - Strong vortex near DJ booth (dancers swirling)
   - Eddies at zone transitions
   - Counter-rotating vortex pairs at doorways

3. **Flow Patterns:**
   - "Highways" emerge between popular zones
   - Lane formation in bidirectional corridors
   - Stagnation points (zero velocity) in corners

4. **Density-Velocity Relationship:**
   - Inverse correlation: high density → low velocity (jamming)
   - Critical density where velocity drops sharply

5. **Reynolds Number:**
   - Low Re in sparse areas → laminar
   - High Re in crowded areas → turbulent

---

## 🎓 Why This Makes a Great Portfolio Project

### Mathematical Rigor:
- Partial differential equations (∇, curl, divergence)
- Numerical methods (finite differences, interpolation)
- Statistical hypothesis testing

### Data Science Skills:
- Data collection from simulation
- Feature engineering (velocity fields, density maps)
- Spatial analysis
- Time series analysis

### Visualization:
- Beautiful, publication-quality plots
- Vector fields, heat maps, streamlines
- Animated flow visualizations

### Novelty:
- Applying fluid dynamics to discrete agents is non-obvious
- Bridges physics and computer science
- Testable hypotheses with concrete results

### Storytelling:
- Clear research question
- Methodology → Results → Insights
- Comparison to theory (Navier-Stokes, Reynolds number)

---

## 📚 Key Equations Summary

| Concept | Formula | Meaning |
|---------|---------|---------|
| Velocity Field | `v(x,y,t) = <vx, vy>` | Average velocity at each point |
| Divergence | `∇·v = ∂vx/∂x + ∂vy/∂y` | Flow expansion/compression |
| Curl (2D) | `∇×v = ∂vy/∂x - ∂vx/∂y` | Flow rotation |
| Density | `ρ(x,y,t) = N / A` | People per unit area |
| Incompressibility | `∇·v = 0` | Density remains constant |
| Reynolds Number | `Re = ρvL/μ` | Laminar vs turbulent |

---

## 🚀 Next Steps

1. **Implement field computation code** (velocity, density, divergence, curl)
2. **Run simulation and collect data** (60s, 300 agents)
3. **Generate visualizations** (quiver plots, heat maps, streamlines)
4. **Statistical analysis** (incompressibility test, vortex detection)
5. **Write report** with equations, plots, and insights
6. **Create animated visualizations** for GitHub README

This will be a standout portfolio piece!






#### Congestion Prediction
**Task**: Predict when/where congestion will occur 30 seconds in advance

**Features**:
- Local density gradients
- Velocity convergence metrics
- Zone occupancy trends
- Agent type distributions

**Models**: Time series forecasting (LSTM, Prophet), Gradient Boosting

**Validation**: Alert accuracy, false positive rate





## 5. Statistical Mechanics & Thermodynamics

### Treating Crowds as Thermodynamic Systems - Complete Beginner's Guide

---

## 🔥 The Big Idea

**What if we treated a nightclub crowd like atoms in a gas?**

In physics, statistical mechanics studies how millions of particles (atoms, molecules) behave collectively to create things like temperature, pressure, and entropy. Your crowd has 300 "particles" (agents) interacting through forces. Can we apply the same principles?

### Why This Is Cool

1. **It's a different lens** - instead of tracking individuals, we look at collective "macroscopic" properties
2. **Energy minimization** - does your crowd naturally settle into low-energy states?
3. **Second Law of Thermodynamics** - does entropy always increase?
4. **Phase transitions** - can crowds undergo "phase changes" like water freezing?

---

## 🌡️ Core Concepts Explained Simply

### 1. Energy of the System

Just like atoms have kinetic energy (movement) and potential energy (position), your agents do too!

#### **Total Energy = Kinetic + Potential + Interaction**

**A. Kinetic Energy (KE)** - Energy from Movement

```
KE = (1/2) * Σ m * v²

For each agent:
  KE_i = 0.5 * mass * speed²

Total KE = sum over all agents
```

**Simple Explanation**: Faster agents have more kinetic energy. When everyone stops moving, KE → 0.

**In your simulation**:
- Each agent has velocity (vx, vy)
- Assume mass = 1 (all agents same weight)
- KE(t) = 0.5 * Σ (vx² + vy²)

**What we can measure**:
- Does KE decrease over time as agents settle?
- What's the equilibrium KE when agents are "happy"?

---

**B. Potential Energy (PE)** - Energy from Position

In physics, PE = mgh (mass × gravity × height). For crowds, "height" is replaced by **dissatisfaction**.

```
PE_i = Payoff_max - Payoff_current

For each agent:
  - If in preferred zone: PE = 0 (low potential energy, stable)
  - If far from preferred zone: PE = high (wants to move there)
```

**Simple Explanation**: An agent far from their goal zone has high potential energy (like a ball at the top of a hill). They "want" to roll downhill to their preferred zone.

**Analogy**:
- Ball on hilltop = high PE, unstable → rolls down
- Agent far from preferred zone = high PE, unhappy → moves toward zone

**In your simulation**:
```python
# Simplified payoff system
def compute_potential_energy(agent):
    max_payoff = 10.0  # Maximum happiness
    current_payoff = agent.payoff

    PE = max_payoff - current_payoff
    return PE

# Total PE
Total_PE = sum(PE_i for all agents)
```

**What we can measure**:
- Does PE decrease as agents find their zones?
- What's the minimum PE the system can achieve?

---

**C. Interaction Energy (IE)** - Energy from Crowding

When agents are too close, they repel (repulsion forces). This costs energy!

```
IE = Σ Repulsion_Energy_ij for all pairs (i,j)

For each pair of nearby agents:
  distance = |position_i - position_j|

  if distance < d_safe:
    IE_ij = k * (d_safe - distance)²
  else:
    IE_ij = 0
```

**Simple Explanation**: Like springs being compressed, agents too close create "stored energy" from repulsion forces.

**What we can measure**:
- How much energy is stored in repulsion?
- Does the crowd spread out to minimize this?

---

### 2. Entropy - Measuring Disorder

Entropy is a measure of **disorder** or **uncertainty**. High entropy = chaotic, low entropy = organized.

#### **Spatial Entropy** - How Spread Out Are Agents?

**The Formula**:
```
H = -Σ p_i * log(p_i)

Where:
  p_i = probability of finding an agent in cell i
      = (number of agents in cell i) / (total agents)
```

**Simple Explanation**:
- If all agents cluster in one cell: H = low (ordered, predictable)
- If agents spread uniformly: H = high (disordered, random)

**Example**:
Imagine 10 agents and 10 cells:

**Low Entropy** (organized):
```
Cell:    1    2    3    4    5    6    7    8    9   10
Agents: 10    0    0    0    0    0    0    0    0    0

p_1 = 10/10 = 1.0, all others = 0
H = -1.0 * log(1.0) = 0 bits
```
All agents in one place → perfect order → H = 0

**High Entropy** (disordered):
```
Cell:    1    2    3    4    5    6    7    8    9   10
Agents:  1    1    1    1    1    1    1    1    1    1

p_i = 1/10 = 0.1 for all cells
H = -10 * (0.1 * log(0.1)) = 2.3 bits
```
Agents spread evenly → maximum disorder → H = max

**Why it matters**:
- Does entropy increase over time? (2nd Law of Thermodynamics)
- Do agent types cluster (low entropy) or mix (high entropy)?

---

#### **Type Mixing Entropy** - Are Agent Types Segregated?

Instead of spatial position, measure how mixed agent types are.

```
H_type = -Σ p_type * log(p_type)

Where:
  p_dancer = (# dancers) / (total agents)
  p_drinker = (# drinkers) / (total agents)
  p_wallflower = (# wallflowers) / (total agents)
```

**Example**:
- All dancers: H = 0 (no diversity)
- Equal mix: H = log(3) = 1.1 bits (maximum diversity)

**What we can measure**:
- Does type switching increase mixing entropy?
- Do agents segregate by type over time?

---

### 3. Temperature - Measuring "Agitation"

In thermodynamics, temperature measures average kinetic energy of particles.

#### **Crowd "Temperature"**:

```
T = (2/3) * <KE> / k_B

Where:
  <KE> = average kinetic energy per agent
  k_B = Boltzmann constant (or set to 1 for simplicity)

Simplified:
  T = average speed²
```

**Simple Explanation**: Temperature measures how "agitated" the crowd is. High T = lots of movement, low T = calm/settled.

**What we can measure**:
- Does temperature decrease over time (cooling)?
- What's the equilibrium temperature?
- Does temperature spike when agents switch types?

---

### 4. The Second Law of Thermodynamics

**The Law**: In a closed system, entropy always increases (or stays constant).

**For crowds**:
- Closed system = no agents enter/leave
- Entropy should increase as agents randomize their positions

**But wait!** Your agents have goals (goal forces pull them to zones). This creates **order**, which decreases entropy. This is like a refrigerator - it uses energy to create order (cooling).

**Research Question**: Does spatial entropy increase (agents spread out) or decrease (agents cluster in zones)?

---

## 🧪 Concrete Calculations

### 1. Energy Over Time

**Goal**: Plot total energy vs. time to see if system reaches equilibrium.

```python
def compute_kinetic_energy(agents, behavior):
    """Calculate total kinetic energy."""
    KE = 0.0
    for agent in agents:
        velocity = behavior.agent_velocities.get(agent.id, np.array([0, 0]))
        speed_squared = velocity[0]**2 + velocity[1]**2
        KE += 0.5 * speed_squared  # mass = 1
    return KE

def compute_potential_energy(agents):
    """Calculate total potential energy from dissatisfaction."""
    PE = 0.0
    max_payoff = 10.0
    for agent in agents:
        PE += (max_payoff - agent.payoff)
    return PE

def compute_interaction_energy(agents, d_safe=1.5, k=5.0):
    """Calculate interaction energy from repulsion."""
    IE = 0.0
    for i, agent1 in enumerate(agents):
        x1, y1 = agent1.get_position()
        for agent2 in agents[i+1:]:
            x2, y2 = agent2.get_position()
            distance = np.sqrt((x2-x1)**2 + (y2-y1)**2)

            if distance < d_safe:
                IE += 0.5 * k * (d_safe - distance)**2
    return IE

# Over time
times = []
KE_history = []
PE_history = []
IE_history = []

for timestep in simulation:
    KE = compute_kinetic_energy(agents, behavior)
    PE = compute_potential_energy(agents)
    IE = compute_interaction_energy(agents)

    Total_E = KE + PE + IE

    times.append(current_time)
    KE_history.append(KE)
    PE_history.append(PE)
    IE_history.append(IE)

# Plot
plt.plot(times, KE_history, label='Kinetic')
plt.plot(times, PE_history, label='Potential')
plt.plot(times, IE_history, label='Interaction')
plt.plot(times, np.array(KE_history) + np.array(PE_history) + np.array(IE_history),
         label='Total', linewidth=2)
plt.xlabel('Time (s)')
plt.ylabel('Energy (arbitrary units)')
plt.legend()
plt.title('Energy Evolution Over Time')
plt.show()
```

**Expected Result**:
- KE decreases (agents slow down)
- PE decreases (agents reach preferred zones)
- Total energy decreases → system reaches low-energy equilibrium

---

### 2. Spatial Entropy Over Time

**Goal**: Measure if agents become more or less spatially organized.

```python
def compute_spatial_entropy(agents, grid_resolution=0.5, env_width=30, env_height=20):
    """Calculate spatial entropy of agent distribution."""
    # Create grid
    nx = int(env_width / grid_resolution)
    ny = int(env_height / grid_resolution)

    # Count agents per cell
    counts = np.zeros((nx, ny))
    for agent in agents:
        x, y = agent.get_position()
        i = int(x / grid_resolution)
        j = int(y / grid_resolution)
        if 0 <= i < nx and 0 <= j < ny:
            counts[i, j] += 1

    # Convert to probabilities
    total = len(agents)
    probabilities = counts.flatten() / total

    # Remove zeros (log(0) is undefined)
    probabilities = probabilities[probabilities > 0]

    # Shannon entropy
    H = -np.sum(probabilities * np.log2(probabilities))

    return H

# Over time
entropy_history = []

for timestep in simulation:
    H = compute_spatial_entropy(agents)
    entropy_history.append(H)

# Plot
plt.plot(times, entropy_history)
plt.xlabel('Time (s)')
plt.ylabel('Spatial Entropy (bits)')
plt.title('Spatial Entropy Over Time')
plt.axhline(y=np.log2(nx*ny), color='r', linestyle='--',
            label='Maximum entropy (uniform distribution)')
plt.legend()
plt.show()
```

**Expected Result**:
- **Entropy decreases**: Agents cluster in preferred zones (order from chaos)
- **Entropy increases**: Agents spread out uniformly (chaos from order)
- **Steady state**: Entropy stabilizes at some value

---

### 3. Temperature ("Agitation") Over Time

**Goal**: Measure average "thermal energy" of agents.

```python
def compute_temperature(agents, behavior):
    """Calculate crowd temperature (average kinetic energy)."""
    total_KE = 0.0
    for agent in agents:
        velocity = behavior.agent_velocities.get(agent.id, np.array([0, 0]))
        speed_squared = velocity[0]**2 + velocity[1]**2
        total_KE += 0.5 * speed_squared

    # Temperature = average KE per agent
    T = total_KE / len(agents)
    return T

# Over time
temperature_history = []

for timestep in simulation:
    T = compute_temperature(agents, behavior)
    temperature_history.append(T)

# Plot
plt.plot(times, temperature_history)
plt.xlabel('Time (s)')
plt.ylabel('Temperature (energy units)')
plt.title('Crowd "Temperature" Over Time (Cooling Curve)')
plt.show()
```

**Expected Result**:
- **Temperature decreases** ("cooling") - agents settle down
- **Temperature spikes** when agents switch types (sudden movement)
- **Equilibrium temperature** > 0 (agents always have some random motion)

---

### 4. Boltzmann Distribution - Do Agents Follow Statistical Mechanics?

In equilibrium, particle energies follow a **Boltzmann distribution**:

```
P(E) ∝ exp(-E / kT)

Probability of having energy E decreases exponentially with E
```

**Test**: Do agent speeds follow this distribution?

```python
def test_boltzmann_distribution(agents, behavior, T):
    """Test if agent speed distribution matches Boltzmann."""
    speeds = []
    for agent in agents:
        velocity = behavior.agent_velocities.get(agent.id, np.array([0, 0]))
        speed = np.sqrt(velocity[0]**2 + velocity[1]**2)
        speeds.append(speed)

    speeds = np.array(speeds)
    energies = 0.5 * speeds**2  # KE = 0.5 * v²

    # Histogram of energies
    hist, bin_edges = np.histogram(energies, bins=20, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # Theoretical Boltzmann distribution
    if T > 0:
        boltzmann = (1/T) * np.exp(-bin_centers / T)
        boltzmann /= np.sum(boltzmann) * (bin_edges[1] - bin_edges[0])  # Normalize

    # Plot
    plt.bar(bin_centers, hist, width=bin_edges[1]-bin_edges[0],
            alpha=0.6, label='Observed')
    plt.plot(bin_centers, boltzmann, 'r-', linewidth=2,
             label='Boltzmann distribution')
    plt.xlabel('Kinetic Energy')
    plt.ylabel('Probability Density')
    plt.title('Energy Distribution vs. Boltzmann')
    plt.legend()
    plt.show()
```

**Expected Result**:
- If agents behave like gas particles → match Boltzmann
- If not → crowd dynamics are different from thermal equilibrium

---

### 5. Free Energy and Equilibrium

In thermodynamics, systems minimize **Helmholtz free energy**:

```
F = E - T*S

Where:
  E = total energy
  T = temperature
  S = entropy
```

**At equilibrium**: F is minimized (system finds balance between low energy and high entropy).

**For crowds**:
```python
def compute_free_energy(agents, behavior, grid_resolution=0.5):
    """Calculate Helmholtz free energy."""
    # Total energy
    KE = compute_kinetic_energy(agents, behavior)
    PE = compute_potential_energy(agents)
    IE = compute_interaction_energy(agents)
    E = KE + PE + IE

    # Temperature
    T = compute_temperature(agents, behavior)

    # Entropy
    S = compute_spatial_entropy(agents, grid_resolution)

    # Free energy
    F = E - T * S

    return F, E, T, S

# Over time
free_energy_history = []

for timestep in simulation:
    F, E, T, S = compute_free_energy(agents, behavior)
    free_energy_history.append(F)

# Plot
plt.plot(times, free_energy_history)
plt.xlabel('Time (s)')
plt.ylabel('Free Energy F = E - TS')
plt.title('Free Energy Minimization')
plt.show()
```

**Expected Result**:
- **F decreases** over time → system evolves toward equilibrium
- **F stabilizes** → equilibrium reached

---

## 📊 Advanced Analysis: Phase Transitions

### Can Crowds Undergo "Phase Changes"?

Like water freezing (liquid → solid), can crowds transition between states?

#### Possible "Phases":

1. **Gas Phase**: Agents spread out, high entropy, high temperature (chaos)
2. **Liquid Phase**: Agents flow smoothly, moderate density (organized movement)
3. **Solid Phase**: Agents locked in place, low entropy, low temperature (static clusters)

#### **Order Parameter**: Measure of "solidness"

```python
def compute_order_parameter(agents):
    """Measure clustering (0 = gas, 1 = solid)."""
    # Calculate variance of spatial distribution
    positions = np.array([agent.get_position() for agent in agents])
    variance = np.var(positions, axis=0).sum()

    # Low variance = tightly clustered (solid)
    # High variance = spread out (gas)

    # Normalize
    max_variance = (30**2 + 20**2) / 12  # Uniform distribution variance
    order_parameter = 1 - (variance / max_variance)

    return order_parameter
```

**Hypothesis**: As density increases, crowd transitions from gas → liquid → solid.

**Test**: Run simulations with different agent counts (100, 200, 300, 500) and measure order parameter.

---

## 🎯 Implementation Checklist

### Data to Collect:
- [x] Agent positions (already have)
- [x] Agent velocities (already have)
- [x] Agent payoffs (already have)
- [ ] Compute energies (KE, PE, IE) at each timestep
- [ ] Compute entropy (spatial, type mixing) at each timestep
- [ ] Compute temperature at each timestep

### Analysis Scripts:
1. `7_energy_analysis.py` - Compute and plot energy over time
2. `8_entropy_analysis.py` - Compute and plot entropy over time
3. `9_temperature_analysis.py` - Compute temperature and test Boltzmann distribution
4. `10_free_energy.py` - Compute free energy and check minimization

---

## 📈 Expected Discoveries

### 1. Energy Minimization ✅
Your simulation should show:
- Decreasing total energy over time
- KE drops as agents settle
- PE drops as agents reach preferred zones
- System reaches low-energy equilibrium

### 2. Entropy Behavior ⚠️
**Paradox**:
- 2nd Law says entropy should increase
- But goal forces create order (entropy decreases!)

**Resolution**: Your system is NOT closed - goal forces act like an external field imposing order.

### 3. "Cooling" ❄️
- Temperature decreases (crowd "cools down")
- Spikes when agents switch types (energy injection)
- Equilibrium temperature reflects steady-state motion

### 4. Non-Equilibrium Thermodynamics 🔥
Your crowd is a **driven system** (goal forces constantly push it), not in thermal equilibrium. This makes it more interesting!

---

## 🏆 Why This Is Portfolio-Worthy

### Demonstrates:
1. **Statistical mechanics concepts** applied to non-physical system
2. **Energy conservation** and thermodynamic laws
3. **Entropy** and information theory
4. **Phase transitions** and critical phenomena
5. **Cross-disciplinary thinking** (physics → social systems)

### Novelty:
- Crowds as thermodynamic systems is unconventional
- Quantitative test of 2nd Law in agent-based model
- Bridges computer science, physics, and data science

Want me to implement the energy/entropy analysis scripts?
