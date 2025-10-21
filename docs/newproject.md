 
# Implementation Guide 1 – Force-Based Movement

This method treats movement as a sum of vectors (goal, repulsion, momentum).  
Agents do not explicitly maximize payoff; instead, their position updates are physics-like.

---

## Step 1 – Define Inputs
- Agent position `x_t`
- Previous velocity `v_{t-1}`
- Target zone (gives direction `ĝ`)
- Nearest neighbor distance `d_min` and direction `n̂`

---

## Step 2 – Compute Components
1. **Goal vector**  
```

v\_goal = k\_g \* ĝ

```
2. **Repulsion vector** (active only if too close)  
```

if d\_min < d\_safe:
v\_rep = η \* (d\_safe - d\_min)^p \* n̂
else:
v\_rep = (0,0)

```
3. **Momentum vector**  
```

v\_mom = β \* v\_{t-1}

```

---

## Step 3 – Combine and Normalize
```

v\_t\* = w\_g*v\_goal + w\_r*v\_rep + w\_m*v\_mom
v\_t = clamp\_to\_max\_speed(v\_t*)

```

---

## Step 4 – Update Position
```

x\_{t+1} = x\_t + v\_t \* Δt

```

---

## Key Features
- Intuitive, physics-like dynamics.  
- Agents drift smoothly and avoid collisions.  
- Zone preferences encoded via `ĝ`.  
- Repulsion works locally, preventing overlap.

---

```

---

```markdown
# Implementation Guide 2 – Pure Payoff-Based Movement

This method stays inside the payoff framework.  
Movement decisions are based on maximizing payoff, not summing forces.

---

## Step 1 – Define Payoff Function
For an agent at position `x` with type `T`, previous velocity `v_{t-1}`:

```

P(x, T, v\_{t-1}) = P\_zone(T, zone(x))
\+ P\_crowd(d\_min(x))
\+ P\_momentum(v\_{t-1})

```

- `P_zone`: baseline payoff (e.g. dancer +10 on dancefloor).  
- `P_crowd(d_min)`: penalty if nearest neighbor is too close:  
```

P\_crowd(d\_min) = -λ \* max(0, d\_safe - d\_min)^p

```
- `P_momentum`: small bonus for continuing in last direction:  
```

P\_momentum(v\_{t-1}, candidate\_dir) = μ \* cos(angle(candidate\_dir, v\_{t-1}))

```

---

## Step 2 – Candidate Directions
- Around each agent, sample K directions (e.g. N, S, E, W, diagonals).  
- For each candidate step:  
- Estimate new position.  
- Evaluate `P(new_position, T, v_{t-1})`.

---

## Step 3 – Select Direction
- Choose the direction with **maximum payoff**.  
- Normalize velocity to fixed speed.  

---

## Step 4 – Update
```

x\_{t+1} = x\_t + v\_best \* Δt
v\_{t}   = v\_best

```

---

## Key Features
- Entirely payoff-driven (no external forces).  
- Agents spread because crowded areas lower payoff.  
- Momentum prevents freezing in local optima.  
- Easy to extend with new payoff terms (e.g., social bonus, queue penalty).
```

---
