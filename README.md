# Nightclub Crowd Simulation

> **A physics-based multi-agent simulation modeling crowd dynamics in entertainment venues using force-based movement and thermodynamic principles**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Overview

This project implements a sophisticated agent-based simulation of crowd behavior in a nightclub environment. Unlike traditional pathfinding approaches, agents move using **physics-based force dynamics** similar to fluid flow, creating emergent and realistic crowd patterns.

### Key Features

- **Force-Based Movement System** - Agents move via vector sum of goal attraction, repulsion, momentum, flow-following, and group cohesion forces
- **Social Group Dynamics** - Agents form groups (2-5 members) that move together with spring-like cohesion
- **Behavioral Type Switching** - Agents dynamically change preferences (dancer → drinker → wallflower) with group voting
- **Comprehensive Analysis Tools** - Fluid dynamics (divergence, vorticity, streamlines) and thermodynamics (energy, entropy, temperature)
- **Real-Time Visualization** - Matplotlib-based animation with live statistics

### Agent Types

| Type | Proportion | Preferred Zone | Behavior |
|------|-----------|----------------|----------|
| **Dancers** | 70% | Dance Floor | High-energy, attracted to DJ booth based on "gaina" level |
| **Drinkers** | 15% | Bar Area | Social, prefer bar zone |
| **Wallflowers** | 15% | Quiet Areas | Low-energy, prefer smoking area or edges |

## Installation

### Requirements

- Python 3.8+
- NumPy >= 1.24.0
- Matplotlib >= 3.7.0
- Shapely >= 2.0.0

### Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/nightclub-crowd-simulation.git
cd nightclub-crowd-simulation

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

### Run Basic Simulation

```bash
python force_simulation.py
```

Choose visualization mode:
1. **Real-time animated simulation** - Watch agents move in real-time
2. **Step-by-step manual simulation** - Advance frame-by-frame

### Run Analysis Pipeline

```bash
# Collect simulation data
python analysis/1_data_collection.py

# Generate fluid dynamics analysis
python analysis/2_velocity_field.py
python analysis/3_divergence.py
python analysis/4_vorticity.py
python analysis/6_streamlines.py

# Generate thermodynamics analysis
python analysis/7_energy_analysis.py
python analysis/8_entropy_analysis.py
python analysis/9_temperature_analysis.py
```

## Project Structure

```
nightclub-simulation/
├── force_simulation.py       # Main simulation entry point
├── config.py                 # Configuration parameters
├── environment.py            # Nightclub layout and zones
├── agents.py                 # Agent data structures and initialization
├── force_behavior.py         # Force-based movement system
├── visualization.py          # Real-time plotting
│
├── analysis/                 # Analysis scripts
│   ├── 1_data_collection.py      # Collect simulation data
│   ├── 2_velocity_field.py       # Velocity field visualization
│   ├── 3_divergence.py           # Flow divergence (sources/sinks)
│   ├── 4_vorticity.py            # Rotational flow patterns
│   ├── 5_density_field.py        # Crowd density maps
│   ├── 6_streamlines.py          # Flow streamlines
│   ├── 7_energy_analysis.py      # Kinetic/potential energy
│   ├── 8_entropy_analysis.py     # Spatial entropy
│   └── 9_temperature_analysis.py # Crowd "temperature"
│
└── results/                  # Generated outputs (created on first run)
    ├── figures/              # Visualization plots
    └── data/                 # Simulation data
```

## Physics & Mathematics

### Force-Based Movement Model

Each agent's velocity is computed as a weighted sum of force vectors:

```
v_t = w_g*(F_goal + F_dj + F_flow + F_group) + w_r*(F_repulsion + F_wall) + w_m*F_momentum
```

**Force Components:**

| Force | Description | Formula |
|-------|-------------|---------|
| **Goal** | Attraction to preferred zone | `F_g = k_g * direction_to_target` |
| **Repulsion** | Personal space from agents | `F_r = η * (d_safe - d)^p * direction_away` |
| **Wall Repulsion** | Avoid boundaries | `F_w = η_w * (d_wall - d)^p * direction_inward` |
| **DJ Attraction** | Dancers → DJ booth | `F_dj = k_dj * gaina_level * direction_to_dj` |
| **Flow Following** | Follow moving agents | `F_f = k_f * alignment * direction_to_leader` |
| **Group Cohesion** | Stay with group | `F_gc = k_gc * (d - d_target) * direction_to_center` |
| **Momentum** | Velocity persistence | `F_m = β * v_{t-1}` |

### Key Parameters

```python
MAX_SPEED = 2.0              # Maximum agent speed (m/s)
K_G = 2.0                    # Goal force strength
ETA = 5.0                    # Repulsion strength
D_SAFE = 1.5                 # Personal space radius (m)
BETA = 1.0                   # Momentum coefficient
W_G, W_R, W_M = 0.6, 0.3, 0.1  # Force weights
```

## Analysis Results

### Fluid Dynamics

The simulation models crowds as a continuous fluid field, enabling classical fluid dynamics analysis:

- **Velocity Field** - Vector field showing crowd flow patterns
- **Divergence** (∇·v) - Detects crowd compression/expansion (mean: -0.054 1/s → compressible flow)
- **Vorticity** (∇×v) - Identifies rotational patterns (~69 vortices/timestep)
- **Streamlines** - Trace particle trajectories through the crowd

**Key Finding:** Crowds exhibit compressible flow with strong clustering in preferred zones, unlike incompressible fluids.

### Thermodynamics

Treating agents as particles in a thermodynamic system:

- **Energy Minimization** - Total energy decreases by 9.2% as system reaches equilibrium
- **Entropy Increase** - Spatial entropy increases by 5.4%, consistent with 2nd Law of Thermodynamics
- **Temperature Rise** - Crowd "temperature" (avg kinetic energy) increases due to type switching
- **Non-Thermal Equilibrium** - Energy distribution does NOT follow Boltzmann (agents have goals, not random motion)

**Key Finding:** The system is a driven (non-equilibrium) thermodynamic system, not a thermal gas.

## Configuration

Edit `config.py` to customize simulation parameters:

```python
# Population
TOTAL_AGENTS = 300
DANCER_PROPORTION = 0.70
DRINKER_PROPORTION = 0.15
WALLFLOWER_PROPORTION = 0.15

# Movement
MAX_SPEED = 2.0
TYPE_SWITCH_PROBABILITY = 0.0025

# Forces
K_G = 2.0      # Goal force
ETA = 5.0      # Repulsion force
BETA = 1.0     # Momentum
D_SAFE = 1.5   # Personal space

# Groups
GROUP_PROPORTION = 0.6
MIN_GROUP_SIZE = 2
MAX_GROUP_SIZE = 5
```

## Advanced Usage

### Custom Environment Layout

Modify zones in `environment.py`:

```python
zones_data = [
    {
        'id': 'custom_zone',
        'role': 'lounge',
        'coords': [(x1, y1), (x2, y2), (x3, y3), (x4, y4)]
    }
]
```

### Custom Agent Behavior

Extend `ForceBehavior` class in `force_behavior.py`:

```python
def _compute_custom_force(self, agent: Agent) -> np.ndarray:
    """Add your custom force component."""
    # Your force calculation
    return force_vector
```

## Technical Highlights

### Architecture
- **Modular Design** - Separate modules for environment, agents, behavior, visualization
- **Configurable Parameters** - Centralized configuration system
- **Extensible Forces** - Easy to add new force components
- **Data Collection** - Built-in statistics tracking and export

### Performance
- Handles 300+ agents in real-time (60 FPS)
- O(n²) neighbor search (suitable for small-medium crowds)
- Optimized collision detection with early termination

### Validation
- Zone placement validation (no overlaps)
- Agent position validation (always in valid zones)
- Energy conservation checks
- Statistical analysis against theoretical models

## Future Enhancements

- [ ] Spatial hashing for O(n) neighbor search (scale to 1000+ agents)
- [ ] GPU acceleration (CUDA/PyTorch)
- [ ] Machine learning for agent type classification
- [ ] Reinforcement learning for optimal navigation
- [ ] Interactive web dashboard (React + WebGL)
- [ ] Multi-level venues (stairs, elevators)
- [ ] Dynamic environment (zone capacity limits, moving obstacles)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines (optional).

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Inspired by social force models (Helbing et al.)
- Fluid dynamics analysis techniques from computational physics
- Statistical mechanics principles from Boltzmann and Gibbs

## Citation

If you use this code in your research, please cite:

```bibtex
@software{nightclub_simulation,
  author = {Your Name},
  title = {Nightclub Crowd Simulation: Physics-Based Multi-Agent Modeling},
  year = {2025},
  url = {https://github.com/YOUR_USERNAME/nightclub-crowd-simulation}
}
```

## Contact

- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- Email: your.email@example.com

---

**Made with Python, NumPy, and Matplotlib**
