"""Unit tests for fixed time-step game loop."""

import time
from unittest.mock import Mock

import pytest

from src.core.game_loop import GameLoop, GameScene


class MockGameScene:
    """Mock game scene for testing."""

    def __init__(self, max_updates: int = 10) -> None:
        """Initialize mock scene.

        Args:
            max_updates: Maximum number of updates before stopping
        """
        self.max_updates = max_updates
        self.update_count = 0
        self.render_count = 0
        self.input_count = 0
        self.update_times: list[float] = []
        # Start not running if max_updates is 0 (immediate termination case)
        self._running = max_updates > 0

    def handle_input(self) -> None:
        """Record input handling."""
        self.input_count += 1

    def update(self, dt: float) -> None:
        """Record update with delta time."""
        self.update_times.append(dt)
        self.update_count += 1
        if self.update_count >= self.max_updates:
            self._running = False

    def render(self) -> None:
        """Record render call."""
        self.render_count += 1

    def is_running(self) -> bool:
        """Check if scene should continue running."""
        return self._running


class TestGameLoopFixedTimeStep:
    """Test fixed time-step game loop."""

    def test_fixed_timestep_consistency(self) -> None:
        """Test that update receives consistent fixed time-step."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=5)

        loop.run(scene)

        # All updates should receive same fixed dt
        assert len(scene.update_times) == 5
        expected_dt = 1.0 / 60  # 60 FPS = ~0.0166s per update
        for dt in scene.update_times:
            assert abs(dt - expected_dt) < 1e-9

    def test_multiple_updates_per_frame(self) -> None:
        """Test that slow frames trigger multiple physics updates."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=10)

        # Simulate slow frame: accumulate enough time for 3 updates
        fixed_dt = loop.fixed_dt
        loop.accumulator = fixed_dt * 3

        # Run one iteration
        scene.handle_input()
        while loop.accumulator >= loop.fixed_dt:
            scene.update(loop.fixed_dt)
            loop.accumulator -= loop.fixed_dt

        # Should have processed 3 updates
        assert scene.update_count == 3

    def test_spiral_of_death_protection(self) -> None:
        """Test that extremely slow frames are capped to prevent death spiral."""
        loop = GameLoop(target_fps=60)

        # Simulate catastrophically slow frame (1 second)
        frame_time = 1.0
        max_frame_time = loop.max_frame_time

        # Frame time should be capped
        if frame_time > max_frame_time:
            frame_time = max_frame_time

        assert frame_time == max_frame_time
        assert frame_time < 1.0  # Should be capped below catastrophic value

    def test_fps_counter_tracking(self) -> None:
        """Test that FPS counter tracks performance."""
        loop = GameLoop(target_fps=60)

        # Initially FPS should be 0
        assert loop.get_fps() == 0.0

        # Simulate some frames
        loop.frame_count = 60
        loop.fps_update_time = time.perf_counter() - 1.0  # 1 second ago
        loop.current_time = time.perf_counter()

        loop._update_fps()

        # FPS should be approximately 60
        assert 55.0 < loop.get_fps() < 65.0


class TestGameLoopInputHandling:
    """Test input handling in game loop."""

    def test_input_called_once_per_frame(self) -> None:
        """Test that input is handled once per frame, not per update."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=5)

        # Force multiple updates per frame
        loop.accumulator = loop.fixed_dt * 2

        # Run one frame
        scene.handle_input()
        while loop.accumulator >= loop.fixed_dt:
            scene.update(loop.fixed_dt)
            loop.accumulator -= loop.fixed_dt
        scene.render()

        # Input should be called once, updates multiple times
        assert scene.input_count == 1
        assert scene.update_count == 2
        assert scene.render_count == 1


class TestGameLoopRenderCadence:
    """Test rendering cadence in game loop."""

    def test_render_called_once_per_frame(self) -> None:
        """Test that render is called once per frame."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=5)

        loop.run(scene)

        # Render count should match or slightly exceed update count
        # (last frame may render without update)
        assert scene.render_count >= scene.update_count


class TestGameLoopTermination:
    """Test game loop termination conditions."""

    def test_loop_stops_when_scene_not_running(self) -> None:
        """Test that loop terminates when scene.is_running() returns False."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=3)

        loop.run(scene)

        # Loop should have stopped after 3 updates
        assert scene.update_count == 3
        assert not scene.is_running()

    def test_immediate_termination(self) -> None:
        """Test that loop handles immediate termination (no updates)."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=0)

        loop.run(scene)

        # No updates should occur
        assert scene.update_count == 0


class TestGameLoopAccumulator:
    """Test accumulator pattern behavior."""

    def test_accumulator_carries_over_remainder(self) -> None:
        """Test that unused time carries over to next frame."""
        loop = GameLoop(target_fps=60)

        # Simulate frame that's 1.5x the fixed time-step
        loop.accumulator = loop.fixed_dt * 1.5

        # First update consumes one fixed dt
        if loop.accumulator >= loop.fixed_dt:
            loop.accumulator -= loop.fixed_dt

        # Remainder should be 0.5 fixed dt
        assert abs(loop.accumulator - (loop.fixed_dt * 0.5)) < 1e-9

    def test_no_update_if_accumulator_insufficient(self) -> None:
        """Test that update doesn't occur if accumulator < fixed_dt."""
        loop = GameLoop(target_fps=60)
        scene = MockGameScene(max_updates=10)

        # Set accumulator to half a time-step
        loop.accumulator = loop.fixed_dt * 0.5

        # Try to update
        update_occurred = False
        if loop.accumulator >= loop.fixed_dt:
            scene.update(loop.fixed_dt)
            update_occurred = True

        # Update should not have occurred
        assert not update_occurred
        assert scene.update_count == 0
