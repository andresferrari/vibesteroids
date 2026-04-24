# Contracts: Asteroids Game Interfaces

**Feature**: Asteroids Game Clone  
**Branch**: 001-asteroids-game  
**Phase**: Phase 1 - Design  
**Date**: 2026-04-23

## Overview

This document defines the external interfaces and contracts exposed by the Asteroids game. As a self-contained desktop game with no network features, persistence layer, or plugin system, the external interface surface is minimal.

## Command-Line Interface

### Game Execution

**Contract**: Launch game executable

```bash
# Production run
python -m src.main

# Development run with debug mode
python -m src.main --debug

# Run with specific seed (for testing/reproducibility)
python -m src.main --seed 12345
```

**Arguments**:
- `--debug`: Enable debug visualization (collision boxes, FPS counter, spatial grid)
- `--seed SEED`: Set RNG seed for deterministic gameplay (integer)
- `--fullscreen`: Launch in fullscreen mode (default: windowed 800x600)
- `--help`: Display usage information

**Exit Codes**:
- `0`: Normal exit (player closed window)
- `1`: Error (missing dependencies, invalid arguments)

---

## Keyboard Input Contract

### Player Controls

| Key | Action | Behavior |
|-----|--------|----------|
| **Left Arrow** | Rotate counter-clockwise | Ship rotates at 180°/second while held |
| **Right Arrow** | Rotate clockwise | Ship rotates at 180°/second while held |
| **Up Arrow** | Apply thrust | Ship accelerates forward while held |
| **Spacebar** | Fire bullet | Fires bullet on press (rate-limited to 5/second) |
| **Escape** | Quit game | Immediate exit |

**Contract Guarantees**:
- All controls are immediately responsive (<16ms latency)
- No key repeat delay (held keys have continuous effect)
- Multiple simultaneous keys supported (e.g., thrust + rotate + fire)
- Game-over state disables ship controls but allows Escape to quit

---

## Display Output Contract

### Visual Rendering

**Window**:
- Default size: 800x600 pixels
- Resizable: No (fixed aspect ratio maintains gameplay consistency)
- Color depth: 24-bit RGB (rendered monochrome)
- Frame rate: 60 FPS (vsync enabled)

**Rendering Guarantees**:
- All game objects rendered as vector graphics (no sprites/textures)
- Monochrome palette: Black background (0,0,0), White foreground (255,255,255)
- No screen tearing (double-buffered rendering)
- Toroidal wrapping: Objects seamlessly wrap at screen edges

### HUD Elements

**Contract**: Always-visible UI overlay

```
┌─────────────────────────────────┐
│ Lives: ♦♦♦          Score: 0042 │  ← Top-left corner
│                                  │
│                                  │
│        [Game Space]              │
│                                  │
│                                  │
│                                  │
│         GAME OVER                │  ← Centered when applicable
│       Final Score: 0042          │
└─────────────────────────────────┘
```

**Displayed Information**:
- **Lives**: Remaining lives as ship icons (♦) or count (e.g., "Lives: 3")
- **Score**: Current score, right-aligned
- **Game Over**: Centered text with final score when lives reach 0

---

## Future Contracts (Out of Scope for v1)

The following interfaces are **not** implemented in v1 but are reserved for future expansion:

### Save/Load System (Future)

```python
# Potential future contract
def save_game(state: GameState, filepath: str) -> None:
    """Save game state to JSON file."""
    ...

def load_game(filepath: str) -> GameState:
    """Load game state from JSON file."""
    ...
```

### High Score Persistence (Future)

```python
# Potential future contract
def save_high_score(score: int, name: str) -> None:
    """Persist high score to local database."""
    ...

def get_high_scores(limit: int = 10) -> List[Tuple[str, int]]:
    """Retrieve top N high scores."""
    ...
```

### Two-Player Mode (Future)

**Contract**: Extend input handling to support second player

```python
# Second player controls (future)
# W/S: Player 2 rotate
# A: Player 2 thrust
# D: Player 2 fire
```

**Architecture Support**: Current entity system already supports multiple Ship instances, so two-player mode can be added by:
1. Creating second Ship entity
2. Mapping W/A/S/D keys to second ship
3. Extending collision detection to handle ship-ship collisions

---

## Configuration File Contract (Optional)

**Contract**: Optional config.ini for user preferences (future enhancement)

```ini
[Display]
fullscreen = false
width = 800
height = 600

[Audio]
enabled = false
volume = 0.7

[Controls]
; Allow key remapping in future
rotate_left = LEFT
rotate_right = RIGHT
thrust = UP
fire = SPACE
```

**Status**: Not implemented in v1. All settings use hardcoded defaults.

---

## Summary

**v1 Contracts** (Implemented):
1. ✅ **CLI**: Simple execution with optional `--debug` and `--seed` flags
2. ✅ **Input**: Arrow keys + Spacebar for controls, Escape to quit
3. ✅ **Output**: 800x600 windowed display, 60 FPS monochrome vector graphics
4. ✅ **HUD**: Lives and score display, game-over screen

**Future Contracts** (Reserved):
- ❌ Save/load system
- ❌ High score persistence
- ❌ Two-player input mapping
- ❌ Configuration file

**Design Philosophy**: Minimal external interface surface. The game is self-contained and requires no setup beyond running the executable. Future features can extend contracts without breaking existing interface.
