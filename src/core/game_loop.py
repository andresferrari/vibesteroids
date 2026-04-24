"""Core game loop with fixed time-step physics.

Implements accumulator pattern for deterministic simulation.
Constitution principle: Deterministic Simulation.
"""

import time
from typing import Protocol


class GameScene(Protocol):
    """Protocol for game scenes that can be updated and rendered."""

    def handle_input(self) -> None:
        """Handle input events for this frame."""
        ...

    def update(self, dt: float) -> None:
        """Update game state with fixed time-step.

        Args:
            dt: Delta time in seconds (fixed time-step)
        """
        ...

    def render(self) -> None:
        """Render the current frame."""
        ...

    def is_running(self) -> bool:
        """Check if the game should continue running."""
        ...


class GameLoop:
    """Fixed time-step game loop with accumulator pattern."""

    def __init__(self, target_fps: int = 60) -> None:
        """Initialize game loop.

        Args:
            target_fps: Target frames per second (default: 60)
        """
        self.target_fps = target_fps
        self.fixed_dt = 1.0 / target_fps  # Fixed time-step in seconds
        self.accumulator = 0.0
        self.current_time = time.perf_counter()

        # Performance tracking
        self.frame_count = 0
        self.fps_update_time = self.current_time
        self.current_fps = 0.0

        # Frame timing budget (for debug mode)
        self.max_frame_time = self.fixed_dt * 2.0  # Allow 2x budget before skipping

    def run(self, scene: GameScene) -> None:
        """Run the game loop.

        Args:
            scene: Game scene implementing GameScene protocol
        """
        while scene.is_running():
            # Measure frame time
            new_time = time.perf_counter()
            frame_time = new_time - self.current_time
            self.current_time = new_time

            # Prevent spiral of death: cap frame time
            if frame_time > self.max_frame_time:
                frame_time = self.max_frame_time

            # Accumulate frame time
            self.accumulator += frame_time

            # Handle input (once per frame, not per physics step)
            scene.handle_input()

            # Fixed time-step physics updates
            while self.accumulator >= self.fixed_dt:
                scene.update(self.fixed_dt)
                self.accumulator -= self.fixed_dt

            # Render (once per frame)
            scene.render()

            # Update FPS counter
            self._update_fps()

    def _update_fps(self) -> None:
        """Update FPS counter (for debug display)."""
        self.frame_count += 1
        elapsed = self.current_time - self.fps_update_time

        # Update FPS every second
        if elapsed >= 1.0:
            self.current_fps = self.frame_count / elapsed
            self.frame_count = 0
            self.fps_update_time = self.current_time

    def get_fps(self) -> float:
        """Get current FPS (for debug display).

        Returns:
            Current frames per second
        """
        return self.current_fps
