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

# ============================================================================
# AGENT PARAMETERS
# ============================================================================

# --- Population ---
TOTAL_AGENTS = 300                 # Total number of agents in simulation

# --- Agent Type Proportions (should sum to 1.0) ---
DANCER_PROPORTION = 0.65            # Proportion of dancers (prefer dance floor)
DRINKER_PROPORTION = 0.2           # Proportion of drinkers (prefer bar)
WALLFLOWER_PROPORTION = 0.15        # Proportion of wallflowers (prefer smoking/quiet areas)

# ============================================================================
# AGENT MOVEMENT PARAMETERS (Force-Based Model)
# ============================================================================

# --- Basic Movement ---
MAX_SPEED = 2.0                    # Maximum agent speed (units/second)
TYPE_SWITCH_PROBABILITY = 0.005     # Probability of agent changing type per step

# --- Force Strengths ---
K_G = 2.0                          # Goal force strength - how strongly agents are pulled to their target zone
K_DJ = 1.5                         # DJ attraction strength - how strongly high-gaina dancers are pulled toward DJ
ETA = 5.0                          # Repulsion force strength - how strongly agents push away from each other
ETA_WALL = 3.0                     # Wall repulsion force strength - how strongly agents avoid outer walls
BETA = 1.0                         # Momentum coefficient - how much velocity persists (0=no momentum, 1=full persistence)

# --- Repulsion Parameters ---
D_SAFE = 1.5                       # Safe distance threshold - agents repel each other when closer than this
D_WALL = 2.0                       # Wall distance threshold - agents repel from walls when closer than this
P = 2.0                            # Repulsion power - controls how repulsion scales with distance (higher = sharper falloff)

# --- Force Weights (should sum to ~1.0 for balanced behavior) ---
W_G = 0.6                          # Goal weight - importance of moving toward target zone
W_R = 0.3                          # Repulsion weight - importance of avoiding other agents
W_M = 0.1                          # Momentum weight - importance of maintaining current velocity

# Notes on tuning:
# - Increase ETA for stronger personal space / less crowding
# - Increase D_SAFE for larger personal bubbles
# - Increase BETA for smoother, more fluid movement (but may overshoot goals)
# - Increase K_G to make agents reach goals faster
# - Adjust W_G, W_R, W_M to balance between goal-seeking, collision avoidance, and smooth motion