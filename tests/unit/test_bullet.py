"""Unit tests for Bullet entity."""

import pytest

from src.config.constants import CONSTANTS
from src.entities.bullet import Bullet
from src.utils.math import Vector2


class TestBulletCreation:
    """Test bullet creation and initialization."""

    def test_create_bullet(self) -> None:
        """Test creating a bullet with position and velocity."""
        pos = Vector2(100.0, 200.0)
        vel = Vector2(50.0, -100.0)

        bullet = Bullet(position=pos, velocity=vel, current_time=0.0)

        assert bullet.position == pos
        assert bullet.velocity == vel
        assert bullet.creation_time == 0.0

    def test_bullet_has_lifetime(self) -> None:
        """Test that bullet has configured lifetime."""
        bullet = Bullet(position=Vector2.zero(), velocity=Vector2.zero())

        assert bullet.lifetime == CONSTANTS.BULLET_LIFETIME


class TestBulletExpiration:
    """Test bullet lifetime and expiration."""

    def test_bullet_not_expired_initially(self) -> None:
        """Test that bullet is not expired immediately after creation."""
        bullet = Bullet(position=Vector2.zero(), velocity=Vector2.zero(), current_time=0.0)

        assert not bullet.is_expired(0.0)

    def test_bullet_not_expired_before_lifetime(self) -> None:
        """Test that bullet is not expired before lifetime elapses."""
        bullet = Bullet(position=Vector2.zero(), velocity=Vector2.zero(), current_time=0.0)

        # Check halfway through lifetime
        current_time = CONSTANTS.BULLET_LIFETIME / 2
        assert not bullet.is_expired(current_time)

    def test_bullet_expires_after_lifetime(self) -> None:
        """Test that bullet expires after lifetime."""
        bullet = Bullet(position=Vector2.zero(), velocity=Vector2.zero(), current_time=0.0)

        # Check after lifetime
        current_time = CONSTANTS.BULLET_LIFETIME + 0.1
        assert bullet.is_expired(current_time)

    def test_bullet_expires_exactly_at_lifetime(self) -> None:
        """Test that bullet expires exactly at lifetime duration."""
        bullet = Bullet(position=Vector2.zero(), velocity=Vector2.zero(), current_time=0.0)

        current_time = CONSTANTS.BULLET_LIFETIME
        assert bullet.is_expired(current_time)

    def test_bullet_with_delayed_creation(self) -> None:
        """Test bullet expiration with non-zero creation time."""
        creation_time = 5.0
        bullet = Bullet(
            position=Vector2.zero(), velocity=Vector2.zero(), current_time=creation_time
        )

        # Should not be expired at creation time
        assert not bullet.is_expired(creation_time)

        # Should not be expired before lifetime
        assert not bullet.is_expired(creation_time + CONSTANTS.BULLET_LIFETIME - 0.1)

        # Should be expired after lifetime
        assert bullet.is_expired(creation_time + CONSTANTS.BULLET_LIFETIME)


class TestBulletCollision:
    """Test bullet collision properties."""

    def test_get_collision_radius(self) -> None:
        """Test that collision radius matches bullet radius."""
        bullet = Bullet(position=Vector2.zero(), velocity=Vector2.zero())

        radius = bullet.get_collision_radius()

        assert radius == CONSTANTS.BULLET_RADIUS


class TestBulletRendering:
    """Test bullet rendering geometry."""

    def test_get_vertices_returns_diamond(self) -> None:
        """Test that bullet vertices form a diamond (4 points)."""
        bullet = Bullet(position=Vector2(100.0, 200.0), velocity=Vector2.zero())

        vertices = bullet.get_vertices()

        assert len(vertices) == 4

    def test_vertices_centered_on_position(self) -> None:
        """Test that vertices are centered on bullet position."""
        pos = Vector2(400.0, 300.0)
        bullet = Bullet(position=pos, velocity=Vector2.zero())

        vertices = bullet.get_vertices()

        # Average of vertices should be bullet position
        avg_x = sum(v.x for v in vertices) / 4
        avg_y = sum(v.y for v in vertices) / 4

        assert abs(avg_x - pos.x) < 0.1
        assert abs(avg_y - pos.y) < 0.1

    def test_vertices_respect_bullet_radius(self) -> None:
        """Test that vertices are within bullet radius."""
        pos = Vector2(100.0, 100.0)
        bullet = Bullet(position=pos, velocity=Vector2.zero())

        vertices = bullet.get_vertices()

        # Each vertex should be approximately bullet radius away from center
        for vertex in vertices:
            distance = (vertex - pos).length()
            assert abs(distance - CONSTANTS.BULLET_RADIUS) < 0.1


class TestBulletMovement:
    """Test bullet physics properties (movement handled by physics system)."""

    def test_bullet_has_position_and_velocity(self) -> None:
        """Test that bullet implements PhysicsEntity protocol."""
        pos = Vector2(100.0, 200.0)
        vel = Vector2(50.0, -100.0)
        bullet = Bullet(position=pos, velocity=vel)

        # Should have position and velocity attributes
        assert hasattr(bullet, "position")
        assert hasattr(bullet, "velocity")
        assert bullet.position == pos
        assert bullet.velocity == vel
