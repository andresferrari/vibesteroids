"""Unit tests for physics system."""

from dataclasses import dataclass

import pytest

from src.systems.physics import PhysicsSystem
from src.utils.math import Vector2


@dataclass
class MockPhysicsEntity:
    """Mock entity for testing physics."""

    position: Vector2
    velocity: Vector2


class TestPhysicsSystemMovement:
    """Test basic physics movement."""

    def test_update_position_with_velocity(self) -> None:
        """Test that position updates based on velocity and dt."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)
        entity = MockPhysicsEntity(
            position=Vector2(100.0, 100.0),
            velocity=Vector2(50.0, 0.0),  # 50 pixels/second right
        )

        # Update for 1 second
        physics.update(entity, 1.0)

        # Position should move 50 pixels right
        assert entity.position.x == 150.0
        assert entity.position.y == 100.0

    def test_update_position_with_diagonal_velocity(self) -> None:
        """Test movement with diagonal velocity."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)
        entity = MockPhysicsEntity(
            position=Vector2(0.0, 0.0), velocity=Vector2(30.0, 40.0)  # 3-4-5 triangle
        )

        # Update for 1 second
        physics.update(entity, 1.0)

        # Position should move (30, 40)
        assert entity.position.x == 30.0
        assert entity.position.y == 40.0

    def test_fixed_timestep_consistency(self) -> None:
        """Test that multiple small steps equal one large step."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)

        # Entity 1: Update in one large step
        entity1 = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(60.0, 0.0))
        physics.update(entity1, 1.0)

        # Entity 2: Update in 60 small steps (60 FPS)
        entity2 = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(60.0, 0.0))
        dt = 1.0 / 60
        for _ in range(60):
            physics.update(entity2, dt)

        # Both should end up at same position
        assert abs(entity1.position.x - entity2.position.x) < 0.1
        assert abs(entity1.position.y - entity2.position.y) < 0.1


class TestPhysicsSystemWrapping:
    """Test screen boundary wrapping (toroidal topology)."""

    def test_wrap_right_edge(self) -> None:
        """Test wrapping when entity moves past right edge."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)
        entity = MockPhysicsEntity(position=Vector2(790.0, 300.0), velocity=Vector2(20.0, 0.0))

        physics.update(entity, 1.0)

        # Should wrap to left side: 790 + 20 = 810 → 10
        assert entity.position.x == 10.0
        assert entity.position.y == 300.0

    def test_wrap_bottom_edge(self) -> None:
        """Test wrapping when entity moves past bottom edge."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)
        entity = MockPhysicsEntity(position=Vector2(400.0, 590.0), velocity=Vector2(0.0, 20.0))

        physics.update(entity, 1.0)

        # Should wrap to top: 590 + 20 = 610 → 10
        assert entity.position.x == 400.0
        assert entity.position.y == 10.0

    def test_wrap_left_edge(self) -> None:
        """Test wrapping when entity moves past left edge."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)
        entity = MockPhysicsEntity(position=Vector2(10.0, 300.0), velocity=Vector2(-20.0, 0.0))

        physics.update(entity, 1.0)

        # Should wrap to right side: 10 - 20 = -10 → 790
        assert entity.position.x == 790.0
        assert entity.position.y == 300.0

    def test_wrap_top_edge(self) -> None:
        """Test wrapping when entity moves past top edge."""
        physics = PhysicsSystem(screen_width=800, screen_height=600)
        entity = MockPhysicsEntity(position=Vector2(400.0, 10.0), velocity=Vector2(0.0, -20.0))

        physics.update(entity, 1.0)

        # Should wrap to bottom: 10 - 20 = -10 → 590
        assert entity.position.x == 400.0
        assert entity.position.y == 590.0


class TestPhysicsSystemForces:
    """Test force application."""

    def test_apply_force_increases_velocity(self) -> None:
        """Test that applying force increases velocity."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(0.0, 0.0))

        # Apply force (acceleration) for 1 second
        force = Vector2(100.0, 0.0)  # 100 pixels/s²
        physics.apply_force(entity, force, 1.0)

        # Velocity should increase by force * dt
        assert entity.velocity.x == 100.0
        assert entity.velocity.y == 0.0

    def test_apply_force_with_small_timestep(self) -> None:
        """Test force application with small time-step."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(0.0, 0.0))

        # Apply force for 0.1 seconds
        force = Vector2(100.0, 0.0)
        physics.apply_force(entity, force, 0.1)

        # Velocity should increase by force * dt = 100 * 0.1 = 10
        assert entity.velocity.x == 10.0

    def test_apply_force_accumulates(self) -> None:
        """Test that multiple force applications accumulate."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(0.0, 0.0))

        force = Vector2(50.0, 0.0)

        # Apply force multiple times
        physics.apply_force(entity, force, 0.1)
        physics.apply_force(entity, force, 0.1)

        # Velocity should accumulate: 50 * 0.1 + 50 * 0.1 = 10
        assert entity.velocity.x == 10.0

    def test_apply_force_with_max_speed(self) -> None:
        """Test that max speed clamps velocity."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(
            position=Vector2(0.0, 0.0), velocity=Vector2(90.0, 0.0)  # Already near max
        )

        # Apply force that would exceed max speed
        force = Vector2(200.0, 0.0)
        physics.apply_force(entity, force, 1.0, max_speed=100.0)

        # Velocity should be clamped to max speed
        assert entity.velocity.length() <= 100.0


class TestPhysicsSystemDrag:
    """Test drag/friction application."""

    def test_apply_drag_reduces_velocity(self) -> None:
        """Test that drag reduces velocity over time."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(100.0, 0.0))

        initial_speed = entity.velocity.length()

        # Apply 99% drag (1% reduction per second) for 1 second
        physics.apply_drag(entity, 0.99, 1.0)

        # Velocity should be reduced
        assert entity.velocity.length() < initial_speed
        assert entity.velocity.x == 99.0  # 100 * 0.99

    def test_drag_over_multiple_frames(self) -> None:
        """Test drag application over multiple frames."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(100.0, 0.0))

        # Apply drag for 60 frames at 60 FPS
        dt = 1.0 / 60
        for _ in range(60):
            physics.apply_drag(entity, 0.99, dt)

        # After 1 second, velocity should be ~60% of original (0.99^60 ≈ 0.547)
        # Using 60 iterations of (1/60)s each
        expected = 100.0 * (0.99**1.0)
        assert abs(entity.velocity.x - expected) < 1.0

    def test_drag_preserves_direction(self) -> None:
        """Test that drag only reduces magnitude, not direction."""
        physics = PhysicsSystem()
        entity = MockPhysicsEntity(position=Vector2(0.0, 0.0), velocity=Vector2(30.0, 40.0))

        initial_angle = entity.velocity.angle()

        # Apply drag
        physics.apply_drag(entity, 0.95, 1.0)

        # Direction should be preserved
        assert abs(entity.velocity.angle() - initial_angle) < 0.1
