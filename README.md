# Nightclub Simulation - Step 1 Complete

## Overview
This project implements a multi-agent simulation of a nightclub environment following a four-step modular approach. **Step 1 (Environment Setup)** has been completed with full visual display capabilities.

## Project Structure
```
modellazione 2/
├── config.py              # Configuration parameters and constants
├── environment.py          # Environment module (zones, connections, validation)
├── visualization.py        # Visual display system
├── test_step1.py          # Comprehensive test suite for Step 1
├── demo_step1.py          # Demo script with visualization
├── requirements.txt       # Python dependencies
├── projectguide.md        # Implementation rules and guidelines
└── README.md              # This file
```

## Step 1: Environment Setup ✓ COMPLETE

### Features Implemented
- **Modular Design**: Clean separation between environment, visualization, and configuration
- **Zone Data Structure**: Each zone has `id`, `role`, and `polygon` (using Shapely geometry)
- **Connection Data Structure**: Each connection has `from_zone`, `to_zone`, `type`, and `width`
- **Validation System**: Comprehensive checks for zone overlaps, bounds, and connection validity
- **Visual Display**: Full matplotlib-based visualization with colors, legends, and agent display
- **Nightclub Layout**: Complete 5-zone layout with realistic connections

### Nightclub Layout
The simplified environment includes:
- **Dance Floor** (center): Main dancing area
- **DJ Booth** (front): DJ performance area
- **Bar** (behind dance floor): Drinking area
- **Smoking Area** (left of dance floor): Designated smoking zone
- **Bathrooms** (right of dance floor): Utility area

### Zone Types & Colors
- 🔴 **Dance**: Red - High-energy dancing area
- 🟡 **DJ**: Gold - DJ booth and equipment
- 🔵 **Bar**: Teal - Drinking and socializing
- 🟢 **Smoking**: Green - Smoking area
- 🟣 **Bathroom**: Purple - Utility areas

### Connection Types
- **Direct**: Green solid lines - Main pathways (width: 2-4m)
- **Corridor**: Blue dashed lines - Secondary pathways (width: 1.5-2m)
- **Restricted**: Red dotted lines - Limited access (width: 1m)

## Installation & Usage

### Dependencies
```bash
pip install -r requirements.txt
```

Required packages:
- matplotlib >= 3.7.0
- numpy >= 1.24.0
- shapely >= 2.0.0

### Running the Demo
```bash
# Full test suite (interactive)
python test_step1.py

# Quick demo with visualization
python demo_step1.py
```

### Output
- Console validation results
- `nightclub_layout.png` - Visual layout with sample agents

## Key Design Principles

1. **Modularity**: Each component (environment, visualization, config) is separate
2. **Extensibility**: Easy to add new zones, connections, and agent types
3. **Validation**: Robust error checking for environment consistency
4. **Reproducibility**: Fixed random seed for consistent results
5. **Clean Code**: Comprehensive docstrings and type hints

## Environment API

### Environment Class
```python
env = Environment(width=30.0, height=20.0)
errors = env.validate()                    # Check environment validity
zone = env.get_zone_by_point(x, y)        # Find zone containing point
connected = env.get_connected_zones(id)    # Get connected zones
pos = env.get_random_position_in_zone(id) # Random position in zone
```

### Zone Class
```python
zone.contains_point(x, y)  # Check if point is inside
zone.get_center()          # Get zone center coordinates
zone.get_area()            # Get zone area in m²
```

## Validation Results

✅ **All validation tests pass:**
- No zone overlaps
- All zones within environment bounds
- All connections link valid zones
- All zone roles are valid types
- All connection types are valid
- All polygons are geometrically valid

## Step 2: Agent Initialization ✓ COMPLETE

### Features Implemented
- **Agent Data Structure**: id, position, gender, smoker, type, payoff
- **Three Agent Types**: Dancer (50%), Drinker (35%), Wallflower (15%)
- **Payoff System**: Agents receive rewards based on type and current zone
- **Crowded Population**: 300 agents for realistic crowded simulation
- **Smart Placement**: Agents placed in zones matching their preferences
- **Deterministic Initialization**: Reproducible with random seed
- **Full Validation**: All agents guaranteed to be in valid zones

### Agent Types & Payoff Logic
- **Dancers**: High payoff (10.0) on dance floor, moderate elsewhere
- **Drinkers**: High payoff (10.0) at bar, moderate on dance floor
- **Wallflowers**: Prefer quieter areas (smoking/bathroom), avoid center of dance floor

### Population Statistics
- **300 total agents** creating crowded atmosphere
- **Gender distribution**: ~52% female, 48% male
- **Smokers**: ~20% of population
- **Zone density**: Dance floor (1.9 agents/m²), Bar (2.5 agents/m²)

## Step 3: Agent Behavior (Individual) ✓ COMPLETE

### Features Implemented
- **Type Switching**: Stochastic type changes based on payoff and probability
- **Movement System**: Agents move toward zones matching their preferred type
- **Continuous Payoff Monitoring**: Real-time calculation and tracking of agent satisfaction
- **Real-time Visual Simulation**: Animated display showing agent movement over time
- **Smart Behavior**: Agents switch types when unhappy with current payoff

### Behavior Mechanics
- **Type switching probability**: ~1% per time step, higher when unhappy (payoff < 3.0)
- **Movement speed**: 2.0 meters per time step toward preferred zones
- **Payoff system**: Continuously calculated based on agent type and current zone
- **Zone preferences**:
  - Dancers → Dance floor (payoff 10.0)
  - Drinkers → Bar (payoff 10.0)
  - Wallflowers → Smoking/Bathroom areas (payoff 8.0)

### Real-time Animation
- **Not static PNG**: Live animated matplotlib window showing movement
- **Visual feedback**: See agents move, change colors when switching types
- **Statistics display**: Real-time payoff and unhappiness tracking
- **Interactive**: Close window to stop, adjustable animation speed

### Usage
```bash
# Full animated simulation
python simulation.py

# Step 3 demo
python demo_step3.py

# Complete test suite
python test_step3.py
```

## Part 2: Density-Based Payoff System ✓ COMPLETE

### Features Implemented
- **Local Density Computation**: Agents count neighbors within configurable radius
- **Density-Aware Payoffs**: Base payoff reduced by quadratic penalty (payoff = base - α × density²)
- **Natural Spreading**: Agents avoid crowded areas while staying in preferred zones
- **Payoff-Based Movement**: 8-direction sampling, move toward highest payoff
- **No Artificial Forces**: Pure payoff-driven behavior, no collision avoidance

### Density System Mechanics
- **Quadratic penalty formula**: `payoff = base_payoff - α × density²`
- **Density radius**: 1.0-1.2 meters for neighbor counting
- **Penalty factor (α)**: 0.3-0.5 (lower due to quadratic amplification)
- **Base payoffs**: Dancers (10.0 on dance floor), Drinkers (10.0 at bar), Wallflowers (10.0 in quiet areas)
- **Movement sampling**: 8 evenly-spaced directions evaluated per time step
- **Smart movement**: Aggressive movement when payoff ≤ 0, conservative when satisfied

### Expected Results ✅ Achieved
- **Zone preference maintained**: Dancers cluster in dance area, drinkers at bar
- **Natural spreading**: Within zones, agents spread out instead of clustering at center
- **Smooth movement**: Payoff-driven behavior with no artificial collision rules
- **Density reduction**: Average density decreases over time as agents spread
- **Payoff improvement**: Agents find better positions balancing zone preference and density

### Real-time Visualization
- **Live density tracking**: See density values and spreading in real-time
- **Payoff monitoring**: Continuous display of average payoff and unhappy agents
- **Zone statistics**: Real-time occupancy and density by zone
- **Smooth animation**: Watch natural spreading behavior emerge

### Usage
```bash
# Density-based animated simulation
python density_simulation.py

# Part 2 demo
python demo_density.py

# Complete test suite
python test_density.py
```

## Next Steps

**Future Extensions**
- Group dynamics and social behaviors
- Lane formation in corridors
- Game theory interactions
- Advanced crowd dynamics

The simulation now features intelligent density-aware agents that naturally spread out while maintaining zone preferences!