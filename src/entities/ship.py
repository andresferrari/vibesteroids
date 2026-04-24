"""Ship entity - player's spacecraft.

Constitution principle: Entity-Component Pattern.
"""

from dataclasses import dataclass

from src.config.constants import CONSTANTS
from src.utils.math import Vector2


@dataclass
class Ship:
    """Player's ship entity."""

    position: Vector2
    velocity: Vector2
    rotation: float  # degrees, 0 = pointing right, increases counter-clockwise
    angular_velocity: float = 0.0  # degrees/second (rotation speed)

    # Gameplay state
    is_invincible: bool = False
    invincibility_timer: float = 0.0
    fire_cooldown: float = 0.0

    def __init__(
        self,
        position: Vector2 | None = None,
        velocity: Vector2 | None = None,
        rotation: float = 0.0,
    ) -> None:
        """Initialize ship.

        Args:
            position: Initial position (default: screen center)
            velocity: Initial velocity (default: zero)
            rotation: Initial rotation in degrees (default: 0 = pointing right)
        """
        if position is None:
            position = Vector2(CONSTANTS.SCREEN_WIDTH / 2, CONSTANTS.SCREEN_HEIGHT / 2)
        if velocity is None:
            velocity = Vector2.zero()

        self.position = position
        self.velocity = velocity
        self.rotation = rotation
        self.angular_velocity = 0.0
        self.is_invincible = False
        self.invincibility_timer = 0.0
        self.fire_cooldown = 0.0

    def rotate_left(self, dt: float) -> None:
        """Apply counter-clockwise rotation acceleration.

        Args:
            dt: Delta time in seconds
        """
        # Apply angular acceleration
        self.angular_velocity += CONSTANTS.SHIP_ROTATION_ACCEL * dt
        # Clamp to max rotation speed
        if self.angular_velocity > CONSTANTS.SHIP_MAX_ROTATION_SPEED:
            self.angular_velocity = CONSTANTS.SHIP_MAX_ROTATION_SPEED

    def rotate_right(self, dt: float) -> None:
        """Apply clockwise rotation acceleration.

        Args:
            dt: Delta time in seconds
        """
        # Apply angular acceleration (negative for clockwise)
        self.angular_velocity -= CONSTANTS.SHIP_ROTATION_ACCEL * dt
        # Clamp to max rotation speed
        if self.angular_velocity < -CONSTANTS.SHIP_MAX_ROTATION_SPEED:
            self.angular_velocity = -CONSTANTS.SHIP_MAX_ROTATION_SPEED

    def apply_rotation_drag(self, dt: float) -> None:
        """Apply drag to angular velocity.

        Args:
            dt: Delta time in seconds
        """
        # Apply exponential drag to angular velocity
        drag_this_frame = CONSTANTS.SHIP_ROTATION_DRAG ** dt
        self.angular_velocity *= drag_this_frame
        
        # Stop completely if very slow (prevent endless tiny rotation)
        if abs(self.angular_velocity) < 0.1:
            self.angular_velocity = 0.0

    def update_rotation(self, dt: float) -> None:
        """Update rotation based on angular velocity.

        Args:
            dt: Delta time in seconds
        """
        self.rotation += self.angular_velocity * dt

    def get_forward_vector(self) -> Vector2:
        """Get forward-facing direction vector.

        Returns:
            Unit vector pointing in ship's direction
        """
        # Ship's forward is where the tip points
        # Tip is at (0, -1) in local space (pointing up when rotation=0)
        # Note: In pygame, y-axis points down, so CCW rotation is actually CW visually
        # We need to negate rotation to get correct behavior
        tip_local = Vector2(0, -1)
        return tip_local.rotate(-self.rotation)

    def thrust(self, physics_system: "PhysicsSystem", dt: float) -> None:  # type: ignore
        """Apply forward thrust.

        Args:
            physics_system: Physics system for applying forces
            dt: Delta time in seconds
        """
        thrust_force = self.get_forward_vector() * CONSTANTS.SHIP_THRUST_ACCEL
        physics_system.apply_force(self, thrust_force, dt, max_speed=CONSTANTS.SHIP_MAX_SPEED)

    def can_fire(self) -> bool:
        """Check if ship can fire (cooldown elapsed).

        Returns:
            True if ship can fire
        """
        return self.fire_cooldown <= 0.0

    def fire_bullet(self) -> Vector2:
        """Fire a bullet from ship's position.

        Returns:
            Bullet's initial velocity vector
        """
        self.fire_cooldown = CONSTANTS.SHIP_FIRE_COOLDOWN

        # Bullet velocity = ship velocity + bullet speed in forward direction
        bullet_direction = self.get_forward_vector()
        bullet_velocity = self.velocity + bullet_direction * CONSTANTS.BULLET_SPEED

        return bullet_velocity

    def update_cooldown(self, dt: float) -> None:
        """Update fire cooldown timer.

        Args:
            dt: Delta time in seconds
        """
        if self.fire_cooldown > 0:
            self.fire_cooldown -= dt
            if self.fire_cooldown < 0:
                self.fire_cooldown = 0.0

    def update_invincibility(self, dt: float) -> None:
        """Update invincibility timer.

        Args:
            dt: Delta time in seconds
        """
        if self.is_invincible:
            self.invincibility_timer += dt
            if self.invincibility_timer >= CONSTANTS.SHIP_INVINCIBILITY_TIME:
                self.is_invincible = False
                self.invincibility_timer = 0.0

    def make_invincible(self) -> None:
        """Grant invincibility (for respawn)."""
        self.is_invincible = True
        self.invincibility_timer = 0.0

    def get_vertices(self) -> list[Vector2]:
        """Get ship triangle vertices for rendering.

        Returns:
            List of 3 vertex positions forming a triangle
        """
        # Ship is an equilateral triangle pointing "up" (rotation = 0)
        size = CONSTANTS.SHIP_SIZE

        # Define triangle vertices centered at (0, 0) in local space
        # Tip points up, base points down
        # Height from center to tip: size * 2/3
        # Height from center to base: size * 1/3
        height_to_tip = size * (2.0 / 3.0)
        height_to_base = size * (1.0 / 3.0)

        local_vertices = [
            Vector2(0, -height_to_tip),  # Tip (front)
            Vector2(-size * 0.5, height_to_base),  # Bottom left
            Vector2(size * 0.5, height_to_base),  # Bottom right
        ]

        # Rotate and translate vertices
        world_vertices = []
        for vertex in local_vertices:
            # Rotate vertex (negate rotation for pygame coordinate system)
            rotated = vertex.rotate(-self.rotation)
            # Translate to ship position
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices

    def get_collision_radius(self) -> float:
        """Get collision radius for ship.

        Returns:
            Collision radius in pixels
        """
        # Use ship size as approximate collision radius
        return CONSTANTS.SHIP_SIZE

    def get_thrust_flame_vertices(self) -> list[Vector2]:
        """Get thrust flame triangle vertices for rendering.

        Returns:
            List of 3 vertex positions forming flame triangle, or empty if not thrusting
        """
        # Calculate flame length based on current velocity
        speed = self.velocity.length()
        speed_ratio = min(speed / CONSTANTS.SHIP_MAX_SPEED, 1.0)
        
        # Interpolate flame length based on speed
        flame_length = CONSTANTS.THRUST_FLAME_BASE_LENGTH + (
            CONSTANTS.THRUST_FLAME_MAX_LENGTH - CONSTANTS.THRUST_FLAME_BASE_LENGTH
        ) * speed_ratio

        # Ship size for positioning flame at rear
        size = CONSTANTS.SHIP_SIZE
        height_to_base = size * (1.0 / 3.0)  # Ship's rear position
        
        # Flame triangle in local space (pointing backward/down from ship)
        local_vertices = [
            Vector2(0, height_to_base + flame_length),  # Flame tip (rear)
            Vector2(-CONSTANTS.THRUST_FLAME_WIDTH / 2, height_to_base),  # Left base
            Vector2(CONSTANTS.THRUST_FLAME_WIDTH / 2, height_to_base),  # Right base
        ]

        # Rotate and translate vertices
        world_vertices = []
        for vertex in local_vertices:
            # Rotate vertex (negate rotation for pygame coordinate system)
            rotated = vertex.rotate(-self.rotation)
            # Translate to ship position
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices

    def get_left_thruster_front_vertices(self) -> list[Vector2]:
        """Get left front side thruster flame vertices for rendering.
        Aligned parallel to the left side of the ship triangle.

        Returns:
            List of 3 vertex positions forming left front thruster flame triangle
        """
        size = CONSTANTS.SHIP_SIZE
        height_to_tip = size * (2.0 / 3.0)
        height_to_base = size * (1.0 / 3.0)
        
        # Ship's left side: from tip (0, -height_to_tip) to bottom left (-size*0.5, height_to_base)
        tip = Vector2(0, -height_to_tip)
        bottom_left = Vector2(-size * 0.5, height_to_base)
        
        # Point 30% along the left side (closer to nose)
        side_position = tip + (bottom_left - tip) * 0.3
        
        # Direction along the side
        side_vector = (bottom_left - tip).normalize()
        
        # Perpendicular outward (rotate -90 degrees for left side)
        outward_normal = Vector2(side_vector.y, -side_vector.x)
        
        # Thruster points INWARD (opposite of outward normal) to push the ship
        inward_normal = -outward_normal
        
        # Offset 4 pixels outward from hull for placement
        offset = -outward_normal * 4.0
        center = side_position + offset
        
        # Create thruster triangle pointing inward, parallel to ship side
        half_width = CONSTANTS.SIDE_THRUSTER_WIDTH / 2
        local_vertices = [
            center + inward_normal * CONSTANTS.SIDE_THRUSTER_LENGTH,  # Flame tip (inward)
            center + side_vector * half_width,  # Base front
            center - side_vector * half_width,  # Base rear
        ]

        # Rotate and translate vertices
        world_vertices = []
        for vertex in local_vertices:
            rotated = vertex.rotate(-self.rotation)
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices

    def get_left_thruster_rear_vertices(self) -> list[Vector2]:
        """Get left rear side thruster flame vertices for rendering.
        Aligned parallel to the left side of the ship triangle.

        Returns:
            List of 3 vertex positions forming left rear thruster flame triangle
        """
        size = CONSTANTS.SHIP_SIZE
        height_to_tip = size * (2.0 / 3.0)
        height_to_base = size * (1.0 / 3.0)
        
        # Ship's left side: from tip (0, -height_to_tip) to bottom left (-size*0.5, height_to_base)
        tip = Vector2(0, -height_to_tip)
        bottom_left = Vector2(-size * 0.5, height_to_base)
        
        # Point 85% along the left side (closer to base/rear)
        side_position = tip + (bottom_left - tip) * 0.85
        
        # Direction along the side
        side_vector = (bottom_left - tip).normalize()
        
        # Perpendicular outward (rotate -90 degrees for left side)
        outward_normal = Vector2(side_vector.y, -side_vector.x)
        
        # Thruster points INWARD (opposite of outward normal) to push the ship
        inward_normal = -outward_normal
        
        # Offset 4 pixels outward from hull for placement
        offset = -outward_normal * 4.0
        center = side_position + offset
        
        # Create thruster triangle pointing inward, parallel to ship side
        half_width = CONSTANTS.SIDE_THRUSTER_WIDTH / 2
        local_vertices = [
            center + inward_normal * CONSTANTS.SIDE_THRUSTER_LENGTH,  # Flame tip (inward)
            center + side_vector * half_width,  # Base front
            center - side_vector * half_width,  # Base rear
        ]

        # Rotate and translate vertices
        world_vertices = []
        for vertex in local_vertices:
            rotated = vertex.rotate(-self.rotation)
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices

    def get_right_thruster_front_vertices(self) -> list[Vector2]:
        """Get right front side thruster flame vertices for rendering.
        Aligned parallel to the right side of the ship triangle.

        Returns:
            List of 3 vertex positions forming right front thruster flame triangle
        """
        size = CONSTANTS.SHIP_SIZE
        height_to_tip = size * (2.0 / 3.0)
        height_to_base = size * (1.0 / 3.0)
        
        # Ship's right side: from tip (0, -height_to_tip) to bottom right (size*0.5, height_to_base)
        tip = Vector2(0, -height_to_tip)
        bottom_right = Vector2(size * 0.5, height_to_base)
        
        # Point 30% along the right side (closer to nose)
        side_position = tip + (bottom_right - tip) * 0.3
        
        # Direction along the side
        side_vector = (bottom_right - tip).normalize()
        
        # Perpendicular outward (rotate 90 degrees for right side)
        outward_normal = Vector2(-side_vector.y, side_vector.x)
        
        # Thruster points INWARD (opposite of outward normal) to push the ship
        inward_normal = -outward_normal
        
        # Offset 4 pixels outward from hull for placement
        offset = -outward_normal * 4.0
        center = side_position + offset
        
        # Create thruster triangle pointing inward, parallel to ship side
        half_width = CONSTANTS.SIDE_THRUSTER_WIDTH / 2
        local_vertices = [
            center + inward_normal * CONSTANTS.SIDE_THRUSTER_LENGTH,  # Flame tip (inward)
            center + side_vector * half_width,  # Base front
            center - side_vector * half_width,  # Base rear
        ]

        # Rotate and translate vertices
        world_vertices = []
        for vertex in local_vertices:
            rotated = vertex.rotate(-self.rotation)
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices

    def get_right_thruster_rear_vertices(self) -> list[Vector2]:
        """Get right rear side thruster flame vertices for rendering.
        Aligned parallel to the right side of the ship triangle.

        Returns:
            List of 3 vertex positions forming right rear thruster flame triangle
        """
        size = CONSTANTS.SHIP_SIZE
        height_to_tip = size * (2.0 / 3.0)
        height_to_base = size * (1.0 / 3.0)
        
        # Ship's right side: from tip (0, -height_to_tip) to bottom right (size*0.5, height_to_base)
        tip = Vector2(0, -height_to_tip)
        bottom_right = Vector2(size * 0.5, height_to_base)
        
        # Point 85% along the right side (closer to base/rear)
        side_position = tip + (bottom_right - tip) * 0.85
        
        # Direction along the side
        side_vector = (bottom_right - tip).normalize()
        
        # Perpendicular outward (rotate 90 degrees for right side)
        outward_normal = Vector2(-side_vector.y, side_vector.x)
        
        # Thruster points INWARD (opposite of outward normal) to push the ship
        inward_normal = -outward_normal
        
        # Offset 4 pixels outward from hull for placement
        offset = -outward_normal * 4.0
        center = side_position + offset
        
        # Create thruster triangle pointing inward, parallel to ship side
        half_width = CONSTANTS.SIDE_THRUSTER_WIDTH / 2
        local_vertices = [
            center + inward_normal * CONSTANTS.SIDE_THRUSTER_LENGTH,  # Flame tip (inward)
            center + side_vector * half_width,  # Base front
            center - side_vector * half_width,  # Base rear
        ]

        # Rotate and translate vertices
        world_vertices = []
        for vertex in local_vertices:
            rotated = vertex.rotate(-self.rotation)
            world_vertex = self.position + rotated
            world_vertices.append(world_vertex)

        return world_vertices
