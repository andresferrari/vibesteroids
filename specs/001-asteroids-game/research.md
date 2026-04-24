# Research: Asteroids Game Technical Decisions

**Feature**: Asteroids Game Clone  
**Branch**: 001-asteroids-game  
**Phase**: Phase 0 - Technical Research  
**Date**: 2026-04-23

## Overview

This document captures research findings and technical decisions for implementing a classic Asteroids arcade game in Python with cross-platform support (macOS, Linux) and retro monochrome vector graphics.

## Python 2D Game Framework Selection

### Decision: pygame 2.5+

**Rationale**: pygame provides the best balance of maturity, performance, cross-platform compatibility, and vector graphics support for this use case.

### Alternatives Considered

| Framework | Pros | Cons | Verdict |
|-----------|------|------|---------|
| **pygame** | SDL2 backend, hardware acceleration, large community, excellent docs, mature (20+ years), good vector drawing primitives | Slightly lower-level than alternatives, manual game loop management | ✅ **SELECTED** |
| **pyglet** | OpenGL-based, modern API, clean architecture, good for vector graphics | Smaller community, fewer tutorials, OpenGL overhead for simple 2D | ❌ Overkill for needs |
| **arcade** | Built on pyglet, high-level API, excellent for 2D games, good tutorials | Heavier than pygame, opinionated structure, less control | ❌ Too high-level |
| **pygame-ce** | Community fork with active development, modern features | Less stable, smaller community than mainline pygame | ❌ Stick with mainline |

### pygame Advantages for Asteroids

1. **Hardware Acceleration**: `pygame.HWSURFACE` flag enables hardware-accelerated rendering via SDL2
2. **Vector Graphics**: `pygame.draw.polygon()` and `pygame.draw.lines()` are perfect for monochrome vector rendering
3. **Cross-Platform**: Excellent support for macOS and Linux with consistent behavior
4. **Performance**: SDL2 backend provides 60+ FPS easily with proper design
5. **Event Handling**: Clean keyboard event system for arrow keys + spacebar controls
6. **Community**: Extensive examples of arcade game implementations available

## Physics and Collision Detection

### Decision: Fixed Time-Step with Accumulator Pattern

**Rationale**: Ensures deterministic simulation regardless of frame rate variations, critical for testability and consistent gameplay.

```python
# Pseudo-code pattern
FIXED_DELTA = 1/60  # 60 FPS fixed time-step
accumulator = 0.0

while running:
    frame_time = clock.get_time() / 1000.0  # Convert to seconds
    accumulator += frame_time
    
    while accumulator >= FIXED_DELTA:
        update_physics(FIXED_DELTA)  # Always called with same delta
        accumulator -= FIXED_DELTA
    
    render(interpolation_alpha=accumulator / FIXED_DELTA)
```

**Benefits**:
- Deterministic: Same inputs always produce same outputs
- Testable: Physics tests use fixed time-step
- Frame-rate independent: Game plays same speed on all hardware
- Prevents spiral-of-death: Caps physics updates if rendering is slow

### Collision Detection Strategy

**Decision**: Polygon-based collision detection with spatial hashing for >50 entities

**Phase 1 Implementation** (Wave 1-3, <50 entities):
- Simple polygon-polygon intersection using Separating Axis Theorem (SAT)
- O(n²) brute-force check acceptable for low entity counts
- Clear, testable implementation

**Phase 2 Optimization** (Wave 4+, >50 entities):
- Spatial hash grid with cell size = max entity radius
- Only check collisions within same/adjacent cells
- Reduces to O(n) average case

**Libraries**:
- **Shapely**: Considered but adds dependency overhead
- **Custom SAT implementation**: Lightweight, educational, sufficient for polygonal shapes
- **pygame.Rect.colliderect()**: Good for broad-phase, but not accurate for polygons

### Random Number Generation

**Decision**: Python's `random` module with seedable state

```python
import random

# For testing
random.seed(42)  # Deterministic behavior

# For gameplay
random.seed()  # True randomness from system
```

**Rationale**: 
- Built-in, no dependencies
- Seedable for reproducible tests
- Sufficient quality for gameplay randomness
- Easy to pass generator state for serialization

## Vector Graphics Rendering

### Decision: pygame.draw primitives with anti-aliasing

**Implementation Approach**:
```python
# Ship rendering (triangle)
pygame.draw.polygon(surface, COLOR, ship_points, width=2)

# Asteroid rendering (irregular polygon)
pygame.draw.lines(surface, COLOR, closed=True, points=asteroid_points, width=2)

# Bullet rendering (small circle or line)
pygame.draw.circle(surface, COLOR, bullet_pos, radius=2)
```

**Monochrome Palette**:
- Background: Black (0, 0, 0)
- Foreground: White (255, 255, 255) or Green (0, 255, 0) for authentic CRT look
- No textures, sprites, or color gradients

**Performance Considerations**:
- Vector drawing is fast for small entity counts
- pygame.gfxdraw.aapolygon() available for anti-aliasing if needed
- Double-buffering via `pygame.display.flip()` prevents tearing

## Testing Strategy

### Decision: pytest with deterministic mocks

**Test Levels**:

1. **Unit Tests** (tests/unit/):
   - Entity behavior: ship.rotate(), asteroid.split(), bullet.is_expired()
   - Physics calculations: velocity updates, position wrapping
   - Collision math: SAT algorithm, bounding box checks
   - Mock pygame dependencies (surfaces, clocks)

2. **Integration Tests** (tests/integration/):
   - Game loop: input → physics → collision → rendering
   - Wave progression: asteroid spawning, difficulty scaling
   - System interactions: firing bullets updates both ship and game state

3. **Gameplay Tests** (tests/gameplay/):
   - Lives system: ship destruction, respawn, game over
   - Scoring: small asteroid destruction increments score
   - Victory conditions: wave completion spawns next wave

**pytest Plugins**:
- `pytest-cov`: Code coverage tracking (target 85%+)
- `pytest-benchmark`: Performance regression detection
- `pytest-mock`: Mocking pygame surfaces and events

**Example Test Pattern**:
```python
import pytest
from src.entities.asteroid import Asteroid
from src.config.constants import AsteroidSize

def test_asteroid_split():
    """Large asteroid splits into two medium asteroids at 120° angles."""
    # Arrange
    large = Asteroid(size=AsteroidSize.LARGE, pos=(100, 100), velocity=(1, 0))
    
    # Act
    children = large.split()
    
    # Assert
    assert len(children) == 2
    assert all(c.size == AsteroidSize.MEDIUM for c in children)
    # Verify 120° separation (±60° from parent direction)
    # Verify velocity magnitude within ±20% of parent
```

## Performance Profiling Plan

### Tools

1. **cProfile**: Built-in Python profiler
   ```bash
   python -m cProfile -o profile.stats src/main.py
   ```

2. **pytest-benchmark**: Automated performance regression testing
   ```python
   def test_collision_performance(benchmark):
       result = benchmark(collision_system.update, entities)
       assert result  # Ensure correctness
   ```

3. **pygame.time.Clock**: Frame time monitoring
   ```python
   clock = pygame.time.Clock()
   dt = clock.tick(60)  # Cap at 60 FPS
   if dt > 16.67:  # >16.67ms = frame drop
       logger.warning(f"Frame drop: {dt}ms")
   ```

### Performance Targets

| System | Budget | Measurement | Optimization Trigger |
|--------|--------|-------------|---------------------|
| Physics | ≤8ms | cProfile per frame | >6ms average |
| Collision | ≤8ms | cProfile per frame | >6ms average |
| Rendering | ≤8ms | Clock tick time | >6ms average |
| Input | ≤1ms | Event processing time | >0.8ms average |
| Game Logic | ≤3ms | State update time | >2.5ms average |

**Optimization Triggers**:
- Implement spatial hashing when collision detection >6ms
- Enable object pooling if GC pauses detected
- Optimize rendering if draw calls >100 per frame

## Configuration Management

### Decision: Externalized constants in config/constants.py

**Rationale**: Enables rapid iteration on game feel without code changes, supports data-driven design.

**Example Structure**:
```python
# config/constants.py
from dataclasses import dataclass
from enum import Enum

class AsteroidSize(Enum):
    LARGE = 3
    MEDIUM = 2
    SMALL = 1

@dataclass(frozen=True)
class GameConstants:
    # Display
    SCREEN_WIDTH: int = 800
    SCREEN_HEIGHT: int = 600
    FPS: int = 60
    
    # Ship
    SHIP_ROTATION_SPEED: float = 180.0  # degrees/second
    SHIP_THRUST_ACCEL: float = 200.0  # pixels/second²
    SHIP_MAX_SPEED: float = 300.0  # pixels/second
    
    # Bullets
    BULLET_SPEED: float = 400.0  # pixels/second
    BULLET_LIFETIME: float = 3.0  # seconds
    BULLET_FIRE_RATE: float = 5.0  # bullets/second
    
    # Asteroids
    ASTEROID_BASE_SPEED: float = 50.0  # pixels/second (wave 1)
    ASTEROID_SPEED_INCREASE: float = 0.10  # 10% per wave
    ASTEROID_SPLIT_ANGLE: float = 60.0  # degrees from parent
    ASTEROID_VELOCITY_VARIANCE: float = 0.20  # ±20%
    
    # Waves
    WAVE_1_ASTEROID_COUNT: int = 4
    WAVE_ASTEROID_INCREMENT: int = 1  # +1 per wave
    
    # Gameplay
    STARTING_LIVES: int = 3
    RESPAWN_INVINCIBILITY: float = 2.0  # seconds

CONSTANTS = GameConstants()
```

**Benefits**:
- Single source of truth for game tuning
- Easy to adjust difficulty without recompiling
- Testable with different constant sets
- Type hints ensure correctness

## Dependency Management

### Decision: pyproject.toml with pip requirements.txt

**Core Dependencies**:
```toml
[project]
name = "asteroids"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "pygame>=2.5.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-cov>=4.1.0",
    "pytest-benchmark>=4.0.0",
    "pytest-mock>=3.11.0",
    "mypy>=1.5.0",
    "ruff>=0.0.290",
]
```

**Installation**:
```bash
# Production
pip install -e .

# Development
pip install -e ".[dev]"
```

**Platform Notes**:
- **macOS**: pygame installs cleanly via pip (includes SDL2 binaries)
- **Linux**: May require SDL2 system libraries (`apt install libsdl2-dev`)

## Risks and Mitigations

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| pygame performance insufficient for 60 FPS | High | Low | Profile early, optimize hot paths, spatial hashing |
| Collision detection false negatives | High | Medium | Extensive edge-case testing, visual debug mode |
| SDL2 installation issues on Linux | Medium | Medium | Document dependencies, provide install script |
| Wave difficulty scales too fast | Medium | Medium | Externalized constants allow easy tuning |
| Test suite too slow | Low | Medium | Use pytest marks to separate fast/slow tests |

## Summary of Decisions

1. ✅ **Framework**: pygame 2.5+ for cross-platform 2D rendering
2. ✅ **Physics**: Fixed time-step (60 FPS) with accumulator pattern
3. ✅ **Collision**: Polygon-based SAT, spatial hashing for >50 entities
4. ✅ **RNG**: Python's `random` module with seeding support
5. ✅ **Rendering**: pygame.draw primitives, monochrome vector graphics
6. ✅ **Testing**: pytest with 3-tier strategy (unit/integration/gameplay)
7. ✅ **Profiling**: cProfile + pytest-benchmark for performance tracking
8. ✅ **Configuration**: Externalized constants in config/constants.py
9. ✅ **Dependencies**: pyproject.toml with minimal dependencies

**Next Phase**: Phase 1 - Design (data-model.md, contracts/, quickstart.md)
