'''
Constants for rendering the game - Atari Frogger Style
'''
GRID_ROWS = 13
GRID_COLS = 17
CELL_SIZE = 60
GAMETIME = 30
SCREEN_WIDTH = GRID_COLS * CELL_SIZE
SCREEN_HEIGHT = GRID_ROWS * CELL_SIZE

# Atari-inspired vibrant color palette
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BLUE = (0, 0, 128)

# Frog colors
FROG_GREEN = (0, 255, 0)
FROG_YELLOW = (255, 255, 0)
FROG_DARK_GREEN = (0, 180, 0)

# Car colors (varied for visual interest)
CAR_RED = (255, 0, 0)
CAR_PINK = (255, 100, 200)
CAR_PURPLE = (200, 0, 255)
CAR_WHITE = (230, 230, 230)

# Turtle colors
TURTLE_SHELL_RED = (255, 50, 50)  # Red shell
TURTLE_SHELL_DARK = (200, 0, 0)  # Dark red for shell pattern
TURTLE_BODY_GREEN = (0, 200, 0)  # Green for head, flippers, tail

# Log colors
LOG_BROWN = (139, 69, 19)
LOG_LIGHT_BROWN = (180, 120, 70)
LOG_DARK_BROWN = (90, 45, 15)

# Goal/slot colors
GOAL_PURPLE = (200, 0, 255)
GOAL_CYAN = (0, 255, 255)
ARRIVED_FROG_GREEN = (100, 255, 100)  # Light green for relaxed goal frog
ARRIVED_FROG_DARK = (60, 180, 60)  # Dark green for details

# Environment colors
BACKGROUND_GREEN = (0, 70, 0)  # Darker green for top/bottom safe rows
END_ZONE_GREEN = (5, 25, 5)  # Very dark green (almost black) for end zone spots
LAKE_BLUE = (50, 50, 200)
ROAD_GRAY = (40, 40, 40)
SAFE_ROW_GREEN = (0, 70, 0)  # Same as background green for middle safe zone

# Diving turtle configuration
DIVING_TURTLE_RATIO = 0.2  # 20% of turtles dive (minority)
DIVE_CYCLE_DURATION = 6.0  # Total cycle: 6.0 seconds (8-state smooth animation)

# 8-state dive cycle - turtles stay above water much longer
DIVE_NORMAL_TIME = 3.0           # Normal full turtle (safe) - LONG surface time
DIVE_GOING_DOWN_1_TIME = 0.3     # Going underwater 1 (safe, head starting to retract)
DIVE_GOING_DOWN_2_TIME = 0.3     # Going underwater 2 (safe, flippers pulling in)
DIVE_GOING_DOWN_3_TIME = 0.3     # Going underwater 3 (safe, almost fully submerged)
DIVE_UNDERWATER_TIME = 1.0       # Fully underwater - INVISIBLE (UNSAFE)
DIVE_COMING_UP_1_TIME = 0.3      # Coming up 1 (safe, shell barely visible)
DIVE_COMING_UP_2_TIME = 0.4      # Coming up 2 (safe, shell more visible, flippers appearing)
DIVE_COMING_UP_3_TIME = 0.4      # Coming up 3 (safe, head appearing, almost fully surfaced)