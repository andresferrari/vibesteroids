"""Collision detection system.

Constitution principle: Modular Architecture, Performance-First Design.
"""

import math
from typing import Protocol

from src.utils.math import Vector2


class Collidable(Protocol):
    """Protocol for entities that can collide."""

    position: Vector2

    def get_collision_radius(self) -> float:
        """Get collision radius for circle-based broad-phase check."""
        ...


class PolygonCollidable(Protocol):
    """Protocol for entities with polygon collision shapes."""

    position: Vector2

    def get_vertices(self) -> list[Vector2]:
        """Get vertices for polygon collision detection."""
        ...

    def get_collision_radius(self) -> float:
        """Get collision radius for broad-phase check."""
        ...


class CollisionSystem:
    """Handles collision detection and response."""

    @staticmethod
    def circle_circle_collision(
        pos1: Vector2, radius1: float, pos2: Vector2, radius2: float
    ) -> bool:
        """Check collision between two circles.

        Args:
            pos1: Center of first circle
            radius1: Radius of first circle
            pos2: Center of second circle
            radius2: Radius of second circle

        Returns:
            True if circles overlap
        """
        distance_squared = (pos2 - pos1).length_squared()
        radius_sum = radius1 + radius2
        return distance_squared <= radius_sum * radius_sum

    @staticmethod
    def line_circle_collision(
        line_start: Vector2, line_end: Vector2, circle_pos: Vector2, circle_radius: float
    ) -> bool:
        """Check collision between a line segment and a circle (swept collision).

        Used for fast-moving bullet collision detection to prevent tunneling.

        Args:
            line_start: Start point of line segment (previous position)
            line_end: End point of line segment (current position)
            circle_pos: Center of circle
            circle_radius: Radius of circle

        Returns:
            True if line segment intersects circle
        """
        # Vector from line start to end
        line_vec = line_end - line_start
        line_length_sq = line_vec.length_squared()

        # If line has zero length, treat as point-circle collision
        if line_length_sq < 0.0001:
            return (line_start - circle_pos).length_squared() <= circle_radius * circle_radius

        # Vector from line start to circle center
        to_circle = circle_pos - line_start

        # Project circle center onto line segment
        t = max(0.0, min(1.0, to_circle.dot(line_vec) / line_length_sq))
        
        # Find closest point on line segment to circle center
        closest_point = line_start + line_vec * t

        # Check distance from closest point to circle center
        distance_sq = (circle_pos - closest_point).length_squared()
        return distance_sq <= circle_radius * circle_radius

    @staticmethod
    def _project_polygon(vertices: list[Vector2], axis: Vector2) -> tuple[float, float]:
        """Project polygon vertices onto an axis.

        Args:
            vertices: Polygon vertices
            axis: Normalized axis to project onto

        Returns:
            Tuple of (min, max) projection values
        """
        projections = [vertex.dot(axis) for vertex in vertices]
        return (min(projections), max(projections))

    @staticmethod
    def _projections_overlap(min1: float, max1: float, min2: float, max2: float) -> bool:
        """Check if two projection ranges overlap.

        Args:
            min1: Minimum of first range
            max1: Maximum of first range
            min2: Minimum of second range
            max2: Maximum of second range

        Returns:
            True if ranges overlap
        """
        return not (max1 < min2 or max2 < min1)

    @staticmethod
    def polygon_polygon_collision(vertices1: list[Vector2], vertices2: list[Vector2]) -> bool:
        """Check collision between two polygons using SAT (Separating Axis Theorem).

        Args:
            vertices1: Vertices of first polygon
            vertices2: Vertices of second polygon

        Returns:
            True if polygons overlap
        """
        # SAT: If we find any axis where the projections don't overlap, polygons don't collide
        # Check axes from first polygon
        for i in range(len(vertices1)):
            v1 = vertices1[i]
            v2 = vertices1[(i + 1) % len(vertices1)]

            # Get edge vector and perpendicular (normal)
            edge = v2 - v1
            axis = Vector2(-edge.y, edge.x).normalize()

            # Project both polygons onto this axis
            min1, max1 = CollisionSystem._project_polygon(vertices1, axis)
            min2, max2 = CollisionSystem._project_polygon(vertices2, axis)

            # If projections don't overlap, no collision
            if not CollisionSystem._projections_overlap(min1, max1, min2, max2):
                return False

        # Check axes from second polygon
        for i in range(len(vertices2)):
            v1 = vertices2[i]
            v2 = vertices2[(i + 1) % len(vertices2)]

            edge = v2 - v1
            axis = Vector2(-edge.y, edge.x).normalize()

            min1, max1 = CollisionSystem._project_polygon(vertices1, axis)
            min2, max2 = CollisionSystem._project_polygon(vertices2, axis)

            if not CollisionSystem._projections_overlap(min1, max1, min2, max2):
                return False

        # No separating axis found, polygons collide
        return True

    @staticmethod
    def circle_polygon_collision(
        circle_pos: Vector2, circle_radius: float, polygon_vertices: list[Vector2]
    ) -> bool:
        """Check collision between a circle and a polygon.

        Simplified approach: Check if circle center is inside polygon or
        if circle intersects any edge.

        Args:
            circle_pos: Center of circle
            circle_radius: Radius of circle
            polygon_vertices: Vertices of polygon

        Returns:
            True if circle and polygon overlap
        """
        # Find closest point on polygon to circle center
        min_distance_sq = float("inf")

        for i in range(len(polygon_vertices)):
            v1 = polygon_vertices[i]
            v2 = polygon_vertices[(i + 1) % len(polygon_vertices)]

            # Get closest point on edge to circle center
            edge = v2 - v1
            edge_length_sq = edge.length_squared()

            if edge_length_sq == 0:
                # Degenerate edge (point)
                closest = v1
            else:
                # Project circle center onto edge
                t = max(0, min(1, (circle_pos - v1).dot(edge) / edge_length_sq))
                closest = v1 + edge * t

            # Distance from circle center to closest point
            distance_sq = (circle_pos - closest).length_squared()
            min_distance_sq = min(min_distance_sq, distance_sq)

        # Collision if closest point is within circle radius
        return min_distance_sq <= circle_radius * circle_radius

    def check_collision(self, entity1: Collidable, entity2: Collidable) -> bool:
        """Check collision between two entities (broad-phase circle check).

        Args:
            entity1: First entity
            entity2: Second entity

        Returns:
            True if entities collide
        """
        return self.circle_circle_collision(
            entity1.position,
            entity1.get_collision_radius(),
            entity2.position,
            entity2.get_collision_radius(),
        )

    def check_polygon_collision(
        self, entity1: PolygonCollidable, entity2: PolygonCollidable
    ) -> bool:
        """Check collision between two polygon entities (precise check).

        Uses broad-phase circle check followed by precise SAT polygon check.

        Args:
            entity1: First polygon entity
            entity2: Second polygon entity

        Returns:
            True if entities collide
        """
        # Broad phase: Circle-circle check
        if not self.circle_circle_collision(
            entity1.position,
            entity1.get_collision_radius(),
            entity2.position,
            entity2.get_collision_radius(),
        ):
            return False

        # Narrow phase: Polygon-polygon SAT check
        vertices1 = entity1.get_vertices()
        vertices2 = entity2.get_vertices()
        return self.polygon_polygon_collision(vertices1, vertices2)

    def check_circle_polygon_collision(
        self, circle: Collidable, polygon: PolygonCollidable
    ) -> bool:
        """Check collision between circle entity and polygon entity.

        Args:
            circle: Circle entity (e.g., bullet)
            polygon: Polygon entity (e.g., asteroid, ship)

        Returns:
            True if entities collide
        """
        # Broad phase: Circle-circle check
        if not self.circle_circle_collision(
            circle.position,
            circle.get_collision_radius(),
            polygon.position,
            polygon.get_collision_radius(),
        ):
            return False

        # Narrow phase: Circle-polygon check
        polygon_vertices = polygon.get_vertices()
        return self.circle_polygon_collision(
            circle.position, circle.get_collision_radius(), polygon_vertices
        )

    def check_swept_bullet_collision(
        self, bullet: "Bullet", polygon: PolygonCollidable  # type: ignore
    ) -> bool:
        """Check swept collision between bullet and polygon entity.

        Uses line-circle intersection to prevent fast bullets from tunneling through asteroids.

        Args:
            bullet: Bullet with position and previous_position
            polygon: Polygon entity (e.g., asteroid)

        Returns:
            True if bullet's path intersects polygon
        """
        # If no previous position, fall back to regular circle collision
        if bullet.previous_position is None:
            return self.check_circle_polygon_collision(bullet, polygon)

        # Broad phase: Check if line segment could possibly hit polygon
        # Use circle-circle check with both current and previous positions
        hit_current = self.circle_circle_collision(
            bullet.position,
            bullet.get_collision_radius(),
            polygon.position,
            polygon.get_collision_radius(),
        )
        hit_previous = self.circle_circle_collision(
            bullet.previous_position,
            bullet.get_collision_radius(),
            polygon.position,
            polygon.get_collision_radius(),
        )

        # Quick reject if bullet path is far from polygon
        if not hit_current and not hit_previous:
            # Check if line segment passes near polygon
            # Expand radius to account for bullet path
            expanded_radius = polygon.get_collision_radius() + bullet.get_collision_radius()
            if not self.line_circle_collision(
                bullet.previous_position, bullet.position, polygon.position, expanded_radius
            ):
                return False

        # Narrow phase: Check if bullet path intersects polygon boundary
        # Use circle at bullet radius sweeping along path
        polygon_vertices = polygon.get_vertices()
        
        # Test collision at current position
        if self.circle_polygon_collision(
            bullet.position, bullet.get_collision_radius(), polygon_vertices
        ):
            return True

        # Test collision at previous position
        if self.circle_polygon_collision(
            bullet.previous_position, bullet.get_collision_radius(), polygon_vertices
        ):
            return True

        # Test collision with polygon edges along bullet path
        for i in range(len(polygon_vertices)):
            v1 = polygon_vertices[i]
            v2 = polygon_vertices[(i + 1) % len(polygon_vertices)]

            # Check if bullet path (line segment) comes within bullet radius of polygon edge
            # This checks line-line distance with radius tolerance
            edge_vec = v2 - v1
            bullet_vec = bullet.position - bullet.previous_position

            # Compute closest points between two line segments
            # Using simplified approach: check if edge intersects swept bullet circle
            if self._line_segment_distance(
                bullet.previous_position, bullet.position, v1, v2
            ) <= bullet.get_collision_radius():
                return True

        return False

    @staticmethod
    def _line_segment_distance(p1: Vector2, p2: Vector2, p3: Vector2, p4: Vector2) -> float:
        """Calculate minimum distance between two line segments.

        Args:
            p1: Start of first line segment
            p2: End of first line segment
            p3: Start of second line segment
            p4: End of second line segment

        Returns:
            Minimum distance between the two line segments
        """
        # Helper function to get closest point on segment to a point
        def closest_point_on_segment(seg_start: Vector2, seg_end: Vector2, point: Vector2) -> Vector2:
            seg_vec = seg_end - seg_start
            seg_length_sq = seg_vec.length_squared()
            if seg_length_sq < 0.0001:
                return seg_start
            t = max(0.0, min(1.0, (point - seg_start).dot(seg_vec) / seg_length_sq))
            return seg_start + seg_vec * t

        # Check various point-segment distances
        distances = [
            (closest_point_on_segment(p1, p2, p3) - p3).length(),
            (closest_point_on_segment(p1, p2, p4) - p4).length(),
            (closest_point_on_segment(p3, p4, p1) - p1).length(),
            (closest_point_on_segment(p3, p4, p2) - p2).length(),
        ]

        return min(distances)
