# Implementation Rules for the Four-Step Plan

These rules ensure that the simulation structure is clean, modular, and testable.  
They apply to **Phase 1–4** of the basic implementation.

---

## General Rules
1. Keep each step separate (environment, agent initialization, behavior, simulation loop).  
2. No shortcuts: do not mix agent logic into environment definitions.  
3. Every object (zone, agent) must have a clear and minimal data structure.  
4. Code must be written so that later extensions (groups, lanes, game theory) can be added without rewriting the base.  

---

## Step 1 – Environment Setup
- Define the nightclub layout only once, inside a dedicated module.  
- Each zone must have: `id`, `role`, `polygon`.  
- Each connection must have: `from`, `to`, `type`, `width`.  
- Write a validation routine to check that:
  - Zones do not overlap unintentionally.  
  - Connections link valid zones.  
  - Bounds of the hall are respected.  

---

## Step 2 – Agent Initialization
- Agents are stored as simple objects with attributes: `id`, `position`, `gender`, `smoker`, `type`.  
- Assign initial types with clear ratios (e.g., % dancers, % drinkers).  
- Place agents randomly in valid zones, never outside boundaries.  
- Keep initialization deterministic with a random seed for reproducibility.  

---

## Step 3 – Agent Behavior (Individual)
- Each type must have a payoff function depending on zone attributes.  
- Switching type is stochastic: controlled by a probability per time step.  
- When type changes, the target zone must be updated immediately.  
- Movement toward the target zone must be consistent with environment boundaries.  

---

## Step 4 – Simulation Loop
- Time advances in discrete steps; the step size must be fixed.  
- At each step:
  - Update types (apply mood-based switching rule).  
  - Update positions (move toward target zones).  
  - Apply density constraints (slow down in crowded areas).  
- After each step, log state variables:
  - Positions of all agents.  
  - Occupancy counts per zone.  
  - Distribution of agent types.  

---



part 2

# Implementation Guide: Density-Based Payoff System

This guide explains how to implement density-aware payoffs so that agents spread out naturally.  
Agents move **only according to payoff values**, no extra collision-avoidance forces are used.  

---

## Step 1 – Compute Local Density

For each agent `i` at position `(x_i, y_i)`:

1. Define a search radius `r_density` (e.g. 1.0 meter).  
2. Count neighbors:
   neighbors_i = number of agents j where distance(i, j) < r_density and j ≠ i
3. Optionally normalize by area:
    density_i = neighbors_i / (π · r_density²)

Otherwise, just use `neighbors_i` directly.

---

## Step 2 – Define Base Payoff per Type

Assign base payoffs depending on **zone** and **agent type**:

- **Dancer**
- Dancefloor: `+10`
- Other zones: `0`

- **Drinker**
- Bar: `+10`
- Other zones: `0`

- **Wallflower**
- Edges of dancefloor / corridors: `+10`
- Other zones: `0`

---

## Step 3 – Apply Density Penalty

For each agent:
    payoff_i = base_payoff(zone_i, type_i) – α · density_i

- `α` = penalty factor (e.g. 1.0).  
- High density reduces payoff, making agents seek less crowded areas.  

---

## Step 4 – Movement Decision

1. Around each agent, sample several candidate directions (e.g. N, S, E, W, or random angles).  
2. For each direction:
   - Estimate the payoff at a small step forward (check which zone it leads into + compute density there).  
3. Select the direction with the **highest payoff**.  
4. Update the agent’s position in that direction.  

---

## Step 5 – Type Switching

- With small probability `p_change` at each timestep, an agent switches type.  
- After switching, recompute `base_payoff` using the new type.  
- Density penalty always applies regardless of type.  

---

## Step 6 – Simulation Loop Integration

At each timestep:

1. For each agent:
   - Compute local density.  
   - Compute payoff with penalty.  
   - Check if type switching occurs.  
   - Decide new movement direction (maximize payoff).  
   - Update position.  
2. Log:
   - Average payoff across all agents.  
   - Distribution of agents per zone.  
   - Number of “unhappy” agents (payoff ≤ 0).  

---

## Expected Result

- Dancers still cluster in dance zone, drinkers at bar, wallflowers at edges.  
- Within each zone, agents **spread out** instead of collapsing to the center.  
- Movement remains smooth and payoff-driven, with no artificial collision rules.  




## Clean Code Rules
1. **Modularity**:  
   - Separate modules for environment, agents, simulation loop.  
   - No cross-dependencies beyond what is needed.  

2. **Testing**:  
   - Write tests for environment consistency.  
   - Write tests for agent initialization (all inside valid zones).  
   - Write tests for simulation loop (agents move, type switching works).  

3. **Documentation**:  
   - Each function has a docstring with input/output description.  
   - Each module has a header with its purpose.  

4. **Extensibility**:  
   - Allow new types, new zones, and new payoff rules without breaking the system.  
   - Use constants or configuration files instead of hard-coded numbers.  
