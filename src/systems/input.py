"""Input system for handling keyboard input.

Constitution principle: Modular Architecture.
"""

from dataclasses import dataclass, field
from enum import Enum

import pygame


class GameAction(Enum):
    """Game actions mapped from keyboard input."""

    ROTATE_LEFT = "rotate_left"
    ROTATE_RIGHT = "rotate_right"
    THRUST = "thrust"
    FIRE = "fire"
    QUIT = "quit"


@dataclass
class InputState:
    """Current state of game inputs."""

    rotate_left: bool = False
    rotate_right: bool = False
    thrust: bool = False
    fire: bool = False
    quit: bool = False

    # Fire button edge detection (for single-shot vs auto-fire)
    fire_pressed_this_frame: bool = False
    _fire_was_pressed_last_frame: bool = False


class InputSystem:
    """Handles keyboard input and maps to game actions."""

    def __init__(self) -> None:
        """Initialize input system with default key bindings."""
        self.key_bindings: dict[int, GameAction] = {
            pygame.K_LEFT: GameAction.ROTATE_LEFT,
            pygame.K_RIGHT: GameAction.ROTATE_RIGHT,
            pygame.K_UP: GameAction.THRUST,
            pygame.K_SPACE: GameAction.FIRE,
            pygame.K_ESCAPE: GameAction.QUIT,
        }
        self.state = InputState()

    def handle_events(self) -> None:
        """Process pygame events and update input state."""
        # Reset edge-triggered states
        self.state.fire_pressed_this_frame = False

        # Track fire button state for edge detection
        fire_pressed_now = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.state.quit = True
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)
            elif event.type == pygame.KEYUP:
                self._handle_keyup(event.key)

        # Detect fire button press edge (button down this frame but not last frame)
        keys = pygame.key.get_pressed()
        fire_pressed_now = keys[pygame.K_SPACE]

        if fire_pressed_now and not self.state._fire_was_pressed_last_frame:
            self.state.fire_pressed_this_frame = True

        self.state._fire_was_pressed_last_frame = fire_pressed_now

    def _handle_keydown(self, key: int) -> None:
        """Handle key down event.

        Args:
            key: Pygame key code
        """
        action = self.key_bindings.get(key)
        if action == GameAction.ROTATE_LEFT:
            self.state.rotate_left = True
        elif action == GameAction.ROTATE_RIGHT:
            self.state.rotate_right = True
        elif action == GameAction.THRUST:
            self.state.thrust = True
        elif action == GameAction.FIRE:
            self.state.fire = True
        elif action == GameAction.QUIT:
            self.state.quit = True

    def _handle_keyup(self, key: int) -> None:
        """Handle key up event.

        Args:
            key: Pygame key code
        """
        action = self.key_bindings.get(key)
        if action == GameAction.ROTATE_LEFT:
            self.state.rotate_left = False
        elif action == GameAction.ROTATE_RIGHT:
            self.state.rotate_right = False
        elif action == GameAction.THRUST:
            self.state.thrust = False
        elif action == GameAction.FIRE:
            self.state.fire = False

    def is_action_active(self, action: GameAction) -> bool:
        """Check if a game action is currently active.

        Args:
            action: Game action to check

        Returns:
            True if action is active
        """
        if action == GameAction.ROTATE_LEFT:
            return self.state.rotate_left
        elif action == GameAction.ROTATE_RIGHT:
            return self.state.rotate_right
        elif action == GameAction.THRUST:
            return self.state.thrust
        elif action == GameAction.FIRE:
            return self.state.fire
        elif action == GameAction.QUIT:
            return self.state.quit
        return False

    def reset(self) -> None:
        """Reset input state (useful for scene transitions)."""
        self.state = InputState()
