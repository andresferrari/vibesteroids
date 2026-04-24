"""Runtime settings and CLI configuration.

Settings that can be modified at runtime or via command-line arguments.
Constitution principle: Externalize configuration.
"""

from dataclasses import dataclass


@dataclass
class Settings:
    """Runtime settings for the game."""

    # Display
    fullscreen: bool = False
    vsync: bool = True

    # Debug
    debug_mode: bool = False
    show_fps: bool = False
    show_collision_boxes: bool = False
    show_spatial_grid: bool = False

    # Audio
    audio_enabled: bool = True

    # Determinism
    rng_seed: int | None = None  # None = random, int = fixed seed for testing

    # Testing/Cheat modes
    god_mode: bool = False  # Invincibility for testing

    # Performance profiling
    enable_profiling: bool = False


# Global settings instance (modified by CLI args in main.py)
settings = Settings()
