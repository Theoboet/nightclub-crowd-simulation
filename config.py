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
DANCER_PROPORTION = 0.70            # Proportion of dancers (prefer dance floor)
DRINKER_PROPORTION = 0.15           # Proportion of drinkers (prefer bar)
WALLFLOWER_PROPORTION = 0.15        # Proportion of wallflowers (prefer smoking/quiet areas)

# --- Agent Attributes ---
SMOKER_PROBABILITY = 0.15           # Probability that an agent is a smoker

# ============================================================================
# AGENT MOVEMENT PARAMETERS (Force-Based Model)
# ============================================================================

# --- Basic Movement ---
MAX_SPEED = 2.0                    # Maximum agent speed (units/second)
TYPE_SWITCH_PROBABILITY = 0.0025    # Probability of agent changing type per step (avg ~30 sec between switches)

# --- Force Strengths ---
K_G = 2.0                          # Goal force strength - how strongly agents are pulled to their target zone
K_DJ = 1.0                         # DJ attraction strength - how strongly high-gaina dancers are pulled toward DJ
K_FLOW = 2.0                       # Flow-following strength - how strongly agents follow others moving in same direction
ETA = 5.0                          # Repulsion force strength - how strongly agents push away from each other
ETA_WALL = 3.0                     # Wall repulsion force strength - how strongly agents avoid outer walls
BETA = 1.0                         # Momentum coefficient - how much velocity persists (0=no momentum, 1=full persistence)

# --- Repulsion Parameters ---
D_SAFE = 1.5                       # Safe distance threshold - agents repel each other when closer than this
D_WALL = 2.0                       # Wall distance threshold - agents repel from walls when closer than this
D_FLOW = 2.5                       # Flow-following radius - how far agents look for others to follow
COLLISION_RADIUS = 0.4             # Hard collision detection radius - minimum distance between agents
P = 2.0                            # Repulsion power - controls how repulsion scales with distance (higher = sharper falloff)

# --- Flow-Following Parameters ---
FLOW_MIN_SPEED = 0.5               # Minimum speed to be considered "making a path" and worth following
FLOW_MIN_ALIGNMENT = 0.7           # Minimum alignment (cosine similarity) to follow someone (0.7 ≈ 45° cone)

# --- Collision Parameters ---
WAIT_TIME = 0.2                    # How long (seconds) slower agents wait when colliding with faster agents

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

# ============================================================================
# GROUP BEHAVIOR PARAMETERS
# ============================================================================

# --- Group Formation ---
GROUP_PROPORTION = 0.6             # Proportion of agents that are in groups (0.6 = 60% grouped, 40% solo)
MIN_GROUP_SIZE = 2                 # Minimum group size
MAX_GROUP_SIZE = 5                 # Maximum group size

# --- Group Cohesion ---
K_GROUP = 3.0                      # Group cohesion force strength
D_GROUP_TARGET = 1.5               # Target distance between group members (meters)
D_GROUP_MAX = 3.0                  # Maximum distance for group cohesion force (beyond this = no force)

# --- Group Type Switching ---
GROUP_AGREE_PROBABILITY = 0.4      # Probability that a group member agrees to switch type (0.5 = 50%)
# When one member wants to switch:
#   - Each other member has GROUP_AGREE_PROBABILITY chance to agree
#   - If majority agrees, entire group switches
#   - If majority disagrees, no one switches (peer pressure)