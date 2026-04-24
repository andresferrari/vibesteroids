"""Game constants and tuning parameters.

All magic numbers are externalized here for easy gameplay tuning.
Constitution principle: No magic numbers in code.
"""

from dataclasses import dataclass
from enum import Enum


class AsteroidSize(Enum):
    """Asteroid size tiers."""

    LARGE = 3
    MEDIUM = 2
    SMALL = 1


@dataclass(frozen=True)
class GameConstants:
    """Game constants for tuning gameplay feel and difficulty."""

    # Display settings
    SCREEN_WIDTH: int = 800
    SCREEN_HEIGHT: int = 600
    FPS: int = 60

    # Colors (monochrome vector graphics)
    COLOR_BACKGROUND: tuple[int, int, int] = (0, 0, 0)  # Black
    COLOR_FOREGROUND: tuple[int, int, int] = (255, 255, 255)  # White

    # Ship physics
    SHIP_ROTATION_SPEED: float = 180.0  # degrees/second
    SHIP_ROTATION_ACCEL: float = 1200.0  # degrees/second² (angular acceleration - very high for minimal inertia)
    SHIP_ROTATION_DRAG: float = 0.40  # Angular velocity drag (lower = more friction, almost no inertia)
    SHIP_MAX_ROTATION_SPEED: float = 250.0  # Max degrees/second
    SHIP_THRUST_ACCEL: float = 200.0  # pixels/second²
    SHIP_MAX_SPEED: float = 300.0  # pixels/second
    SHIP_SIZE: float = 20.0  # Triangle base size in pixels
    SHIP_DRAG: float = 0.99  # Velocity multiplier per second (slight drag)

    # Ship gameplay
    SHIP_FIRE_RATE: float = 5.0  # bullets/second
    SHIP_FIRE_COOLDOWN: float = 1.0 / 5.0  # seconds between shots (0.2s)
    SHIP_RESPAWN_DELAY: float = 0.5  # seconds before respawn after death
    SHIP_INVINCIBILITY_TIME: float = 2.0  # seconds of invincibility after respawn

    # Bullet physics
    BULLET_SPEED: float = 400.0  # pixels/second
    BULLET_LIFETIME: float = 3.0  # seconds before despawn
    BULLET_RADIUS: float = 2.0  # Visual radius in pixels

    # Asteroid physics (base values for wave 1)
    ASTEROID_BASE_SPEED: float = 50.0  # pixels/second for wave 1
    ASTEROID_SPEED_VARIANCE: float = 0.20  # ±20% velocity variance on split
    ASTEROID_ROTATION_SPEED_RANGE: tuple[float, float] = (-90.0, 90.0)  # degrees/second

    # Asteroid sizes (radii for collision detection)
    ASTEROID_RADIUS_LARGE: float = 40.0
    ASTEROID_RADIUS_MEDIUM: float = 20.0
    ASTEROID_RADIUS_SMALL: float = 10.0

    # Asteroid split mechanics
    ASTEROID_SPLIT_ANGLE: float = 60.0  # degrees from parent direction (±60°)

    # Asteroid shape generation
    ASTEROID_VERTICES_MIN: int = 8
    ASTEROID_VERTICES_MAX: int = 12
    ASTEROID_RADIUS_VARIANCE: float = 0.20  # ±20% variance in vertex positions

    # Wave progression
    WAVE_1_ASTEROID_COUNT: int = 4  # Starting number of large asteroids
    WAVE_ASTEROID_INCREMENT: int = 1  # +1 asteroid per wave
    WAVE_SPEED_INCREASE: float = 0.10  # +10% speed per wave

    # Safe spawn zone (center area where asteroids won't initially spawn)
    SAFE_ZONE_RADIUS: float = 150.0  # pixels from center

    # Gameplay
    STARTING_LIVES: int = 3
    SCORE_PER_SMALL_ASTEROID: int = 1

    # Visual effects
    THRUST_FLAME_BASE_LENGTH: float = 8.0  # Base flame length when thrusting
    THRUST_FLAME_MAX_LENGTH: float = 15.0  # Max flame length at high velocity
    THRUST_FLAME_WIDTH: float = 6.0  # Flame width at base
    SIDE_THRUSTER_LENGTH: float = 6.0  # Side thruster flame length
    SIDE_THRUSTER_WIDTH: float = 3.0  # Side thruster flame width
    EXPLOSION_PARTICLE_COUNT: int = 12  # Number of debris particles
    EXPLOSION_PARTICLE_SPEED: float = 100.0  # Initial speed of debris
    EXPLOSION_LIFETIME: float = 0.8  # Seconds before explosion fades

    # Performance
    SPATIAL_HASH_CELL_SIZE: float = 100.0  # Cell size for spatial partitioning
    SPATIAL_HASH_THRESHOLD: int = 50  # Enable spatial hashing when entity count > this

    # Audio
    AUDIO_ENABLED: bool = True  # Enable/disable all audio
    AUDIO_SAMPLE_RATE: int = 22050  # Sample rate for generated sounds
    AUDIO_CHANNELS: int = 1  # Mono audio
    AUDIO_BUFFER_SIZE: int = 256  # Buffer size for audio playback (lower = less latency)
    
    # Sound volumes (0.0 to 1.0)
    THRUST_VOLUME: float = 0.25  # Main engine thrust sound
    SIDE_THRUSTER_VOLUME: float = 0.15  # Side thruster sound (softer)
    EXPLOSION_VOLUME: float = 0.5  # Explosion effects
    SHOOT_VOLUME: float = 0.4  # Bullet firing
    WAVE_CLEAR_VOLUME: float = 0.6  # Wave completion sound
    GAME_OVER_VOLUME: float = 0.7  # Game over sound

    # Visual effects colors
    COLOR_THRUST_FLAME: tuple[int, int, int] = (255, 220, 0)  # Yellow/orange flame


# Global constant instance
CONSTANTS = GameConstants()


def get_asteroid_radius(size: AsteroidSize) -> float:
    """Get the collision radius for a given asteroid size.
    
    Note: Returns radius including variance to account for irregular shape.
    """
    # Add variance buffer to collision radius (vertices can extend beyond base radius)
    variance_multiplier = 1.0 + CONSTANTS.ASTEROID_RADIUS_VARIANCE
    
    if size == AsteroidSize.LARGE:
        return CONSTANTS.ASTEROID_RADIUS_LARGE * variance_multiplier
    elif size == AsteroidSize.MEDIUM:
        return CONSTANTS.ASTEROID_RADIUS_MEDIUM * variance_multiplier
    else:  # SMALL
        return CONSTANTS.ASTEROID_RADIUS_SMALL * variance_multiplier
