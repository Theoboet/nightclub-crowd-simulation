# Simulation Results

This directory contains outputs from simulation runs and analysis scripts.

## Directory Contents

### Data Files (.pkl)

Pickle files containing simulation data for analysis:

- **`simulation_data.pkl`** - Raw simulation data (agent positions, velocities, types over time)
- **`velocity_fields.pkl`** - Computed velocity field grids for all timesteps
- **`divergence_fields.pkl`** - Divergence field data (∇·v) showing flow compression/expansion
- **`vorticity_fields.pkl`** - Vorticity field data (∇×v) showing rotational patterns
- **`density_fields.pkl`** - Crowd density maps (agents per m²)
- **`streamlines.pkl`** - Computed streamline trajectories
- **`energy_data.pkl`** - Energy analysis (kinetic, potential, interaction)
- **`entropy_data.pkl`** - Entropy measurements (spatial, type mixing)
- **`temperature_data.pkl`** - Crowd "temperature" (average kinetic energy)

### Visualization Files (.png)

Example visualization outputs:

- **`velocity_field_t30.0s.png`** - Velocity vector field snapshot at t=30s
- **`divergence_field_t30.0s.png`** - Divergence heat map at t=30s
- **`vorticity_field_t30.0s.png`** - Vorticity heat map at t=30s
- **`streamlines_t33.2s.png`** - Flow streamlines at t=33.2s

## Regenerating Results

To regenerate all analysis results:

```bash
# 1. Collect fresh simulation data
python analysis/1_data_collection.py

# 2. Run fluid dynamics analysis
python analysis/2_velocity_field.py
python analysis/3_divergence.py
python analysis/4_vorticity.py
python analysis/5_density_field.py
python analysis/6_streamlines.py

# 3. Run thermodynamics analysis
python analysis/7_energy_analysis.py
python analysis/8_entropy_analysis.py
python analysis/9_temperature_analysis.py
```

## File Sizes

Note: Some data files are large (10-45 MB each). Consider adding to `.gitignore` if pushing to GitHub with storage limits.

## Key Findings

Based on the analysis data in this directory:

### Fluid Dynamics
- **Compressible Flow**: Mean divergence = -0.054 1/s (crowds compress, unlike incompressible fluids)
- **High Vorticity**: ~69 vortices/timestep on average (42% rotational flow)
- **Short Streamlines**: 98.6% < 1m (agents reach goals quickly and settle)
- **Extreme Density**: Mean 4.29 people/m², peak 12.5 people/m²

### Thermodynamics
- **Energy Minimization**: -9.2% decrease over time
- **Entropy Increase**: +5.4% spatial, +22.0% type mixing (2nd Law confirmed)
- **Temperature Rise**: 0 → 0.63 (driven system, not cooling)
- **Non-Boltzmann**: Energy distribution does NOT follow thermal equilibrium

## Visualization Gallery

Add your best visualizations here to showcase in the README!

### Suggested Additions
- GIF of full simulation run
- Side-by-side comparison plots
- Time-lapse of density evolution
- 3D visualization of energy landscape
