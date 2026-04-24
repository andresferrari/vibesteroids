"""Unit tests for collision detection system."""

import pytest

from src.systems.collision import CollisionSystem
from src.utils.math import Vector2


class TestCircleCircleCollision:
    """Test circle-circle collision detection."""

    def test_circles_overlap(self) -> None:
        """Test that overlapping circles collide."""
        pos1 = Vector2(0.0, 0.0)
        radius1 = 10.0
        pos2 = Vector2(15.0, 0.0)
        radius2 = 10.0

        collision = CollisionSystem.circle_circle_collision(pos1, radius1, pos2, radius2)

        # Distance = 15, radii sum = 20, should collide
        assert collision

    def test_circles_touching(self) -> None:
        """Test that touching circles collide."""
        pos1 = Vector2(0.0, 0.0)
        radius1 = 10.0
        pos2 = Vector2(20.0, 0.0)
        radius2 = 10.0

        collision = CollisionSystem.circle_circle_collision(pos1, radius1, pos2, radius2)

        # Distance = 20, radii sum = 20, should collide (touching counts)
        assert collision

    def test_circles_separated(self) -> None:
        """Test that separated circles don't collide."""
        pos1 = Vector2(0.0, 0.0)
        radius1 = 10.0
        pos2 = Vector2(30.0, 0.0)
        radius2 = 10.0

        collision = CollisionSystem.circle_circle_collision(pos1, radius1, pos2, radius2)

        # Distance = 30, radii sum = 20, no collision
        assert not collision

    def test_circles_same_position(self) -> None:
        """Test that circles at same position collide."""
        pos = Vector2(0.0, 0.0)

        collision = CollisionSystem.circle_circle_collision(pos, 5.0, pos, 5.0)

        assert collision


class TestPolygonPolygonCollision:
    """Test polygon-polygon collision using SAT."""

    def test_overlapping_squares(self) -> None:
        """Test that overlapping squares collide."""
        # Square 1: centered at origin, size 10x10
        square1 = [
            Vector2(-5.0, -5.0),
            Vector2(5.0, -5.0),
            Vector2(5.0, 5.0),
            Vector2(-5.0, 5.0),
        ]

        # Square 2: offset by (5, 5), overlaps with square 1
        square2 = [
            Vector2(0.0, 0.0),
            Vector2(10.0, 0.0),
            Vector2(10.0, 10.0),
            Vector2(0.0, 10.0),
        ]

        collision = CollisionSystem.polygon_polygon_collision(square1, square2)

        assert collision

    def test_separated_squares(self) -> None:
        """Test that separated squares don't collide."""
        # Square 1: centered at origin
        square1 = [
            Vector2(-5.0, -5.0),
            Vector2(5.0, -5.0),
            Vector2(5.0, 5.0),
            Vector2(-5.0, 5.0),
        ]

        # Square 2: far away
        square2 = [
            Vector2(20.0, 20.0),
            Vector2(30.0, 20.0),
            Vector2(30.0, 30.0),
            Vector2(20.0, 30.0),
        ]

        collision = CollisionSystem.polygon_polygon_collision(square1, square2)

        assert not collision

    def test_overlapping_triangles(self) -> None:
        """Test that overlapping triangles collide."""
        # Triangle 1
        tri1 = [Vector2(0.0, 0.0), Vector2(10.0, 0.0), Vector2(5.0, 10.0)]

        # Triangle 2: overlaps with triangle 1
        tri2 = [Vector2(5.0, 5.0), Vector2(15.0, 5.0), Vector2(10.0, 15.0)]

        collision = CollisionSystem.polygon_polygon_collision(tri1, tri2)

        assert collision

    def test_triangle_inside_square(self) -> None:
        """Test that triangle inside square collides."""
        # Large square
        square = [
            Vector2(-10.0, -10.0),
            Vector2(10.0, -10.0),
            Vector2(10.0, 10.0),
            Vector2(-10.0, 10.0),
        ]

        # Small triangle inside
        triangle = [Vector2(-2.0, -2.0), Vector2(2.0, -2.0), Vector2(0.0, 2.0)]

        collision = CollisionSystem.polygon_polygon_collision(square, triangle)

        assert collision


class TestCirclePolygonCollision:
    """Test circle-polygon collision detection."""

    def test_circle_overlaps_square(self) -> None:
        """Test that circle overlapping square collides."""
        circle_pos = Vector2(0.0, 0.0)
        circle_radius = 5.0

        # Square around circle
        square = [
            Vector2(-3.0, -3.0),
            Vector2(3.0, -3.0),
            Vector2(3.0, 3.0),
            Vector2(-3.0, 3.0),
        ]

        collision = CollisionSystem.circle_polygon_collision(
            circle_pos, circle_radius, square
        )

        assert collision

    def test_circle_separated_from_square(self) -> None:
        """Test that separated circle and square don't collide."""
        circle_pos = Vector2(0.0, 0.0)
        circle_radius = 2.0

        # Square far away
        square = [
            Vector2(10.0, 10.0),
            Vector2(20.0, 10.0),
            Vector2(20.0, 20.0),
            Vector2(10.0, 20.0),
        ]

        collision = CollisionSystem.circle_polygon_collision(
            circle_pos, circle_radius, square
        )

        assert not collision

    def test_circle_touching_square_edge(self) -> None:
        """Test that circle touching square edge collides."""
        circle_pos = Vector2(0.0, 0.0)
        circle_radius = 5.0

        # Square with edge at x=5
        square = [
            Vector2(5.0, -10.0),
            Vector2(15.0, -10.0),
            Vector2(15.0, 10.0),
            Vector2(5.0, 10.0),
        ]

        collision = CollisionSystem.circle_polygon_collision(
            circle_pos, circle_radius, square
        )

        # Circle just touches edge at x=5
        assert collision

    def test_circle_overlaps_triangle(self) -> None:
        """Test circle overlapping triangle."""
        circle_pos = Vector2(5.0, 5.0)
        circle_radius = 3.0

        # Triangle
        triangle = [Vector2(0.0, 0.0), Vector2(10.0, 0.0), Vector2(5.0, 10.0)]

        collision = CollisionSystem.circle_polygon_collision(
            circle_pos, circle_radius, triangle
        )

        assert collision


class TestCollisionSystemMethods:
    """Test CollisionSystem high-level methods."""

    def test_check_collision_uses_circle_check(self) -> None:
        """Test that check_collision uses circle-circle detection."""
        from dataclasses import dataclass

        @dataclass
        class MockEntity:
            position: Vector2
            radius: float

            def get_collision_radius(self) -> float:
                return self.radius

        system = CollisionSystem()

        entity1 = MockEntity(position=Vector2(0.0, 0.0), radius=10.0)
        entity2 = MockEntity(position=Vector2(15.0, 0.0), radius=10.0)

        collision = system.check_collision(entity1, entity2)

        assert collision

    def test_check_polygon_collision_with_broad_phase(self) -> None:
        """Test polygon collision with broad-phase optimization."""
        from dataclasses import dataclass

        @dataclass
        class MockPolygon:
            position: Vector2
            vertices: list[Vector2]
            radius: float

            def get_vertices(self) -> list[Vector2]:
                return self.vertices

            def get_collision_radius(self) -> float:
                return self.radius

        system = CollisionSystem()

        # Squares far apart (broad phase should reject)
        square1_verts = [
            Vector2(-5.0, -5.0),
            Vector2(5.0, -5.0),
            Vector2(5.0, 5.0),
            Vector2(-5.0, 5.0),
        ]
        square2_verts = [
            Vector2(100.0, 100.0),
            Vector2(110.0, 100.0),
            Vector2(110.0, 110.0),
            Vector2(100.0, 110.0),
        ]

        poly1 = MockPolygon(position=Vector2(0.0, 0.0), vertices=square1_verts, radius=7.0)
        poly2 = MockPolygon(
            position=Vector2(105.0, 105.0), vertices=square2_verts, radius=7.0
        )

        collision = system.check_polygon_collision(poly1, poly2)

        # Broad phase should reject (circles don't overlap)
        assert not collision
