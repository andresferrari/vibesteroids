"""Unit tests for game state management."""

import pytest

from src.core.game_state import GamePhase, GameState


class TestGameStateInitialization:
    """Test game state initialization."""

    def test_default_initialization(self) -> None:
        """Test that game state initializes with correct defaults."""
        state = GameState()

        assert state.lives == 3
        assert state.score == 0
        assert state.wave == 1
        assert state.phase == GamePhase.PLAYING
        assert state.ship_alive is True
        assert state.respawn_timer == 0.0


class TestGameStateScoring:
    """Test score management."""

    def test_add_score(self) -> None:
        """Test adding points to score."""
        state = GameState()
        state.add_score(10)

        assert state.score == 10

    def test_add_score_multiple_times(self) -> None:
        """Test accumulating score over multiple additions."""
        state = GameState()
        state.add_score(5)
        state.add_score(10)
        state.add_score(3)

        assert state.score == 18


class TestGameStateLives:
    """Test life management."""

    def test_lose_life_decrements_count(self) -> None:
        """Test that losing life decrements life count."""
        state = GameState()
        state.lose_life()

        assert state.lives == 2

    def test_lose_life_sets_ship_not_alive(self) -> None:
        """Test that losing life marks ship as not alive."""
        state = GameState()
        state.lose_life()

        assert state.ship_alive is False

    def test_lose_life_triggers_respawn_phase(self) -> None:
        """Test that losing life triggers respawning phase."""
        state = GameState()
        state.lose_life()

        assert state.phase == GamePhase.RESPAWNING
        assert state.is_respawning()

    def test_lose_last_life_triggers_game_over(self) -> None:
        """Test that losing last life triggers game over."""
        state = GameState(lives=1)
        state.lose_life()

        assert state.lives == 0
        assert state.phase == GamePhase.GAME_OVER
        assert state.is_game_over()

    def test_multiple_life_losses(self) -> None:
        """Test losing multiple lives."""
        state = GameState(lives=3)

        state.lose_life()
        assert state.lives == 2
        assert state.phase == GamePhase.RESPAWNING

        state.lose_life()
        assert state.lives == 1
        assert state.phase == GamePhase.RESPAWNING

        state.lose_life()
        assert state.lives == 0
        assert state.phase == GamePhase.GAME_OVER


class TestGameStateRespawning:
    """Test respawn mechanics."""

    def test_respawn_ship_restores_state(self) -> None:
        """Test that respawning restores ship to playing state."""
        state = GameState()
        state.lose_life()

        state.respawn_ship()

        assert state.ship_alive is True
        assert state.phase == GamePhase.PLAYING
        assert state.respawn_timer == 0.0

    def test_respawn_timer_increments(self) -> None:
        """Test that respawn timer increments correctly."""
        state = GameState()
        state.lose_life()

        # Update timer for 0.5 seconds
        should_respawn = state.update_respawn_timer(0.5, 1.0)

        assert state.respawn_timer == 0.5
        assert not should_respawn

    def test_respawn_occurs_after_delay(self) -> None:
        """Test that respawn signal occurs after delay."""
        state = GameState()
        state.lose_life()

        # Update timer past respawn delay
        should_respawn = state.update_respawn_timer(1.5, 1.0)

        assert should_respawn
        assert state.respawn_timer >= 1.0

    def test_respawn_timer_only_updates_during_respawn(self) -> None:
        """Test that respawn timer only updates during respawn phase."""
        state = GameState()

        # Timer shouldn't update during playing phase
        should_respawn = state.update_respawn_timer(1.0, 0.5)

        assert not should_respawn
        assert state.respawn_timer == 0.0


class TestGameStateWaves:
    """Test wave progression."""

    def test_advance_wave(self) -> None:
        """Test advancing to next wave."""
        state = GameState()
        state.advance_wave()

        assert state.wave == 2

    def test_multiple_wave_advances(self) -> None:
        """Test advancing through multiple waves."""
        state = GameState()

        for expected_wave in range(2, 6):
            state.advance_wave()
            assert state.wave == expected_wave


class TestGameStateReset:
    """Test game state reset."""

    def test_reset_restores_defaults(self) -> None:
        """Test that reset restores all default values."""
        state = GameState()

        # Modify state
        state.lives = 0
        state.score = 100
        state.wave = 5
        state.phase = GamePhase.GAME_OVER
        state.ship_alive = False
        state.respawn_timer = 2.5

        # Reset
        state.reset()

        # All values should be restored
        assert state.lives == 3
        assert state.score == 0
        assert state.wave == 1
        assert state.phase == GamePhase.PLAYING
        assert state.ship_alive is True
        assert state.respawn_timer == 0.0


class TestGameStatePhaseQueries:
    """Test phase query methods."""

    def test_is_playing_during_play_phase(self) -> None:
        """Test is_playing returns True during play phase."""
        state = GameState()
        assert state.is_playing()

    def test_is_playing_false_during_respawn(self) -> None:
        """Test is_playing returns False during respawn."""
        state = GameState(phase=GamePhase.RESPAWNING)
        assert not state.is_playing()

    def test_is_game_over_during_game_over_phase(self) -> None:
        """Test is_game_over returns True during game over phase."""
        state = GameState(phase=GamePhase.GAME_OVER)
        assert state.is_game_over()

    def test_is_respawning_during_respawn_phase(self) -> None:
        """Test is_respawning returns True during respawn phase."""
        state = GameState(phase=GamePhase.RESPAWNING)
        assert state.is_respawning()
