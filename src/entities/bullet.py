"""Bullet entity - projectile fired by ship.

Constitution principle: Entity-Component Pattern.
"""

from dataclasses import dataclass

from src.config.constants import CONSTANTS
from src.utils.math import Vector2


@dataclass
class Bullet:
    """Bullet projectile entity."""

    position: Vector2
    velocity: Vector2
    creation_time: float  # Time when bullet was created (for lifetime tracking)
    previous_position: Vector2 | None = None  # Position from last frame (for swept collision)

    lifetime: float = CONSTANTS.BULLET_LIFETIME  # seconds

    def __init__(self, position: Vector2, velocity: Vector2, current_time: float = 0.0) -> None:
        """Initialize bullet.

        Args:
            position: Initial position
            velocity: Initial velocity
            current_time: Current game time (for lifetime tracking)
        """
        self.position = position
        self.velocity = velocity
        self.creation_time = current_time
        self.previous_position = None  # No previous position on first frame
        self.lifetime = CONSTANTS.BULLET_LIFETIME

    def is_expired(self, current_time: float) -> bool:
        """Check if bullet has exceeded its lifetime.

        Args:
            current_time: Current game time

        Returns:
            True if bullet should be removed
        """
        age = current_time - self.creation_time
        return age >= self.lifetime

    def get_collision_radius(self) -> float:
        """Get collision radius for bullet.

        Returns:
            Collision radius in pixels
        """
        return CONSTANTS.BULLET_RADIUS

    def get_vertices(self) -> list[Vector2]:
        """Get bullet vertices for rendering (small circle represented as vertices).

        Returns:
            List of vertices forming a small diamond
        """
        # Represent bullet as small diamond for vector rendering
        radius = CONSTANTS.BULLET_RADIUS
        return [
            Vector2(self.position.x, self.position.y - radius),  # Top
            Vector2(self.position.x + radius, self.position.y),  # Right
            Vector2(self.position.x, self.position.y + radius),  # Bottom
            Vector2(self.position.x - radius, self.position.y),  # Left
        ]
