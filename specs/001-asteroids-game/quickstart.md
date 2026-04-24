# Quickstart Guide: Asteroids Game

**Feature**: Asteroids Game Clone  
**Branch**: 001-asteroids-game  
**Date**: 2026-04-23

## Prerequisites

- **Python**: 3.11 or higher
- **Operating System**: macOS 11+ or Ubuntu 20.04+ (Linux)
- **SDL2 libraries** (Linux only): Required by pygame

### Check Python Version

```bash
python3 --version  # Should show 3.11.x or higher
```

### Install SDL2 (Linux Only)

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install libsdl2-dev libsdl2-mixer-dev libsdl2-ttf-dev libsdl2-image-dev

# Fedora/RHEL
sudo dnf install SDL2-devel SDL2_mixer-devel SDL2_ttf-devel SDL2_image-devel

# Arch Linux
sudo pacman -S sdl2 sdl2_mixer sdl2_ttf sdl2_image
```

**Note**: macOS users don't need to install SDL2 separately — pygame includes SDL2 binaries.

---

## Installation

### 1. Clone Repository

```bash
git clone <repository-url> asteroids
cd asteroids
git checkout 001-asteroids-game
```

### 2. Create Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# .venv\Scripts\activate   # On Windows (not officially supported)
```

### 3. Install Dependencies

```bash
# Production dependencies
pip install -e .

# Development dependencies (includes testing tools)
pip install -e ".[dev]"
```

**Expected Output**:
```
Successfully installed pygame-2.5.x ...
```

### 4. Verify Installation

```bash
python -c "import pygame; print(f'pygame {pygame.version.ver} installed')"
```

Expected output: `pygame 2.5.x installed`

---

## Running the Game

### Play the Game

```bash
python -m src.main
```

**Controls**:
- **Arrow Keys (Left/Right)**: Rotate ship
- **Arrow Key (Up)**: Apply thrust
- **Spacebar**: Fire bullets
- **Escape**: Quit game

### Development Mode (Debug Visualization)

```bash
python -m src.main --debug
```

**Debug Features**:
- FPS counter (top-right corner)
- Collision bounding boxes (red wireframes)
- Spatial partitioning grid (cyan lines, if active)
- Entity count display

### Deterministic Mode (Testing)

```bash
python -m src.main --seed 42
```

**Purpose**: Run game with fixed RNG seed for reproducible behavior. Useful for:
- Debugging specific scenarios
- Recording gameplay for bug reports
- Validating fixes

### Fullscreen Mode

```bash
python -m src.main --fullscreen
```

**Purpose**: Run game in fullscreen mode for immersive gameplay.

### Custom Frame Rate

```bash
python -m src.main --fps 120
```

**Purpose**: Override target FPS (default: 60). Higher values for testing or high-refresh displays.

### God Mode (Testing)

```bash
python -m src.main --god
```

**Purpose**: Enable invincibility for testing features without dying. Player ship cannot be destroyed by asteroids.

### Combined Flags

```bash
# Debug mode with god mode and fixed seed
python -m src.main --debug --god --seed 42

# Fullscreen at 120 FPS
python -m src.main --fullscreen --fps 120
```

---

## Development Workflow

### Project Structure

```
asteroids/
├── src/                    # Source code
│   ├── main.py            # Game entry point
│   ├── entities/          # Game entities (Ship, Asteroid, Bullet)
│   ├── systems/           # Game systems (physics, collision, rendering)
│   ├── scenes/            # Game scenes (gameplay, game-over)
│   ├── config/            # Configuration (constants, settings)
│   └── utils/             # Utilities (math, pooling, timers)
├── tests/                 # Test suite
│   ├── unit/              # Unit tests
│   ├── integration/       # Integration tests
│   └── gameplay/          # Gameplay verification tests
├── pyproject.toml         # Project metadata
└── requirements.txt       # Dependency list
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_collision.py

# Run tests matching pattern
pytest -k "asteroid"

# Run fast tests only (skip slow benchmarks)
pytest -m "not slow"
```

**Coverage Target**: 85%+ code coverage required for merge

### Type Checking

```bash
# Check all source files
mypy src/

# Check specific module
mypy src/entities/ship.py
```

**Configuration**: `mypy.ini` enforces `--strict` mode

### Linting

```bash
# Check code style
ruff check src/

# Auto-fix issues
ruff check --fix src/

# Format code
ruff format src/
```

**Configuration**: `ruff.toml` defines project style rules

### Performance Profiling

```bash
# Profile game performance
python -m cProfile -o profile.stats src/main.py

# View profile results
python -m pstats profile.stats
# Inside pstats shell:
# > sort cumulative
# > stats 20

# Run performance benchmarks
pytest tests/ --benchmark-only
```

---

## Configuration Tuning

### Command-Line Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--debug` | flag | off | Enable debug visualizations (FPS, collision boxes) |
| `--seed N` | int | random | Set RNG seed for deterministic gameplay |
| `--fullscreen` | flag | off | Run in fullscreen mode |
| `--fps N` | int | 60 | Set target frames per second |
| `--god` | flag | off | Enable invincibility (for testing) |

### Editing Game Constants

File: `src/config/constants.py`

```python
@dataclass(frozen=True)
class GameConstants:
    # Example adjustments
    SHIP_ROTATION_SPEED: float = 200.0  # Faster rotation
    ASTEROID_BASE_SPEED: float = 60.0   # Faster asteroids
    BULLET_LIFETIME: float = 4.0        # Longer bullet range
    STARTING_LIVES: int = 5             # Extra lives
```

**After editing**: Restart game to see changes (no recompilation needed)

### Display Settings

File: `src/config/settings.py`

```python
@dataclass
class Settings:
    SCREEN_WIDTH: int = 1024  # Wider screen
    SCREEN_HEIGHT: int = 768  # Taller screen
    FPS: int = 60             # Keep at 60 for consistent physics
    FULLSCREEN: bool = False  # Toggle fullscreen
```

---

## Troubleshooting

### pygame Import Error (Linux)

**Error**: `ImportError: libSDL2-2.0.so.0: cannot open shared object file`

**Solution**: Install SDL2 system libraries (see Prerequisites section)

### Game Runs Slowly (<60 FPS)

**Diagnosis**:
1. Run with `--debug` flag to see FPS counter
2. Profile game: `python -m cProfile -o profile.stats src/main.py`
3. Check profile results for bottlenecks

**Common Causes**:
- Too many entities (>70): Implement spatial hashing optimization
- Slow collision detection: Profile `collision_system.update()`
- Rendering overhead: Check draw call count in debug mode

### Tests Failing

**Issue**: `pytest` shows failures

**Steps**:
1. Check if virtual environment is activated: `which python`
2. Reinstall dependencies: `pip install -e ".[dev]"`
3. Run specific failing test with verbose output: `pytest -vv tests/unit/test_ship.py`
4. Check test output for assertion details

### Type Checking Errors

**Issue**: `mypy` reports type errors

**Solution**: Fix type hints in reported files. Common issues:
- Missing return type annotations
- Incorrect type declarations
- Missing `Optional[T]` for nullable values

---

## Quick Reference

### Common Commands

```bash
# Development cycle
pytest                          # Run tests
mypy src/                       # Check types
ruff check src/                 # Lint code
python -m src.main --debug      # Run with debug mode

# Before commit
pytest --cov=src                # Verify coverage
mypy src/                       # No type errors
ruff check src/                 # No lint errors
python -m src.main --seed 42    # Smoke test

# Profiling
python -m cProfile -o profile.stats src/main.py
pytest --benchmark-only         # Run performance benchmarks
```

### Game Controls

| Key | Action |
|-----|--------|
| **← →** | Rotate ship |
| **↑** | Thrust forward |
| **Space** | Fire bullet |
| **Esc** | Quit game |

**Note**: Controls are displayed at the bottom of the game screen.

### Restart After Game Over

When the game ends (all lives lost):
- **Press Spacebar** to restart immediately
- Asteroids continue moving during game over state

### Debug Mode Features

| Feature | Visualization |
|---------|---------------|
| FPS Counter | Top-right corner |
| Collision Boxes | Red wireframes around entities |
| Spatial Grid | Cyan grid lines (when active) |
| Entity Count | Bottom-left corner |

---

## Next Steps

1. ✅ **Setup Complete**: Environment ready for development
2. 📖 **Read Documentation**: Review [data-model.md](data-model.md) for entity design
3. 🧪 **Write Tests**: Start with unit tests (TDD approach)
4. 💻 **Implement Features**: Follow task list in [tasks.md](tasks.md) (once generated)
5. 🎮 **Playtest**: Run game frequently to verify mechanics

**Questions?** See full design documentation in [plan.md](plan.md)

---

## Developer Tips

### Fast Iteration

1. Keep game running in one terminal
2. Edit code in editor
3. Restart game (Esc → re-run) to see changes
4. No build step required (Python is interpreted)

### Testing Strategy

1. Write test first (TDD)
2. Verify test fails
3. Implement feature
4. Verify test passes
5. Refactor with confidence

### Performance Optimization

1. **Don't optimize prematurely**: Profile first
2. **Hotspots**: Focus on game loop, collision detection, rendering
3. **Easy wins**: Use object pooling, spatial hashing, hardware surfaces
4. **Measure**: Use pytest-benchmark for before/after comparisons

### Git Workflow

```bash
# Before starting work
git pull origin 001-asteroids-game

# After completing feature
pytest && mypy src/ && ruff check src/  # Verify quality
git add .
git commit -m "feat: implement ship rotation"
git push origin 001-asteroids-game
```

---

**Happy coding! 🚀**
