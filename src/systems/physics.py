"""Physics system for movement and velocity updates.

Constitution principle: Modular Architecture.
"""

from typing import Protocol

from src.config.constants import CONSTANTS
from src.utils.math import Vector2


class PhysicsEntity(Protocol):
    """Protocol for entities that have physics properties."""

    position: Vector2
    velocity: Vector2


class PhysicsSystem:
    """Handles physics updates for all entities."""

    def __init__(
        self,
        screen_width: float = CONSTANTS.SCREEN_WIDTH,
        screen_height: float = CONSTANTS.SCREEN_HEIGHT,
    ) -> None:
        """Initialize physics system.

        Args:
            screen_width: Screen width for boundary wrapping
            screen_height: Screen height for boundary wrapping
        """
        self.screen_width = screen_width
        self.screen_height = screen_height

    def update(self, entity: PhysicsEntity, dt: float) -> None:
        """Update entity physics for one time-step.

        Args:
            entity: Entity with position and velocity
            dt: Delta time in seconds (fixed time-step)
        """
        # Store previous position if entity supports it (for swept collision detection)
        if hasattr(entity, 'previous_position'):
            entity.previous_position = Vector2(entity.position.x, entity.position.y)

        # Update position based on velocity
        entity.position = entity.position + entity.velocity * dt

        # Wrap position at screen boundaries (toroidal topology)
        entity.position = entity.position.wrap(self.screen_width, self.screen_height)

    def apply_force(
        self, entity: PhysicsEntity, force: Vector2, dt: float, max_speed: float | None = None
    ) -> None:
        """Apply force to entity (F = ma, assuming m = 1).

        Args:
            entity: Entity to apply force to
            force: Force vector (acceleration)
            dt: Delta time in seconds
            max_speed: Optional maximum speed limit
        """
        # Apply acceleration (F = ma, a = F/m, assuming m = 1)
        entity.velocity = entity.velocity + force * dt

        # Clamp to max speed if specified
        if max_speed is not None:
            entity.velocity = entity.velocity.clamp(max_speed)

    def apply_drag(self, entity: PhysicsEntity, drag_coefficient: float, dt: float) -> None:
        """Apply drag/friction to entity velocity.

        Args:
            entity: Entity to apply drag to
            drag_coefficient: Drag multiplier per second (e.g., 0.99 for 1% drag)
            dt: Delta time in seconds
        """
        # Apply exponential drag: v = v * drag^dt
        drag_this_frame = drag_coefficient**dt
        entity.velocity = entity.velocity * drag_this_frame
