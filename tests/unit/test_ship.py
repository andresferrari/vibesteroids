"""Unit tests for Ship entity."""

import math

import pytest

from src.config.constants import CONSTANTS
from src.entities.ship import Ship
from src.systems.physics import PhysicsSystem
from src.utils.math import Vector2


class TestShipCreation:
    """Test ship creation and initialization."""

    def test_create_ship_with_defaults(self) -> None:
        """Test creating ship with default position and velocity."""
        ship = Ship()

        # Should be centered
        assert ship.position.x == CONSTANTS.SCREEN_WIDTH / 2
        assert ship.position.y == CONSTANTS.SCREEN_HEIGHT / 2

        # Should be stationary
        assert ship.velocity == Vector2.zero()

        # Should be pointing right (0 degrees)
        assert ship.rotation == 0.0

        # Should not be invincible
        assert not ship.is_invincible

        # Should have no fire cooldown
        assert ship.fire_cooldown == 0.0

    def test_create_ship_with_custom_position(self) -> None:
        """Test creating ship with custom position."""
        pos = Vector2(100.0, 200.0)
        ship = Ship(position=pos)

        assert ship.position == pos

    def test_create_ship_with_custom_velocity(self) -> None:
        """Test creating ship with custom velocity."""
        vel = Vector2(50.0, 30.0)
        ship = Ship(velocity=vel)

        assert ship.velocity == vel

    def test_create_ship_with_custom_rotation(self) -> None:
        """Test creating ship with custom rotation."""
        ship = Ship(rotation=45.0)

        assert ship.rotation == 45.0


class TestShipRotation:
    """Test ship rotation mechanics."""

    def test_rotate_left(self) -> None:
        """Test rotating ship counter-clockwise."""
        ship = Ship(rotation=0.0)
        dt = 1.0  # 1 second

        ship.rotate_left(dt)

        # Should rotate by SHIP_ROTATION_SPEED degrees
        assert ship.rotation == CONSTANTS.SHIP_ROTATION_SPEED

    def test_rotate_right(self) -> None:
        """Test rotating ship clockwise."""
        ship = Ship(rotation=0.0)
        dt = 1.0

        ship.rotate_right(dt)

        # Should rotate by -SHIP_ROTATION_SPEED degrees
        assert ship.rotation == -CONSTANTS.SHIP_ROTATION_SPEED

    def test_rotation_accumulates(self) -> None:
        """Test that rotation accumulates over multiple frames."""
        ship = Ship(rotation=0.0)
        dt = 1.0 / 60  # 60 FPS

        # Rotate left for 60 frames (1 second)
        for _ in range(60):
            ship.rotate_left(dt)

        # Should be approximately SHIP_ROTATION_SPEED degrees
        expected = CONSTANTS.SHIP_ROTATION_SPEED
        assert abs(ship.rotation - expected) < 1.0


class TestShipForwardVector:
    """Test ship forward direction calculation."""

    def test_forward_vector_at_zero_rotation(self) -> None:
        """Test forward vector when ship points right (0°)."""
        ship = Ship(rotation=0.0)
        forward = ship.get_forward_vector()

        # Ship visual points up, so rotation=0 should point up
        # In pygame coords: up = (0, -1)
        assert math.isclose(forward.x, 0.0, abs_tol=0.1)
        assert math.isclose(forward.y, -1.0, abs_tol=0.1)

    def test_forward_vector_at_90_degrees(self) -> None:
        """Test forward vector when ship rotated 90° counter-clockwise."""
        ship = Ship(rotation=90.0)
        forward = ship.get_forward_vector()

        # 90° CCW from up = left = (-1, 0)
        assert math.isclose(forward.x, -1.0, abs_tol=0.1)
        assert math.isclose(forward.y, 0.0, abs_tol=0.1)

    def test_forward_vector_is_normalized(self) -> None:
        """Test that forward vector has unit length."""
        ship = Ship(rotation=45.0)
        forward = ship.get_forward_vector()

        # Length should be 1.0
        assert math.isclose(forward.length(), 1.0, abs_tol=0.01)


class TestShipThrust:
    """Test ship thrust mechanics."""

    def test_thrust_increases_velocity(self) -> None:
        """Test that thrust increases velocity in forward direction."""
        ship = Ship(rotation=0.0)
        physics = PhysicsSystem()

        initial_speed = ship.velocity.length()

        ship.thrust(physics, 1.0)

        # Velocity should have increased
        assert ship.velocity.length() > initial_speed

    def test_thrust_respects_max_speed(self) -> None:
        """Test that thrust doesn't exceed max speed."""
        ship = Ship(rotation=0.0, velocity=Vector2(0.0, -CONSTANTS.SHIP_MAX_SPEED))
        physics = PhysicsSystem()

        # Try to thrust more
        ship.thrust(physics, 1.0)

        # Should not exceed max speed
        assert ship.velocity.length() <= CONSTANTS.SHIP_MAX_SPEED

    def test_thrust_in_rotated_direction(self) -> None:
        """Test that thrust applies in ship's facing direction."""
        ship = Ship(rotation=90.0)  # Pointing left
        physics = PhysicsSystem()

        ship.thrust(physics, 0.1)

        # Velocity should be primarily in left direction
        assert ship.velocity.x < 0  # Moving left


class TestShipFiring:
    """Test ship firing mechanics."""

    def test_can_fire_initially(self) -> None:
        """Test that ship can fire initially."""
        ship = Ship()

        assert ship.can_fire()

    def test_cannot_fire_during_cooldown(self) -> None:
        """Test that ship cannot fire during cooldown."""
        ship = Ship()

        ship.fire_bullet()

        assert not ship.can_fire()
        assert ship.fire_cooldown > 0

    def test_fire_bullet_returns_velocity(self) -> None:
        """Test that firing returns bullet velocity."""
        ship = Ship(rotation=0.0, velocity=Vector2.zero())

        bullet_vel = ship.fire_bullet()

        # Bullet should have velocity in forward direction
        assert bullet_vel.length() > 0

    def test_fire_bullet_inherits_ship_velocity(self) -> None:
        """Test that bullet inherits ship's velocity."""
        ship_vel = Vector2(100.0, 0.0)
        ship = Ship(rotation=0.0, velocity=ship_vel)

        bullet_vel = ship.fire_bullet()

        # Bullet should have ship velocity + bullet speed
        # Total speed should be greater than ship speed
        assert bullet_vel.length() > ship_vel.length()

    def test_cooldown_updates_over_time(self) -> None:
        """Test that cooldown decrements over time."""
        ship = Ship()
        ship.fire_bullet()

        initial_cooldown = ship.fire_cooldown

        ship.update_cooldown(0.1)

        assert ship.fire_cooldown < initial_cooldown

    def test_cooldown_stops_at_zero(self) -> None:
        """Test that cooldown doesn't go negative."""
        ship = Ship()
        ship.fire_cooldown = 0.01

        ship.update_cooldown(1.0)

        assert ship.fire_cooldown == 0.0

    def test_can_fire_after_cooldown(self) -> None:
        """Test that ship can fire again after cooldown."""
        ship = Ship()
        ship.fire_bullet()

        # Wait for cooldown
        ship.update_cooldown(CONSTANTS.SHIP_FIRE_COOLDOWN)

        assert ship.can_fire()


class TestShipInvincibility:
    """Test ship invincibility mechanics."""

    def test_not_invincible_initially(self) -> None:
        """Test that ship is not invincible initially."""
        ship = Ship()

        assert not ship.is_invincible

    def test_make_invincible(self) -> None:
        """Test granting invincibility."""
        ship = Ship()

        ship.make_invincible()

        assert ship.is_invincible
        assert ship.invincibility_timer == 0.0

    def test_invincibility_timer_increments(self) -> None:
        """Test that invincibility timer increments."""
        ship = Ship()
        ship.make_invincible()

        ship.update_invincibility(0.5)

        assert ship.invincibility_timer == 0.5

    def test_invincibility_expires(self) -> None:
        """Test that invincibility expires after duration."""
        ship = Ship()
        ship.make_invincible()

        ship.update_invincibility(CONSTANTS.SHIP_INVINCIBILITY_TIME)

        assert not ship.is_invincible
        assert ship.invincibility_timer == 0.0


class TestShipRendering:
    """Test ship rendering geometry."""

    def test_get_vertices_returns_triangle(self) -> None:
        """Test that ship vertices form a triangle."""
        ship = Ship()

        vertices = ship.get_vertices()

        assert len(vertices) == 3

    def test_vertices_centered_on_position(self) -> None:
        """Test that vertices are centered on ship position."""
        pos = Vector2(400.0, 300.0)
        ship = Ship(position=pos)

        vertices = ship.get_vertices()

        # Average of vertices should be approximately ship position
        avg_x = sum(v.x for v in vertices) / 3
        avg_y = sum(v.y for v in vertices) / 3

        assert abs(avg_x - pos.x) < 1.0
        assert abs(avg_y - pos.y) < 1.0

    def test_vertices_rotate_with_ship(self) -> None:
        """Test that vertices rotate when ship rotates."""
        ship = Ship(rotation=0.0)
        vertices_0 = ship.get_vertices()

        ship.rotation = 90.0
        vertices_90 = ship.get_vertices()

        # Vertices should be different after rotation
        assert vertices_0[0] != vertices_90[0]


class TestShipCollision:
    """Test ship collision properties."""

    def test_get_collision_radius(self) -> None:
        """Test that collision radius is reasonable."""
        ship = Ship()

        radius = ship.get_collision_radius()

        # Radius should be approximately ship size
        assert radius == CONSTANTS.SHIP_SIZE
