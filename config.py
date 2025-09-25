"""Configuration file for simulation parameters."""

# Random seed for reproducibility
RANDOM_SEED = 42

# Simulation parameters
TIME_STEP = 0.1
MAX_SIMULATION_TIME = 100.0

# Visualization parameters
FIGURE_SIZE = (12, 8)
ZONE_COLORS = {
    'dance': '#FF6B6B',      # Red for dance floor
    'bar': '#4ECDC4',        # Teal for bar
    'smoking': '#96CEB4',    # Green for smoking area
    'bathroom': '#DDA0DD',   # Purple for bathroom
    'dj': '#FFD700',         # Gold for DJ booth
}

# Zone type definitions
ZONE_TYPES = ['dance', 'bar', 'smoking', 'bathroom', 'dj']

# Connection types
CONNECTION_TYPES = ['corridor', 'direct', 'restricted']