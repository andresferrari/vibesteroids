"""Game state management.

Constitution principle: Modular Architecture.
"""

from dataclasses import dataclass, field
from enum import Enum


class GamePhase(Enum):
    """Current phase of the game."""

    PLAYING = "playing"
    GAME_OVER = "game_over"
    RESPAWNING = "respawning"


@dataclass
class GameState:
    """Core game state tracking."""

    # Player state
    lives: int = 3
    score: int = 0
    wave: int = 1

    # Game phase
    phase: GamePhase = GamePhase.PLAYING

    # Respawn timing
    respawn_timer: float = 0.0

    # Entity collections (to be populated by game scene)
    # Using lists for now, will add spatial partitioning if needed
    ship_alive: bool = True

    def add_score(self, points: int) -> None:
        """Add points to score.

        Args:
            points: Points to add
        """
        self.score += points

    def lose_life(self) -> None:
        """Lose one life and update game phase."""
        self.lives -= 1
        self.ship_alive = False

        if self.lives <= 0:
            self.phase = GamePhase.GAME_OVER
        else:
            self.phase = GamePhase.RESPAWNING

    def respawn_ship(self) -> None:
        """Respawn ship after delay."""
        self.ship_alive = True
        self.phase = GamePhase.PLAYING
        self.respawn_timer = 0.0

    def advance_wave(self) -> None:
        """Progress to next wave."""
        self.wave += 1

    def reset(self) -> None:
        """Reset game state for new game."""
        self.lives = 3
        self.score = 0
        self.wave = 1
        self.phase = GamePhase.PLAYING
        self.respawn_timer = 0.0
        self.ship_alive = True

    def is_playing(self) -> bool:
        """Check if game is in active playing state."""
        return self.phase == GamePhase.PLAYING

    def is_game_over(self) -> bool:
        """Check if game is over."""
        return self.phase == GamePhase.GAME_OVER

    def is_respawning(self) -> bool:
        """Check if ship is respawning."""
        return self.phase == GamePhase.RESPAWNING

    def update_respawn_timer(self, dt: float, respawn_delay: float) -> bool:
        """Update respawn timer and check if respawn should occur.

        Args:
            dt: Delta time in seconds
            respawn_delay: Delay before respawn in seconds

        Returns:
            True if ship should respawn this frame
        """
        if self.is_respawning():
            self.respawn_timer += dt
            if self.respawn_timer >= respawn_delay:
                return True
        return False
