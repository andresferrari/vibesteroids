# Vibesteroids

Vibesteroids is a classic Asteroids clone implemented in Python with monochrome vector graphics.

## Features

- 🚀 Classic arcade gameplay with modern performance (60 FPS)
- 🎮 Intuitive controls: Arrow keys for movement, Spacebar to fire
- 🌌 Monochrome vector graphics for authentic retro aesthetic
- 📊 Progressive difficulty with wave-based asteroid spawning
- 🔢 Scoring system and lives tracking
- 🎯 Deterministic physics for consistent gameplay

## Requirements

- Python 3.11 or higher
- Windows 10+, macOS 11+, or Ubuntu 20.04+ (Linux)
- SDL2 libraries (Linux only - see installation below)

## Quick Start

### Installation

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux

# Windows only:
.venv\Scripts\activate   # On Windows (cmd)
.venv\Scripts\Activate.ps1  # On Windows (PowerShell)

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "import pygame; print(f'pygame {pygame.version.ver} installed')"
```

**Alternative: Editable Install** (for package development):
```bash
source .venv/bin/activate
pip install --upgrade pip setuptools
pip install -e ".[dev]"
```

Windows (PowerShell) equivalent:
```powershell
.venv\Scripts\Activate.ps1
pip install --upgrade pip setuptools
pip install -e ".[dev]"
```

#### Linux SDL2 Dependencies

On Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install libsdl2-dev libsdl2-mixer-dev libsdl2-ttf-dev libsdl2-image-dev
```

### Running the Game

```bash
# Play the game
python -m src.main

# Debug mode (FPS counter, collision boxes)
python -m src.main --debug

# Deterministic mode (fixed RNG seed for testing)
python -m src.main --seed 42

# Fullscreen mode
python -m src.main --fullscreen

# Custom frame rate (default: 60)
python -m src.main --fps 120

# God mode — invincibility for testing features
python -m src.main --god
```

### All Command-Line Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--debug` | flag | off | FPS counter + collision box visualization |
| `--seed N` | int | random | Fixed RNG seed for reproducible gameplay |
| `--fullscreen` | flag | off | Run in fullscreen mode |
| `--fps N` | int | 60 | Target frames per second |
| `--god` | flag | off | Invincibility (ship cannot be destroyed) |

Flags can be combined freely, e.g. `python -m src.main --god --debug --seed 42`.

## Controls

| Key | Action |
|-----|--------|
| **← →** | Rotate ship counter-clockwise / clockwise |
| **↑** | Apply forward thrust |
| **Space** | Fire bullet |
| **Esc** | Quit game |

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test suite
pytest tests/unit/
pytest tests/integration/
pytest tests/gameplay/
```

### Code Quality

```bash
# Type checking
mypy src/

# Linting
ruff check src/

# Auto-fix linting issues
ruff check --fix src/
```

### Performance Profiling

```bash
# Profile game
python -m cProfile -o profile.stats src/main.py

# Run benchmarks
pytest --benchmark-only
```

## Game Mechanics

- **Ship**: Triangular spaceship with momentum-based physics
- **Asteroids**: Three sizes (large → medium → small)
  - Large asteroids split into 2 medium asteroids when hit
  - Medium asteroids split into 2 small asteroids when hit
  - Small asteroids are destroyed (1 point)
- **Lives**: Start with 3 lives, respawn with 2 seconds invincibility
- **Waves**: Progressive difficulty (more asteroids, faster speeds)
  - Wave 1: 4 large asteroids
  - Wave N: 4+(N-1) asteroids, +10% speed per wave

## Architecture

- **Modular Systems**: Physics, collision detection, rendering, and input are separate modules
- **Entity-Component Pattern**: Game objects use composition over inheritance
- **Fixed Time-Step**: 60 FPS deterministic simulation
- **Externalized Configuration**: Easy gameplay tuning in `src/config/`

## Project Structure

```
src/
├── entities/       # Ship, Asteroid, Bullet
├── systems/        # Physics, Collision, Rendering, Input
├── scenes/         # Gameplay, Game Over
├── config/         # Constants, Settings
└── utils/          # Math utilities, Object pooling

tests/
├── unit/           # Entity and system unit tests
├── integration/    # System integration tests
└── gameplay/       # Gameplay verification tests
```

## License

MIT License - see LICENSE file for details

## Credits

Based on the classic Asteroids arcade game (Atari, 1979)
