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
# AGENT MOVEMENT PARAMETERS (Force-Based Model)
# ============================================================================

# --- Basic Movement ---
MAX_SPEED = 2.0                    # Maximum agent speed (units/second)
TYPE_SWITCH_PROBABILITY = 0.005     # Probability of agent changing type per step

# --- Force Strengths ---
K_G = 2.0                          # Goal force strength - how strongly agents are pulled to their target zone
ETA = 4.5                          # Repulsion force strength - how strongly agents push away from each other
BETA = 1.0                         # Momentum coefficient - how much velocity persists (0=no momentum, 1=full persistence)

# --- Repulsion Parameters ---
D_SAFE = 1.5                       # Safe distance threshold - agents repel each other when closer than this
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