"""Asteroid entity - destructible space rocks.

Constitution principle: Entity-Component Pattern, Deterministic Simulation.
"""

import math
import random
from dataclasses import dataclass

from src.config.constants import CONSTANTS, AsteroidSize, get_asteroid_radius
from src.utils.math import Vector2


@dataclass
class Asteroid:
    """Asteroid entity."""

    position: Vector2
    velocity: Vector2
    size: AsteroidSize
    rotation: float  # Current rotation angle in degrees
    rotation_speed: float  # Rotation speed in degrees/second
    shape_seed: int  # Seed for deterministic shape generation

    # Cached shape vertices (generated once from seed)
    _vertices: list[Vector2] | None = None

    def __init__(
        self,
        position: Vector2,
        velocity: Vector2,
        size: AsteroidSize,
        shape_seed: int | None = None,
        rotation_speed: float | None = None,
    ) -> None:
        """Initialize asteroid.

        Args:
            position: Initial position
            velocity: Initial velocity
            size: Asteroid size (LARGE, MEDIUM, or SMALL)
            shape_seed: Seed for shape generation (random if None)
            rotation_speed: Rotation speed in deg/s (random if None)
        """
        self.position = position
        self.velocity = velocity
        self.size = size
        self.rotation = random.uniform(0, 360)

        # Generate random shape seed if not provided
        if shape_seed is None:
            shape_seed = random.randint(0, 999999)
        self.shape_seed = shape_seed

        # Generate random rotation speed if not provided
        if rotation_speed is None:
            min_rot, max_rot = CONSTANTS.ASTEROID_ROTATION_SPEED_RANGE
            rotation_speed = random.uniform(min_rot, max_rot)
        self.rotation_speed = rotation_speed

        # Generate shape vertices
        self._vertices = None
        self._generate_shape()

    def _generate_shape(self) -> None:
        """Generate asteroid polygon shape from seed (deterministic)."""
        # Use shape seed for deterministic generation
        rng = random.Random(self.shape_seed)

        # Number of vertices
        num_vertices = rng.randint(
            CONSTANTS.ASTEROID_VERTICES_MIN, CONSTANTS.ASTEROID_VERTICES_MAX
        )

        # Base radius for this asteroid size
        base_radius = get_asteroid_radius(self.size)

        # Generate vertices around a circle with random variance
        vertices = []
        angle_step = 360.0 / num_vertices

        for i in range(num_vertices):
            angle = i * angle_step
            # Add random variance to radius (±20%)
            radius_variance = rng.uniform(
                1.0 - CONSTANTS.ASTEROID_RADIUS_VARIANCE,
                1.0 + CONSTANTS.ASTEROID_RADIUS_VARIANCE,
            )
            radius = base_radius * radius_variance

            # Convert polar to cartesian
            radians = math.radians(angle)
            x = math.cos(radians) * radius
            y = math.sin(radians) * radius
            vertices.append(Vector2(x, y))

        self._vertices = vertices

    def update_rotation(self, dt: float) -> None:
        """Update asteroid rotation.

        Args:
            dt: Delta time in seconds
        """
        self.rotation += self.rotation_speed * dt

    def get_vertices(self) -> list[Vector2]:
        """Get asteroid vertices for rendering (rotated and positioned).

        Returns:
            List of vertex positions in world space
        """
        if self._vertices is None:
            self._generate_shape()

        assert self._vertices is not None

        # Rotate and translate vertices
        world_vertices = []
        for vertex in self._vertices:
            # Rotate vertex by current rotation
            # Note: Using negative rotation for pygame coordinate system
            rotated = vertex.rotate(-self.rotation)
            # Translate to asteroid position
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices

    def get_collision_radius(self) -> float:
        """Get collision radius for asteroid.

        Returns:
            Collision radius in pixels
        """
        return get_asteroid_radius(self.size)

    def split(self) -> list["Asteroid"]:
        """Split asteroid into smaller pieces when destroyed.

        Returns:
            List of 2 smaller asteroids, or empty list if asteroid was SMALL
        """
        if self.size == AsteroidSize.SMALL:
            # Small asteroids don't split
            return []

        # Determine new size
        if self.size == AsteroidSize.LARGE:
            new_size = AsteroidSize.MEDIUM
        else:  # MEDIUM
            new_size = AsteroidSize.SMALL

        # Create 2 child asteroids
        children = []
        split_angle = CONSTANTS.ASTEROID_SPLIT_ANGLE

        for offset_angle in [-split_angle, split_angle]:
            # Calculate split direction (relative to parent velocity)
            direction_angle = self.velocity.angle() + offset_angle
            direction = Vector2.from_angle(direction_angle, 1.0)

            # Calculate split velocity with variance (±20%)
            velocity_variance = random.uniform(
                1.0 - CONSTANTS.ASTEROID_SPEED_VARIANCE,
                1.0 + CONSTANTS.ASTEROID_SPEED_VARIANCE,
            )
            child_speed = self.velocity.length() * velocity_variance
            child_velocity = direction * child_speed

            # Create child asteroid at parent position
            child = Asteroid(
                position=Vector2(self.position.x, self.position.y),
                velocity=child_velocity,
                size=new_size,
            )
            children.append(child)

        return children
