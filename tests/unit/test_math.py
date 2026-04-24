"""Unit tests for Vector2 math utilities."""

import math

import pytest

from src.utils.math import Vector2


class TestVector2Creation:
    """Test Vector2 creation and basic properties."""

    def test_create_vector(self) -> None:
        """Test creating a vector with x and y coordinates."""
        v = Vector2(3.0, 4.0)
        assert v.x == 3.0
        assert v.y == 4.0

    def test_zero_vector(self) -> None:
        """Test creating a zero vector."""
        v = Vector2.zero()
        assert v.x == 0.0
        assert v.y == 0.0

    def test_from_angle(self) -> None:
        """Test creating vector from angle and length."""
        # 0 degrees (pointing right)
        v = Vector2.from_angle(0, 1.0)
        assert math.isclose(v.x, 1.0)
        assert math.isclose(v.y, 0.0, abs_tol=1e-9)

        # 90 degrees (pointing up)
        v = Vector2.from_angle(90, 1.0)
        assert math.isclose(v.x, 0.0, abs_tol=1e-9)
        assert math.isclose(v.y, 1.0)

        # 180 degrees (pointing left)
        v = Vector2.from_angle(180, 2.0)
        assert math.isclose(v.x, -2.0)
        assert math.isclose(v.y, 0.0, abs_tol=1e-9)


class TestVector2Arithmetic:
    """Test vector arithmetic operations."""

    def test_add_vectors(self) -> None:
        """Test vector addition."""
        v1 = Vector2(1.0, 2.0)
        v2 = Vector2(3.0, 4.0)
        result = v1 + v2
        assert result.x == 4.0
        assert result.y == 6.0

    def test_subtract_vectors(self) -> None:
        """Test vector subtraction."""
        v1 = Vector2(5.0, 7.0)
        v2 = Vector2(2.0, 3.0)
        result = v1 - v2
        assert result.x == 3.0
        assert result.y == 4.0

    def test_multiply_by_scalar(self) -> None:
        """Test vector multiplication by scalar."""
        v = Vector2(2.0, 3.0)
        result = v * 2.5
        assert result.x == 5.0
        assert result.y == 7.5

    def test_divide_by_scalar(self) -> None:
        """Test vector division by scalar."""
        v = Vector2(10.0, 20.0)
        result = v / 2.0
        assert result.x == 5.0
        assert result.y == 10.0

    def test_divide_by_zero_raises_error(self) -> None:
        """Test that dividing by zero raises ValueError."""
        v = Vector2(1.0, 2.0)
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            v / 0

    def test_negate_vector(self) -> None:
        """Test vector negation."""
        v = Vector2(3.0, -4.0)
        result = -v
        assert result.x == -3.0
        assert result.y == 4.0

    def test_dot_product(self) -> None:
        """Test vector dot product."""
        v1 = Vector2(2.0, 3.0)
        v2 = Vector2(4.0, 5.0)
        result = v1.dot(v2)
        assert result == 23.0  # 2*4 + 3*5


class TestVector2Length:
    """Test vector length calculations."""

    def test_length(self) -> None:
        """Test calculating vector length."""
        v = Vector2(3.0, 4.0)
        assert v.length() == 5.0  # 3-4-5 triangle

    def test_length_squared(self) -> None:
        """Test calculating squared length (more efficient)."""
        v = Vector2(3.0, 4.0)
        assert v.length_squared() == 25.0

    def test_zero_vector_length(self) -> None:
        """Test that zero vector has zero length."""
        v = Vector2.zero()
        assert v.length() == 0.0


class TestVector2Normalization:
    """Test vector normalization."""

    def test_normalize(self) -> None:
        """Test normalizing a vector to unit length."""
        v = Vector2(3.0, 4.0)
        normalized = v.normalize()
        assert math.isclose(normalized.length(), 1.0)
        assert math.isclose(normalized.x, 0.6)
        assert math.isclose(normalized.y, 0.8)

    def test_normalize_zero_vector(self) -> None:
        """Test that normalizing zero vector returns zero vector."""
        v = Vector2.zero()
        normalized = v.normalize()
        assert normalized == Vector2.zero()


class TestVector2Rotation:
    """Test vector rotation."""

    def test_rotate_90_degrees(self) -> None:
        """Test rotating vector 90 degrees counter-clockwise."""
        v = Vector2(1.0, 0.0)
        rotated = v.rotate(90)
        assert math.isclose(rotated.x, 0.0, abs_tol=1e-9)
        assert math.isclose(rotated.y, 1.0)

    def test_rotate_180_degrees(self) -> None:
        """Test rotating vector 180 degrees."""
        v = Vector2(1.0, 0.0)
        rotated = v.rotate(180)
        assert math.isclose(rotated.x, -1.0)
        assert math.isclose(rotated.y, 0.0, abs_tol=1e-9)

    def test_rotate_negative_angle(self) -> None:
        """Test rotating vector with negative angle (clockwise)."""
        v = Vector2(1.0, 0.0)
        rotated = v.rotate(-90)
        assert math.isclose(rotated.x, 0.0, abs_tol=1e-9)
        assert math.isclose(rotated.y, -1.0)


class TestVector2Angle:
    """Test vector angle calculation."""

    def test_angle_right(self) -> None:
        """Test angle of vector pointing right."""
        v = Vector2(1.0, 0.0)
        assert math.isclose(v.angle(), 0.0)

    def test_angle_up(self) -> None:
        """Test angle of vector pointing up."""
        v = Vector2(0.0, 1.0)
        assert math.isclose(v.angle(), 90.0)

    def test_angle_left(self) -> None:
        """Test angle of vector pointing left."""
        v = Vector2(-1.0, 0.0)
        assert math.isclose(abs(v.angle()), 180.0)

    def test_angle_down(self) -> None:
        """Test angle of vector pointing down."""
        v = Vector2(0.0, -1.0)
        assert math.isclose(v.angle(), -90.0)


class TestVector2Wrapping:
    """Test screen wrapping (toroidal topology)."""

    def test_wrap_within_bounds(self) -> None:
        """Test that position within bounds remains unchanged."""
        v = Vector2(100.0, 150.0)
        wrapped = v.wrap(800.0, 600.0)
        assert wrapped.x == 100.0
        assert wrapped.y == 150.0

    def test_wrap_exceeds_width(self) -> None:
        """Test wrapping when x exceeds screen width."""
        v = Vector2(850.0, 300.0)
        wrapped = v.wrap(800.0, 600.0)
        assert wrapped.x == 50.0
        assert wrapped.y == 300.0

    def test_wrap_exceeds_height(self) -> None:
        """Test wrapping when y exceeds screen height."""
        v = Vector2(400.0, 650.0)
        wrapped = v.wrap(800.0, 600.0)
        assert wrapped.x == 400.0
        assert wrapped.y == 50.0

    def test_wrap_negative_x(self) -> None:
        """Test wrapping with negative x coordinate."""
        v = Vector2(-50.0, 300.0)
        wrapped = v.wrap(800.0, 600.0)
        assert wrapped.x == 750.0
        assert wrapped.y == 300.0


class TestVector2Clamping:
    """Test vector length clamping."""

    def test_clamp_no_change_if_within_limit(self) -> None:
        """Test that vector within limit is unchanged."""
        v = Vector2(3.0, 4.0)  # Length = 5.0
        clamped = v.clamp(10.0)
        assert clamped.x == 3.0
        assert clamped.y == 4.0

    def test_clamp_reduces_length_if_exceeds(self) -> None:
        """Test that vector exceeding limit is clamped."""
        v = Vector2(6.0, 8.0)  # Length = 10.0
        clamped = v.clamp(5.0)
        assert math.isclose(clamped.length(), 5.0)
        # Direction should be preserved
        assert math.isclose(clamped.x, 3.0)
        assert math.isclose(clamped.y, 4.0)


class TestVector2Equality:
    """Test vector equality comparison."""

    def test_equal_vectors(self) -> None:
        """Test that identical vectors are equal."""
        v1 = Vector2(1.0, 2.0)
        v2 = Vector2(1.0, 2.0)
        assert v1 == v2

    def test_nearly_equal_vectors(self) -> None:
        """Test that nearly equal vectors (within tolerance) are equal."""
        v1 = Vector2(1.0, 2.0)
        v2 = Vector2(1.0 + 1e-10, 2.0 + 1e-10)
        assert v1 == v2

    def test_different_vectors(self) -> None:
        """Test that different vectors are not equal."""
        v1 = Vector2(1.0, 2.0)
        v2 = Vector2(2.0, 1.0)
        assert v1 != v2

    def test_equality_with_non_vector(self) -> None:
        """Test that vector is not equal to non-vector type."""
        v = Vector2(1.0, 2.0)
        assert v != (1.0, 2.0)
        assert v != [1.0, 2.0]
        assert v != "Vector"
