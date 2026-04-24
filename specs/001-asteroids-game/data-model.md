# Data Model: Asteroids Game Entities

**Feature**: Asteroids Game Clone  
**Branch**: 001-asteroids-game  
**Phase**: Phase 1 - Design  
**Date**: 2026-04-23

## Overview

This document defines the core entities and their relationships for the Asteroids game. Entities follow a data-oriented design pattern where entities are primarily data containers, with behavior implemented in separate systems (physics, collision, rendering).

## Entity Hierarchy

```
GameEntity (abstract base)
├── Ship (player-controlled)
├── Asteroid (destructible obstacle)
└── Bullet (projectile)

GameState (singleton)
└── manages: Ship, List[Asteroid], List[Bullet], score, lives, wave
```

## Core Entities

### 1. Ship

**Purpose**: Player-controlled triangular spaceship

**Attributes**:
```python
@dataclass
class Ship:
    position: Vector2          # (x, y) in screen coordinates
    velocity: Vector2          # (vx, vy) in pixels/second
    rotation: float            # Angle in degrees (0° = pointing right)
    is_thrusting: bool         # True when player holds thrust key
    is_invincible: bool        # True during respawn invincibility
    invincibility_timer: float # Seconds remaining of invincibility
    fire_cooldown: float       # Seconds until next bullet can be fired
    
    # Constants (from config)
    ROTATION_SPEED: float = 180.0  # degrees/second
    THRUST_ACCEL: float = 200.0    # pixels/second²
    MAX_SPEED: float = 300.0       # pixels/second
    FIRE_RATE: float = 5.0         # bullets/second (0.2s cooldown)
    SIZE: float = 20.0             # Triangle base size in pixels
```

**Geometry**:
```python
# Ship is rendered as a triangle
def get_ship_points(ship: Ship) -> List[Vector2]:
    """Returns triangle vertices in world space."""
    # Front point (nose)
    front = Vector2(ship.SIZE, 0).rotate(ship.rotation) + ship.position
    # Back left
    back_left = Vector2(-ship.SIZE/2, -ship.SIZE/2).rotate(ship.rotation) + ship.position
    # Back right
    back_right = Vector2(-ship.SIZE/2, ship.SIZE/2).rotate(ship.rotation) + ship.position
    return [front, back_left, back_right]
```

**State Transitions**:
- **Active** → **Destroyed**: Collision with asteroid (if not invincible)
- **Destroyed** → **Respawning**: After brief delay (0.5s)
- **Respawning** → **Invincible**: Ship reappears at center with 2s invincibility
- **Invincible** → **Active**: Invincibility timer expires

**Validation Rules**:
- Position must wrap at screen boundaries (toroidal topology)
- Velocity magnitude capped at MAX_SPEED
- Rotation normalized to [0, 360) degrees
- Fire cooldown prevents exceeding FIRE_RATE

---

### 2. Asteroid

**Purpose**: Destructible space rock obstacle with three size tiers

**Attributes**:
```python
from enum import Enum

class AsteroidSize(Enum):
    LARGE = 3
    MEDIUM = 2
    SMALL = 1

@dataclass
class Asteroid:
    position: Vector2           # (x, y) in screen coordinates
    velocity: Vector2           # (vx, vy) in pixels/second (constant)
    size: AsteroidSize          # LARGE, MEDIUM, or SMALL
    rotation: float             # Visual rotation (for aesthetics)
    rotation_speed: float       # degrees/second (visual only)
    shape_seed: int             # RNG seed for generating polygon shape
    
    # Size-dependent constants
    SIZE_RADII = {
        AsteroidSize.LARGE: 40.0,
        AsteroidSize.MEDIUM: 20.0,
        AsteroidSize.SMALL: 10.0,
    }
    
    # Wave-dependent speed (set at spawn time)
    base_speed: float           # Pixels/second for this wave
```

**Geometry**:
```python
def get_asteroid_points(asteroid: Asteroid) -> List[Vector2]:
    """Returns irregular polygon vertices in world space."""
    # Generate deterministic irregular polygon from shape_seed
    rng = random.Random(asteroid.shape_seed)
    radius = asteroid.SIZE_RADII[asteroid.size]
    num_vertices = rng.randint(8, 12)  # 8-12 sided polygon
    
    points = []
    for i in range(num_vertices):
        angle = (360.0 / num_vertices) * i
        # Add random variance to radius (±20%)
        r = radius * rng.uniform(0.8, 1.2)
        point = Vector2(r, 0).rotate(angle + asteroid.rotation) + asteroid.position
        points.append(point)
    return points
```

**State Transitions**:
- **Drifting** → **Hit by Bullet**: Collision detected
- **Hit (LARGE)** → **Split into 2 MEDIUM**: Spawn 2 medium at ±60° from original trajectory
- **Hit (MEDIUM)** → **Split into 2 SMALL**: Spawn 2 small at ±60° from original trajectory
- **Hit (SMALL)** → **Destroyed**: No split, increment score by 1

**Split Mechanics** (from spec clarifications):
```python
def split(parent: Asteroid) -> List[Asteroid]:
    """Split asteroid into two smaller asteroids."""
    if parent.size == AsteroidSize.SMALL:
        return []  # Small asteroids don't split
    
    # Determine child size
    child_size = {
        AsteroidSize.LARGE: AsteroidSize.MEDIUM,
        AsteroidSize.MEDIUM: AsteroidSize.SMALL,
    }[parent.size]
    
    # Calculate velocities (±60° from parent direction, ±20% magnitude)
    parent_angle = parent.velocity.angle()
    parent_speed = parent.velocity.length()
    
    child1_angle = parent_angle + 60.0
    child2_angle = parent_angle - 60.0
    
    child1_speed = parent_speed * random.uniform(0.8, 1.2)
    child2_speed = parent_speed * random.uniform(0.8, 1.2)
    
    return [
        Asteroid(
            position=parent.position,
            velocity=Vector2(child1_speed, 0).rotate(child1_angle),
            size=child_size,
            rotation=random.uniform(0, 360),
            rotation_speed=random.uniform(-90, 90),
            shape_seed=random.randint(0, 999999),
            base_speed=parent.base_speed,
        ),
        Asteroid(
            position=parent.position,
            velocity=Vector2(child2_speed, 0).rotate(child2_angle),
            size=child_size,
            rotation=random.uniform(0, 360),
            rotation_speed=random.uniform(-90, 90),
            shape_seed=random.randint(0, 999999),
            base_speed=parent.base_speed,
        ),
    ]
```

**Validation Rules**:
- Position must wrap at screen boundaries
- Velocity is constant (no acceleration)
- Size cannot be invalid enum value
- Shape seed must generate consistent polygon shape

---

### 3. Bullet

**Purpose**: Projectile fired by player ship

**Attributes**:
```python
@dataclass
class Bullet:
    position: Vector2          # (x, y) in screen coordinates
    velocity: Vector2          # (vx, vy) in pixels/second (constant)
    creation_time: float       # Timestamp when bullet was created
    lifetime: float = 3.0      # Seconds before despawn
    
    # Constants
    SPEED: float = 400.0       # pixels/second
    RADIUS: float = 2.0        # Visual size
```

**Lifecycle**:
```python
def is_expired(bullet: Bullet, current_time: float) -> bool:
    """Check if bullet has exceeded its lifetime."""
    return (current_time - bullet.creation_time) >= bullet.lifetime
```

**State Transitions**:
- **Flying** → **Expired**: 3 seconds elapsed
- **Flying** → **Hit Asteroid**: Collision detected, bullet destroyed

**Validation Rules**:
- Position must wrap at screen boundaries
- Velocity is constant (no acceleration)
- Lifetime always 3.0 seconds (from spec clarification)

---

### 4. GameState

**Purpose**: Singleton managing overall game state

**Attributes**:
```python
from enum import Enum

class GamePhase(Enum):
    PLAYING = "playing"
    GAME_OVER = "game_over"

@dataclass
class GameState:
    ship: Ship
    asteroids: List[Asteroid]
    bullets: List[Bullet]
    score: int
    lives: int
    wave: int
    phase: GamePhase
    time: float  # Current game time in seconds
    
    # Constants
    STARTING_LIVES: int = 3
    WAVE_1_ASTEROID_COUNT: int = 4
```

**Wave Progression Logic** (from spec clarifications):
```python
def spawn_next_wave(state: GameState) -> None:
    """Spawn asteroids for the next wave."""
    state.wave += 1
    
    # Number of asteroids: wave 1 = 4, wave 2 = 5, wave 3 = 6, ...
    asteroid_count = state.WAVE_1_ASTEROID_COUNT + (state.wave - 1)
    
    # Velocity increase: 10% per wave
    base_speed = CONSTANTS.ASTEROID_BASE_SPEED * (1.0 + 0.10 * (state.wave - 1))
    
    # Spawn asteroids
    for _ in range(asteroid_count):
        # Random position outside center safe zone
        pos = get_safe_spawn_position()
        # Random direction
        angle = random.uniform(0, 360)
        velocity = Vector2(base_speed, 0).rotate(angle)
        
        asteroid = Asteroid(
            position=pos,
            velocity=velocity,
            size=AsteroidSize.LARGE,
            rotation=random.uniform(0, 360),
            rotation_speed=random.uniform(-90, 90),
            shape_seed=random.randint(0, 999999),
            base_speed=base_speed,
        )
        state.asteroids.append(asteroid)
```

**State Transitions**:
- **PLAYING** → **GAME_OVER**: Lives reach 0
- **PLAYING** → **PLAYING**: All asteroids destroyed (spawn next wave)

**Validation Rules**:
- Score cannot be negative
- Lives in range [0, STARTING_LIVES]
- Wave number always positive
- Asteroids list can be empty (triggers wave spawn)

---

## Supporting Types

### Vector2

**Purpose**: 2D vector for positions and velocities

```python
from dataclasses import dataclass
import math

@dataclass
class Vector2:
    x: float
    y: float
    
    def __add__(self, other: 'Vector2') -> 'Vector2':
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: 'Vector2') -> 'Vector2':
        return Vector2(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float) -> 'Vector2':
        return Vector2(self.x * scalar, self.y * scalar)
    
    def length(self) -> float:
        return math.sqrt(self.x**2 + self.y**2)
    
    def normalize(self) -> 'Vector2':
        length = self.length()
        if length == 0:
            return Vector2(0, 0)
        return Vector2(self.x / length, self.y / length)
    
    def rotate(self, degrees: float) -> 'Vector2':
        """Rotate vector by given degrees."""
        radians = math.radians(degrees)
        cos_a = math.cos(radians)
        sin_a = math.sin(radians)
        return Vector2(
            self.x * cos_a - self.y * sin_a,
            self.x * sin_a + self.y * cos_a
        )
    
    def angle(self) -> float:
        """Return angle in degrees."""
        return math.degrees(math.atan2(self.y, self.x))
    
    def wrap(self, width: float, height: float) -> 'Vector2':
        """Wrap position to screen boundaries (toroidal)."""
        return Vector2(
            self.x % width,
            self.y % height
        )
```

---

## Entity Relationships

```
GameState
├── owns: Ship (1)
├── owns: List[Asteroid] (0..50)
└── owns: List[Bullet] (0..20)

Ship
├── creates: Bullet (via firing)
└── destroyed_by: Asteroid (collision)

Asteroid
├── destroyed_by: Bullet (collision)
└── creates: List[Asteroid] (0 or 2, via splitting)

Bullet
├── destroys: Asteroid (collision)
└── created_by: Ship
```

**Lifecycle Dependencies**:
1. Ship fires → Bullet created
2. Bullet hits Asteroid → Both destroyed (+ possible Asteroid split)
3. Asteroid hits Ship → Ship destroyed, life lost
4. All Asteroids destroyed → Next wave spawns
5. Lives reach 0 → Game over

---

## Serialization Support

For testing and potential replay features, all entities must be serializable:

```python
# GameState can be converted to/from dict
def to_dict(state: GameState) -> dict:
    return {
        'ship': asdict(state.ship),
        'asteroids': [asdict(a) for a in state.asteroids],
        'bullets': [asdict(b) for b in state.bullets],
        'score': state.score,
        'lives': state.lives,
        'wave': state.wave,
        'phase': state.phase.value,
        'time': state.time,
    }

def from_dict(data: dict) -> GameState:
    # Reconstruct GameState from dict
    ...
```

**Use Cases**:
- Test fixtures: Load known game states
- Debugging: Save/load states to reproduce issues
- Future replay system: Record game state history

---

## Summary

**Entities Defined**: 4 (Ship, Asteroid, Bullet, GameState)  
**Supporting Types**: 1 (Vector2)  
**State Transitions**: Fully documented for all entities  
**Validation Rules**: Specified for all attributes  
**Relationships**: Clear ownership and interaction patterns  

**Next**: Define contracts/ (if applicable) and quickstart.md
