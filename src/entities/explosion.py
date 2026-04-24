"""Explosion effect - visual debris when ship is destroyed.

Constitution principle: Entity-Component Pattern.
"""

import math
import random
from dataclasses import dataclass

from src.config.constants import CONSTANTS
from src.utils.math import Vector2


@dataclass
class ExplosionParticle:
    """Single particle in an explosion."""

    position: Vector2
    velocity: Vector2
    lifetime: float  # Remaining lifetime


class Explosion:
    """Explosion effect with particle debris."""

    def __init__(self, position: Vector2) -> None:
        """Initialize explosion at position.

        Args:
            position: Center position of explosion
        """
        self.position = position
        self.particles: list[ExplosionParticle] = []
        self.creation_time = 0.0
        self.lifetime = CONSTANTS.EXPLOSION_LIFETIME

        # Generate particles in all directions
        for i in range(CONSTANTS.EXPLOSION_PARTICLE_COUNT):
            angle = (360.0 / CONSTANTS.EXPLOSION_PARTICLE_COUNT) * i
            # Add some randomness to angle
            angle += random.uniform(-15, 15)

            # Random speed variance
            speed = CONSTANTS.EXPLOSION_PARTICLE_SPEED * random.uniform(0.8, 1.2)
            velocity = Vector2.from_angle(angle, speed)

            particle = ExplosionParticle(
                position=Vector2(position.x, position.y),
                velocity=velocity,
                lifetime=self.lifetime,
            )
            self.particles.append(particle)

    def update(self, dt: float) -> None:
        """Update explosion particles.

        Args:
            dt: Delta time in seconds
        """
        for particle in self.particles:
            # Update position
            particle.position = particle.position + particle.velocity * dt
            
            # Apply drag/deceleration
            particle.velocity = particle.velocity * 0.95
            
            # Update lifetime
            particle.lifetime -= dt

    def is_finished(self) -> bool:
        """Check if explosion has finished.

        Returns:
            True if explosion should be removed
        """
        return all(p.lifetime <= 0 for p in self.particles)

    def get_particle_positions(self) -> list[tuple[Vector2, float]]:
        """Get particle positions and their alpha (based on remaining lifetime).

        Returns:
            List of (position, alpha) tuples where alpha is 0.0-1.0
        """
        result = []
        for particle in self.particles:
            if particle.lifetime > 0:
                alpha = particle.lifetime / self.lifetime
                result.append((particle.position, alpha))
        return result
