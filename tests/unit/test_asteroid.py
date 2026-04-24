"""Unit tests for Asteroid entity."""

import math
import random

import pytest

from src.config.constants import CONSTANTS, AsteroidSize, get_asteroid_radius
from src.entities.asteroid import Asteroid
from src.utils.math import Vector2


class TestAsteroidCreation:
    """Test asteroid creation and initialization."""

    def test_create_large_asteroid(self) -> None:
        """Test creating a large asteroid."""
        pos = Vector2(100.0, 200.0)
        vel = Vector2(50.0, 30.0)

        asteroid = Asteroid(position=pos, velocity=vel, size=AsteroidSize.LARGE)

        assert asteroid.position == pos
        assert asteroid.velocity == vel
        assert asteroid.size == AsteroidSize.LARGE

    def test_create_medium_asteroid(self) -> None:
        """Test creating a medium asteroid."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.MEDIUM
        )

        assert asteroid.size == AsteroidSize.MEDIUM

    def test_create_small_asteroid(self) -> None:
        """Test creating a small asteroid."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.SMALL
        )

        assert asteroid.size == AsteroidSize.SMALL

    def test_asteroid_has_rotation(self) -> None:
        """Test that asteroid has initial rotation."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.LARGE
        )

        assert 0 <= asteroid.rotation <= 360

    def test_asteroid_has_rotation_speed(self) -> None:
        """Test that asteroid has rotation speed."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.LARGE
        )

        min_rot, max_rot = CONSTANTS.ASTEROID_ROTATION_SPEED_RANGE
        assert min_rot <= asteroid.rotation_speed <= max_rot

    def test_asteroid_generates_shape_seed(self) -> None:
        """Test that asteroid generates a shape seed."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.LARGE
        )

        assert asteroid.shape_seed is not None
        assert 0 <= asteroid.shape_seed <= 999999

    def test_asteroid_with_explicit_shape_seed(self) -> None:
        """Test creating asteroid with explicit shape seed."""
        seed = 12345
        asteroid = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            shape_seed=seed,
        )

        assert asteroid.shape_seed == seed


class TestAsteroidShapeGeneration:
    """Test asteroid shape generation (deterministic from seed)."""

    def test_shape_has_vertices(self) -> None:
        """Test that asteroid shape has vertices."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.LARGE
        )

        vertices = asteroid.get_vertices()
        assert len(vertices) >= CONSTANTS.ASTEROID_VERTICES_MIN
        assert len(vertices) <= CONSTANTS.ASTEROID_VERTICES_MAX

    def test_shape_is_deterministic_from_seed(self) -> None:
        """Test that same seed produces same shape."""
        seed = 42
        asteroid1 = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            shape_seed=seed,
        )
        asteroid2 = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            shape_seed=seed,
        )

        # Set same rotation to compare shape without rotation variance
        asteroid1.rotation = 0.0
        asteroid2.rotation = 0.0

        vertices1 = asteroid1.get_vertices()
        vertices2 = asteroid2.get_vertices()

        assert len(vertices1) == len(vertices2)
        for v1, v2 in zip(vertices1, vertices2):
            assert v1 == v2

    def test_different_seeds_produce_different_shapes(self) -> None:
        """Test that different seeds produce different shapes."""
        asteroid1 = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            shape_seed=42,
        )
        asteroid2 = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            shape_seed=99,
        )

        vertices1 = asteroid1.get_vertices()
        vertices2 = asteroid2.get_vertices()

        # Shapes should be different (at least one vertex differs)
        assert vertices1 != vertices2

    def test_large_asteroid_has_larger_shape(self) -> None:
        """Test that large asteroids have larger collision radius."""
        large = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.LARGE
        )
        medium = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.MEDIUM
        )

        assert large.get_collision_radius() > medium.get_collision_radius()

    def test_medium_asteroid_has_larger_shape_than_small(self) -> None:
        """Test that medium asteroids are larger than small."""
        medium = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.MEDIUM
        )
        small = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.SMALL
        )

        assert medium.get_collision_radius() > small.get_collision_radius()


class TestAsteroidRotation:
    """Test asteroid rotation mechanics."""

    def test_rotation_updates_over_time(self) -> None:
        """Test that rotation angle changes over time."""
        asteroid = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            rotation_speed=90.0,  # 90 deg/s
        )

        initial_rotation = asteroid.rotation

        asteroid.update_rotation(1.0)  # 1 second

        # Rotation should have changed by 90 degrees
        expected = initial_rotation + 90.0
        assert abs(asteroid.rotation - expected) < 0.1

    def test_rotation_with_negative_speed(self) -> None:
        """Test rotation with negative rotation speed (clockwise)."""
        asteroid = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            rotation_speed=-45.0,  # Clockwise
        )

        initial_rotation = asteroid.rotation

        asteroid.update_rotation(1.0)

        # Rotation should decrease
        assert asteroid.rotation < initial_rotation


class TestAsteroidSplitting:
    """Test asteroid split mechanics."""

    def test_small_asteroid_does_not_split(self) -> None:
        """Test that small asteroids don't split."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2(50.0, 0.0), size=AsteroidSize.SMALL
        )

        children = asteroid.split()

        assert len(children) == 0

    def test_large_asteroid_splits_into_two_medium(self) -> None:
        """Test that large asteroid splits into 2 medium asteroids."""
        asteroid = Asteroid(
            position=Vector2(100.0, 100.0),
            velocity=Vector2(50.0, 0.0),
            size=AsteroidSize.LARGE,
        )

        children = asteroid.split()

        assert len(children) == 2
        assert all(child.size == AsteroidSize.MEDIUM for child in children)

    def test_medium_asteroid_splits_into_two_small(self) -> None:
        """Test that medium asteroid splits into 2 small asteroids."""
        asteroid = Asteroid(
            position=Vector2(100.0, 100.0),
            velocity=Vector2(50.0, 0.0),
            size=AsteroidSize.MEDIUM,
        )

        children = asteroid.split()

        assert len(children) == 2
        assert all(child.size == AsteroidSize.SMALL for child in children)

    def test_split_children_spawn_at_parent_position(self) -> None:
        """Test that child asteroids spawn at parent position."""
        parent_pos = Vector2(200.0, 300.0)
        asteroid = Asteroid(
            position=parent_pos, velocity=Vector2(50.0, 0.0), size=AsteroidSize.LARGE
        )

        children = asteroid.split()

        for child in children:
            assert child.position == parent_pos

    def test_split_children_have_different_velocities(self) -> None:
        """Test that child asteroids have different velocity directions."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2(50.0, 0.0), size=AsteroidSize.LARGE
        )

        children = asteroid.split()

        # Children should have different velocity directions
        assert children[0].velocity != children[1].velocity

    def test_split_angle_approximately_120_degrees(self) -> None:
        """Test that split children are approximately 120° apart (±60° from parent)."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2(50.0, 0.0), size=AsteroidSize.LARGE
        )

        children = asteroid.split()

        # Get angles of child velocities
        angle1 = children[0].velocity.angle()
        angle2 = children[1].velocity.angle()

        # Angle difference should be approximately 120 degrees
        angle_diff = abs(angle1 - angle2)
        # Normalize to 0-180 range
        if angle_diff > 180:
            angle_diff = 360 - angle_diff

        expected_split = 2 * CONSTANTS.ASTEROID_SPLIT_ANGLE  # ±60° = 120° total
        assert abs(angle_diff - expected_split) < 10.0  # Allow some variance

    def test_split_velocity_has_variance(self) -> None:
        """Test that split children have velocity variance (±20%)."""
        # Set seed for deterministic testing
        random.seed(42)

        parent_speed = 100.0
        asteroid = Asteroid(
            position=Vector2.zero(),
            velocity=Vector2(parent_speed, 0.0),
            size=AsteroidSize.LARGE,
        )

        children = asteroid.split()

        # Children should have speeds within ±20% of parent
        for child in children:
            child_speed = child.velocity.length()
            min_speed = parent_speed * (1.0 - CONSTANTS.ASTEROID_SPEED_VARIANCE)
            max_speed = parent_speed * (1.0 + CONSTANTS.ASTEROID_SPEED_VARIANCE)
            assert min_speed <= child_speed <= max_speed


class TestAsteroidCollision:
    """Test asteroid collision properties."""

    def test_get_collision_radius_large(self) -> None:
        """Test collision radius for large asteroid."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.LARGE
        )

        radius = asteroid.get_collision_radius()
        # Collision radius includes variance buffer (base * 1.2)
        expected = CONSTANTS.ASTEROID_RADIUS_LARGE * 1.2
        assert radius == expected

    def test_get_collision_radius_medium(self) -> None:
        """Test collision radius for medium asteroid."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.MEDIUM
        )

        radius = asteroid.get_collision_radius()
        # Collision radius includes variance buffer
        expected = CONSTANTS.ASTEROID_RADIUS_MEDIUM * 1.2
        assert radius == expected

    def test_get_collision_radius_small(self) -> None:
        """Test collision radius for small asteroid."""
        asteroid = Asteroid(
            position=Vector2.zero(), velocity=Vector2.zero(), size=AsteroidSize.SMALL
        )

        radius = asteroid.get_collision_radius()
        # Collision radius includes variance buffer
        expected = CONSTANTS.ASTEROID_RADIUS_SMALL * 1.2
        assert radius == expected


class TestAsteroidRendering:
    """Test asteroid rendering geometry."""

    def test_vertices_positioned_at_asteroid_location(self) -> None:
        """Test that vertices are centered around asteroid position."""
        pos = Vector2(400.0, 300.0)
        asteroid = Asteroid(position=pos, velocity=Vector2.zero(), size=AsteroidSize.LARGE)

        vertices = asteroid.get_vertices()

        # Average of vertices should be approximately asteroid position
        # Note: Due to radius variance, center may be slightly off
        avg_x = sum(v.x for v in vertices) / len(vertices)
        avg_y = sum(v.y for v in vertices) / len(vertices)

        # Allow larger tolerance due to irregular shape variance
        assert abs(avg_x - pos.x) < 2.0
        assert abs(avg_y - pos.y) < 2.0

    def test_vertices_rotate_with_asteroid(self) -> None:
        """Test that vertices rotate when asteroid rotates."""
        asteroid = Asteroid(
            position=Vector2(100.0, 100.0),
            velocity=Vector2.zero(),
            size=AsteroidSize.LARGE,
            shape_seed=42,
        )

        vertices_before = asteroid.get_vertices()
        asteroid.update_rotation(1.0)
        vertices_after = asteroid.get_vertices()

        # Vertices should be different after rotation
        assert vertices_before != vertices_after
