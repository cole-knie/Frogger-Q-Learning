# Frogger Q-Learning Reinforcement Learning

A classic Frogger game implementation with Q(λ) reinforcement learning capabilities. Features Atari-style pixel art graphics, multiple gameplay modes, and concurrent multi-level AI training.

## Features

- **Classic Frogger Gameplay**: Navigate roads and rivers to reach goal zones
- **Q(λ) Reinforcement Learning**: AI agent learns optimal strategies using eligibility traces
- **Multiple Game Modes**: Play manually, watch AI, or train new models
- **Concurrent Training**: Train multiple difficulty levels simultaneously for faster learning
- **Atari-Style Graphics**: Procedurally generated pixel art sprites
- **Persistent Q-Tables**: Save and load trained AI models

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Game Modes](#game-modes)
- [Training the AI](#training-the-ai)
- [Q-Learning Details](#q-learning-details)
- [Project Structure](#project-structure)
- [Command-Line Options](#command-line-options)
- [Troubleshooting](#troubleshooting)
- [Technical Details](#technical-details)

## Installation

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Setup

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

**Dependencies:**
- `pygame>=2.3.0` - Game engine and rendering
- `numpy>=1.24.0` - Numerical computations

## Quick Start

### Play the Game (Keyboard Mode)

```bash
python main.py --mode keyboard --render
```

Use arrow keys to navigate:
- **↑** Move up
- **↓** Move down
- **←** Move left
- **→** Move right

### Watch the AI Play

```bash
python main.py --mode ai --render --start_level 1
```

*Note: Requires trained Q-tables (see Training section)*

### Train the AI

```bash
# Quick training (sequential, 5 levels)
python main.py --mode train --levels 5 --episodes_per_level 10000

# Fast training (concurrent, uses all CPU cores)
python main.py --mode train --concurrent --levels 5 --episodes_per_level 10000
```

## Game Modes

### 1. Keyboard Mode (`--mode keyboard`)

Manual gameplay where you control the frog using arrow keys.

**Features:**
- 3 lives per game
- Progressive difficulty (levels increase as you complete goals)
- Game over screen with statistics
- Real-time physics at 30 FPS

**Example:**
```bash
python main.py --mode keyboard --render
```

### 2. AI Mode (`--mode ai`)

Watch a trained AI agent play the game using learned Q-tables.

**Features:**
- Zero exploration (uses learned policy only)
- Loads Q-tables from training sessions
- Supports both sequential and concurrent training artifacts
- Progresses through multiple levels automatically

**Example:**
```bash
# Start from level 1
python main.py --mode ai --render --start_level 1

# Start from level 3
python main.py --mode ai --render --start_level 3 --levels 5
```

### 3. Training Mode (`--mode train`)

Train the AI agent using Q(λ) reinforcement learning.

**Sequential Training:**
Trains levels one after another in a single process.

```bash
python main.py --mode train --levels 5 --episodes_per_level 10000
```

**Concurrent Training (Recommended):**
Trains multiple levels simultaneously using multiprocessing for significant speedup.

```bash
python main.py --mode train --concurrent --levels 5 --episodes_per_level 10000 --max_workers 4
```

## Training the AI

### Sequential Training

Trains levels in order, one at a time.

```bash
python main.py --mode train --levels 5 --episodes_per_level 10000
```

**Pros:**
- Simple, single-process execution
- Lower memory usage
- Single Q-table file (`q_table.pkl`)

**Cons:**
- Slower (levels train sequentially)
- No parallelization

### Concurrent Training (Recommended)

Trains multiple levels in parallel using separate worker processes.

```bash
python main.py --mode train --concurrent --levels 5 --episodes_per_level 10000
```

**Pros:**
- Much faster (linear speedup with CPU cores)
- Each level trains independently
- Isolated failures (one crash doesn't affect others)

**Cons:**
- Higher memory usage (multiple Python processes)
- Separate Q-table files per level

**Advanced Options:**
```bash
# Limit concurrent workers
python main.py --mode train --concurrent --max_workers 4 --levels 8 --episodes_per_level 15000

# Enable rendering during training (slower, useful for debugging)
python main.py --mode train --concurrent --render --levels 3 --episodes_per_level 5000
```

### Training Progress

During training, you'll see progress updates every 100 episodes:

```
[Level 3] Episode 100: Reward=450.2, Goals=2/5, Epsilon=0.9405, Best Row=7
[Level 1] Episode 200: Reward=623.8, Goals=3/5, Epsilon=0.8845, Best Row=5
```

**Metrics:**
- **Episode**: Training iteration number
- **Reward**: Total cumulative reward for the episode
- **Goals**: Number of goal zones reached (out of 5)
- **Epsilon**: Exploration rate (1.0 = full exploration, 0.08 = minimal)
- **Best Row**: Furthest row reached (0 = goal zone, 12 = starting position)

### Q-Table Files

**Sequential Training:**
- Location: `q_table.pkl` (root directory)
- Contains: All levels in one file

**Concurrent Training:**
- Location: `artifacts/q_tables/q_table_level_N.pkl`
- Contains: Separate file per level

## Q-Learning Details

### Algorithm: Q(λ) with Eligibility Traces

This implementation uses **Q-learning with eligibility traces** (Q(λ)), which provides faster learning than basic Q-learning by propagating rewards backward through state-action sequences.

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate (α) | 0.6 | How much to update Q-values |
| Discount Factor (γ) | 0.9999 | Importance of future rewards |
| Eligibility Trace Decay (λ) | 0.6 | Credit assignment decay rate |
| Initial Epsilon (ε) | 1.0 | Starting exploration rate |
| Epsilon Decay | 0.9995 | Exploration reduction per episode |
| Min Epsilon | 0.08 | Minimum exploration rate |

### State Representation

**State Space:**
- Grid-based (13 rows × 17 columns)
- Each cell encodes entity type (empty, enemy, platform, goal, etc.)
- Frog position stored separately as (grid_x, grid_y)
- Flattened into tuple for Q-table lookup

**Action Space:**
- Discrete: `['up', 'down', 'left', 'right']`

### Reward Shaping

| Event | Reward | Description |
|-------|--------|-------------|
| Forward Progress | +10 per row | Moving toward goal zone |
| Goal Completion | +1000 | Reaching a goal slot |
| Level Win | +10000 | Filling all 5 goal slots |
| Time Penalty | -0.01 per step | Encourages faster completion |
| Death Penalty | -500 | Collision with car or drowning |

### Learning Process

1. **Exploration Phase** (ε = 1.0 → 0.08):
   - Agent randomly explores actions with probability ε
   - Discovers new states and rewards
   - Builds initial Q-value estimates

2. **Exploitation Phase** (ε ≈ 0.08):
   - Agent primarily uses learned policy
   - Occasionally explores to discover improvements
   - Refines Q-values for optimal play

3. **Credit Assignment** (Eligibility Traces):
   - Recent state-action pairs get more credit for rewards
   - Traces decay geometrically with factor λ
   - Enables faster learning than basic Q-learning

## Project Structure

```
.
├── main.py                 # Main entry point, game modes
├── q_agent.py             # Q(λ) agent implementation
├── game_state.py          # Game logic and state management
├── game_objects.py        # Frog, enemies, platforms, goals
├── render.py              # Rendering and drawing functions
├── sprite_assets.py       # Procedural sprite generation
├── constants.py           # Game constants and colors
├── training.py            # Single-level training function
├── concurrent_train.py    # Multi-level concurrent training
├── requirements.txt       # Python dependencies
├── Makefile              # Build automation (Linux/Mac)
└── artifacts/            # Training artifacts (Q-tables)
    └── q_tables/         # Per-level Q-tables
```

## Command-Line Options

### Global Options

```bash
python main.py --mode <mode> [options]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--mode` | Required | - | Game mode: `keyboard`, `ai`, or `train` |
| `--render` | Flag | False | Enable graphics rendering |
| `--levels` | Integer | 5 | Number of levels (for train/ai modes) |
| `--episodes_per_level` | Integer | 10000 | Training episodes per level |
| `--start_level` | Integer | 1 | Starting level (AI mode only) |

### Training-Specific Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--concurrent` | Flag | False | Enable concurrent training |
| `--max_workers` | Integer | CPU count | Max parallel workers (concurrent only) |

### Examples

```bash
# Keyboard mode with graphics
python main.py --mode keyboard --render

# AI demo starting at level 3
python main.py --mode ai --render --start_level 3

# Quick training test (3 levels, 1000 episodes each)
python main.py --mode train --levels 3 --episodes_per_level 1000

# Production training (concurrent, 10 levels, 15k episodes)
python main.py --mode train --concurrent --levels 10 --episodes_per_level 15000

# Headless training (no graphics, faster)
python main.py --mode train --concurrent --levels 5 --episodes_per_level 10000
```

## Troubleshooting

### Q-table not found when running AI mode

**Problem:**
```
Error: No Q-table found for level 1! Train the agent first.
```

**Solution:**
Train the AI first using training mode:
```bash
python main.py --mode train --levels 5 --episodes_per_level 10000
```

### AI performs poorly

**Causes:**
1. **Insufficient training**: Train for more episodes
2. **Wrong Q-table loaded**: Check that Q-table matches the level
3. **Exploration phase**: Early training has high epsilon (lots of random moves)

**Solutions:**
```bash
# Train longer (15k-20k episodes recommended)
python main.py --mode train --concurrent --levels 5 --episodes_per_level 20000

# Check epsilon in training logs (should decay to ~0.08)
```

### Concurrent training errors

**Problem:**
Workers crash or hang during concurrent training.

**Solution:**
```bash
# Reduce concurrent workers
python main.py --mode train --concurrent --max_workers 2 --levels 5

# Use sequential training as fallback
python main.py --mode train --levels 5 --episodes_per_level 10000
```

### Graphics rendering issues

**Problem:**
Window doesn't appear or rendering is slow.

**Solutions:**
1. **Headless mode**: Omit `--render` flag for faster training
2. **Update drivers**: Ensure graphics drivers are current
3. **Virtual environment**: Some systems need SDL libraries installed

```bash
# Train without graphics (recommended)
python main.py --mode train --concurrent --levels 5
```

### Out of memory during training

**Problem:**
System runs out of RAM during concurrent training.

**Solution:**
Reduce concurrent workers or switch to sequential:
```bash
# Limit workers
python main.py --mode train --concurrent --max_workers 2

# Sequential training (lowest memory)
python main.py --mode train --levels 5
```

## Technical Details

### Game Physics

- **Grid System**: 13 rows × 17 columns
- **Cell Size**: Configurable (default: 40 pixels)
- **Physics Rate**: 7 updates per second (1/7 second timestep)
- **AI Decision Rate**: ~8.3 Hz (every 0.12 seconds)
- **Movement Cooldown**: 0.25 seconds between frog moves

### Rendering

- **Engine**: Pygame 2.6+
- **Sprites**: Procedurally generated pixel art (cached)
- **FPS**: 30 (keyboard/AI modes), 10000 (training mode)
- **Headless Mode**: SDL dummy video driver for training without graphics

### Q-Table Structure

```python
Q = {
    level: {
        (state, action): q_value,
        ...
    },
    ...
}
```

**Format:**
- **Outer dict**: Keyed by level (1, 2, 3, ...)
- **Inner dict**: Keyed by (state, action) tuples
- **State**: Flattened grid + frog position tuple
- **Action**: One of ['up', 'down', 'left', 'right']
- **Q-value**: Float (expected cumulative reward)

### Performance

**Training Speed** (approximate, depends on hardware):
- Sequential: ~500-800 episodes/minute per level
- Concurrent (4 cores): ~2000-3000 episodes/minute total
- Concurrent (8 cores): ~3500-5000 episodes/minute total

**Recommended Training:**
- Minimum: 5,000 episodes per level
- Good: 10,000 episodes per level
- Excellent: 15,000-20,000 episodes per level

## Using the Makefile (Linux/Mac)

For convenience, a Makefile is provided with common commands:

```bash
# Setup virtual environment and install dependencies
make setup

# Run keyboard mode
make run

# Train AI (default: 12000 episodes, 4 levels)
make train

# Train with custom parameters
make train episodes=15000 levels=5

# Train with rendering enabled
make train_render episodes=5000 levels=3

# Watch trained AI play
make ai

# Clean Q-tables and cache
make clean
```

**Note:** The Makefile uses Unix commands and requires `make` to be installed. It works on Linux, Mac, and WSL (Windows Subsystem for Linux).

## Windows PowerShell Alternative

For Windows users without WSL, use these PowerShell commands:

```powershell
# Setup
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt

# Run game
.\venv\Scripts\python main.py --mode keyboard --render

# Train AI
.\venv\Scripts\python main.py --mode train --concurrent --episodes_per_level 12000 --levels 4

# Watch AI play
.\venv\Scripts\python main.py --mode ai --render
```

## Credits

**Game Design:**
- Inspired by Konami's classic Frogger (1981)
- Atari 2600 aesthetic

**Reinforcement Learning:**
- Q(λ) algorithm with eligibility traces
- Sarsa(λ) principles adapted for Q-learning

**Implementation:**
- Python, Pygame, NumPy
- Grid-based state representation
- Procedural sprite generation

## License

This project is for educational purposes, demonstrating Q-learning reinforcement learning through classic arcade game mechanics.

---

**Happy training!** 🐸

For questions or issues, check the [Troubleshooting](#troubleshooting) section or review training logs for diagnostics.
