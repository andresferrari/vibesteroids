"""Vector math utilities for 2D game development."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class Vector2:
    """2D vector for positions and velocities."""

    x: float
    y: float

    def __add__(self, other: Vector2) -> Vector2:
        """Add two vectors."""
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        """Subtract two vectors."""
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Vector2:
        """Multiply vector by scalar."""
        return Vector2(self.x * scalar, self.y * scalar)

    def __truediv__(self, scalar: float) -> Vector2:
        """Divide vector by scalar."""
        if scalar == 0:
            raise ValueError("Cannot divide by zero")
        return Vector2(self.x / scalar, self.y / scalar)

    def __neg__(self) -> Vector2:
        """Negate vector."""
        return Vector2(-self.x, -self.y)

    def __eq__(self, other: object) -> bool:
        """Check equality with tolerance for floating point."""
        if not isinstance(other, Vector2):
            return False
        return math.isclose(self.x, other.x, abs_tol=1e-9) and math.isclose(
            self.y, other.y, abs_tol=1e-9
        )

    def length(self) -> float:
        """Calculate the magnitude/length of the vector."""
        return math.sqrt(self.x**2 + self.y**2)

    def length_squared(self) -> float:
        """Calculate squared length (faster than length for comparisons)."""
        return self.x**2 + self.y**2

    def normalize(self) -> Vector2:
        """Return normalized unit vector (length = 1)."""
        length = self.length()
        if length == 0:
            return Vector2(0, 0)
        return Vector2(self.x / length, self.y / length)

    def rotate(self, degrees: float) -> Vector2:
        """Rotate vector by given degrees counter-clockwise."""
        radians = math.radians(degrees)
        cos_a = math.cos(radians)
        sin_a = math.sin(radians)
        return Vector2(
            self.x * cos_a - self.y * sin_a,
            self.x * sin_a + self.y * cos_a,
        )

    def angle(self) -> float:
        """Return angle in degrees (0° = pointing right, increases counter-clockwise)."""
        return math.degrees(math.atan2(self.y, self.x))

    def dot(self, other: Vector2) -> float:
        """Calculate dot product with another vector."""
        return self.x * other.x + self.y * other.y

    def wrap(self, width: float, height: float) -> Vector2:
        """Wrap position to screen boundaries (toroidal topology)."""
        return Vector2(
            self.x % width,
            self.y % height,
        )

    def clamp(self, max_length: float) -> Vector2:
        """Clamp vector to maximum length."""
        length = self.length()
        if length > max_length:
            return self.normalize() * max_length
        return Vector2(self.x, self.y)

    @classmethod
    def from_angle(cls, degrees: float, length: float = 1.0) -> Vector2:
        """Create vector from angle (degrees) and length."""
        radians = math.radians(degrees)
        return cls(math.cos(radians) * length, math.sin(radians) * length)

    @classmethod
    def zero(cls) -> Vector2:
        """Create zero vector (0, 0)."""
        return cls(0, 0)
