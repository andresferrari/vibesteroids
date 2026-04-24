# Feature Specification: Asteroids Game Clone

**Feature Branch**: `001-asteroids-game`  
**Created**: 2026-04-23  
**Status**: Draft  
**Input**: User description: "Build an Asteroids clone, must work in Mac and Linux, use open source components, and have a retro look (monochrome vector graphics). The game is single player (for now, leave room for hot-seat two players in the future), and the player must control a ship (a pointy triangle) that must shoot bullets at asteroids (also polygonal, and which come in 3 sizes: small, medium and large). When shot, each asteroid splits in two asteroids of the immediately smaller size. The small asteroid gets destroyed without splitting, and adds 1 to the score (no other shooting adds to the score). The player's ship gets destroyed upon contact with an asteroid, and the player loses 1 life. 3 lives total, after which it's game over."

## Clarifications

### Session 2026-04-23

- Q: Wave Progression & Difficulty - How should difficulty scale when all asteroids are destroyed? → A: Each wave adds 1 large asteroid AND velocities increase by 10% per wave
- Q: Bullet Wrapping Behavior - Do bullets wrap around screen edges or despawn? → A: Bullets wrap around screen edges AND despawn after 3 seconds
- Q: Keyboard Control Mapping - Which keys control the ship? → A: Arrow keys (Left/Right rotate, Up thrust), Spacebar for fire
- Q: Initial Asteroid Count - How many large asteroids should spawn in wave 1? → A: 4 large asteroids
- Q: Asteroid Split Trajectories - How are split asteroid directions determined? → A: Split at 120° angles from original (60° left, 60° right), inherit parent velocity + random variation (±20%)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ship Control & Shooting (Priority: P1)

Player can control a spaceship that moves and fires projectiles in a 2D space. The ship is represented as a triangle pointing in the direction of travel. The player can rotate the ship, apply thrust to move forward, and fire bullets.

**Why this priority**: This is the core player interaction mechanism. Without ship control and shooting, there is no game. This establishes the fundamental gameplay loop and can be tested independently.

**Independent Test**: Launch the game, use keyboard controls to rotate ship left/right, apply thrust to move, and fire bullets. Verify ship responds to inputs with appropriate physics (momentum, rotation) and bullets spawn from ship position and travel in the direction the ship is facing.

**Acceptance Scenarios**:

1. **Given** the game is running with the player ship visible, **When** the player presses the Left Arrow key, **Then** the ship rotates counter-clockwise
2. **Given** the game is running, **When** the player presses the Right Arrow key, **Then** the ship rotates clockwise
3. **Given** the game is running, **When** the player presses the Up Arrow key, **Then** the ship accelerates in the direction it's facing and maintains momentum
4. **Given** the ship is visible, **When** the player presses the Spacebar, **Then** a bullet spawns at the ship's position and travels in the direction the ship is facing
5. **Given** the player fires a bullet, **When** the bullet reaches the screen edge, **Then** the bullet wraps around to the opposite side of the screen
6. **Given** a bullet has been traveling for 3 seconds, **When** the time limit is reached, **Then** the bullet is despawned
7. **Given** the ship moves off one edge of the screen, **When** the ship crosses the boundary, **Then** the ship wraps around to the opposite edge

---

### User Story 2 - Asteroid Behavior & Destruction (Priority: P2)

Asteroids spawn in the game space and drift in straight lines at constant velocity. Asteroids come in three sizes: large, medium, and small. When a bullet hits an asteroid, the asteroid is destroyed. Large asteroids split into two medium asteroids, medium asteroids split into two small asteroids, and small asteroids are completely destroyed.

**Why this priority**: This creates the primary challenge and objective of the game. Without asteroids to shoot, the game has no purpose. This can be tested independently by spawning asteroids and shooting them without implementing collision damage to the ship.

**Independent Test**: Launch game with asteroids spawned. Fire bullets at asteroids and verify: large asteroids split into two medium asteroids moving in different directions, medium asteroids split into two small asteroids, and small asteroids are destroyed without splitting.

**Acceptance Scenarios**:

1. **Given** a large asteroid exists in the game space, **When** a bullet collides with the large asteroid, **Then** the large asteroid is destroyed and two medium asteroids spawn at that location, one traveling 60° left of the original trajectory, one traveling 60° right, both with velocities within ±20% of the parent's velocity
2. **Given** a medium asteroid exists, **When** a bullet collides with it, **Then** the medium asteroid is destroyed and two small asteroids spawn at that location, one traveling 60° left of the original trajectory, one traveling 60° right, both with velocities within ±20% of the parent's velocity
3. **Given** a small asteroid exists, **When** a bullet collides with it, **Then** the small asteroid is destroyed and no new asteroids spawn
4. **Given** multiple asteroids are on screen, **When** they move, **Then** they travel in straight lines at constant velocity
5. **Given** an asteroid reaches the screen edge, **When** the asteroid crosses the boundary, **Then** the asteroid wraps around to the opposite edge
6. **Given** the game starts, **When** asteroids are initially spawned, **Then** they spawn with random positions, velocities, and sizes following level design rules

---

### User Story 3 - Collision Detection & Life System (Priority: P3)

The player's ship has 3 lives. When the ship collides with an asteroid, the ship is destroyed, the player loses 1 life, and the ship respawns at the center of the screen. After losing all 3 lives, the game displays "Game Over" and stops accepting player input.

**Why this priority**: This adds consequences to gameplay and creates the win/lose condition. Without collision detection, there's no challenge or failure state. This depends on both ship control (P1) and asteroid behavior (P2) being functional.

**Independent Test**: Launch game with ship and asteroids. Deliberately collide ship with asteroids and verify ship destruction, life loss, and respawn behavior. After 3 collisions, verify game over state is triggered.

**Acceptance Scenarios**:

1. **Given** the player has 3 lives and the ship collides with an asteroid, **When** the collision is detected, **Then** the ship is destroyed, lives decrease to 2, and the ship respawns at center screen after a brief delay
2. **Given** the player has 1 life remaining, **When** the ship collides with an asteroid, **Then** lives decrease to 0, the game displays "Game Over", and player input is no longer processed
3. **Given** the ship just respawned after losing a life, **When** the respawn invincibility period is active, **Then** the ship cannot be damaged by asteroids for 2 seconds
4. **Given** the game is running, **When** checking for collisions, **Then** bullet-asteroid collisions and ship-asteroid collisions are detected accurately using polygon collision detection
5. **Given** a bullet hits an asteroid, **When** the collision is processed, **Then** the bullet is destroyed and the asteroid splits or is destroyed
6. **Given** the player ship is present, **When** displaying the HUD, **Then** the current number of lives remaining is visible on screen

---

### User Story 4 - Scoring System (Priority: P4)

The player's score increases by 1 point each time a small asteroid is destroyed. Destroying medium or large asteroids does not directly add to the score (they only split into smaller asteroids). The score is displayed on screen and persists throughout the game session.

**Why this priority**: Scoring provides player feedback and motivation to continue playing. While important for the complete experience, the game is fully playable without it. This is the final polish element.

**Independent Test**: Launch game and shoot asteroids. Verify that only small asteroid destruction increments the score counter displayed on screen, and that large/medium asteroid splits do not change the score.

**Acceptance Scenarios**:

1. **Given** the game starts, **When** the player has not destroyed any small asteroids, **Then** the score displays as 0
2. **Given** a small asteroid is destroyed by a bullet, **When** the destruction is processed, **Then** the score increases by 1
3. **Given** a large asteroid is hit by a bullet and splits, **When** the split occurs, **Then** the score does not increase
4. **Given** a medium asteroid is hit and splits into small asteroids, **When** the split occurs, **Then** the score does not increase
5. **Given** the player has accumulated score, **When** the game ends, **Then** the final score is displayed on the game over screen

---

### Edge Cases

- What happens when the ship respawns at center screen and an asteroid is already at that location? (Respawn invincibility prevents immediate death)
- What happens when asteroids split very close to the screen edge? (Wrapped positioning may cause asteroids to appear on opposite side)
- What happens when the player rapidly fires bullets? (Fire rate limiting prevents bullet spam)
- What happens when all asteroids are destroyed? (New wave spawns: wave number increases by 1, spawn 1 additional large asteroid compared to previous wave, all asteroid velocities increase by 10%)
- What happens when bullet count exceeds a high number? (3-second despawn timer naturally limits bullet count; fire rate limiting provides additional safeguard)
- What happens when two bullets hit the same asteroid simultaneously? (Collision detection processes one hit, asteroid splits once)
- What happens when asteroids split near each other? (120° split angle with velocity variation provides natural separation)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Game MUST run on macOS and Linux operating systems
- **FR-002**: Game MUST use only open-source software components and libraries
- **FR-003**: Game MUST render graphics using monochrome vector graphics with a retro aesthetic
- **FR-004**: Player MUST be able to rotate ship counter-clockwise using Left Arrow key
- **FR-005**: Player MUST be able to rotate ship clockwise using Right Arrow key
- **FR-006**: Player MUST be able to apply forward thrust using Up Arrow key
- **FR-007**: Player MUST be able to fire bullets using Spacebar
- **FR-008**: Ship MUST maintain momentum and drift physics (inertia)
- **FR-008**: Ship and all game objects MUST wrap around screen edges (toroidal topology)
- **FR-009**: Bullets MUST travel in straight lines from ship position in ship's facing direction
- **FR-009a**: Bullets MUST wrap around screen edges like other game objects
- **FR-009b**: Bullets MUST despawn automatically after 3 seconds of travel time
- **FR-010**: Game MUST spawn asteroids in three sizes: large, medium, and small
- **FR-011**: Asteroids MUST move at constant velocity in straight lines
- **FR-012**: Large asteroids MUST split into exactly two medium asteroids when hit by bullets
- **FR-013**: Medium asteroids MUST split into exactly two small asteroids when hit by bullets
- **FR-013a**: When an asteroid splits, the two resulting asteroids MUST travel at 120° angles from the original trajectory (one at +60°, one at -60° from parent direction)
- **FR-013b**: Split asteroids MUST inherit their parent's velocity magnitude with a random variation of ±20%
- **FR-014**: Small asteroids MUST be destroyed completely when hit by bullets (no split)
- **FR-015**: Ship MUST be destroyed when colliding with any asteroid
- **FR-016**: Player MUST start with exactly 3 lives
- **FR-017**: Player MUST lose 1 life each time ship is destroyed by asteroid collision
- **FR-018**: Ship MUST respawn at screen center after being destroyed (if lives remain)
- **FR-019**: Respawned ship MUST have 2 seconds of invincibility after respawn
- **FR-020**: Game MUST enter "Game Over" state when player lives reach 0
- **FR-021**: Game MUST display current score on screen during gameplay
- **FR-022**: Score MUST increase by 1 point only when small asteroids are destroyed
- **FR-023**: Game MUST display final score on game over screen
- **FR-024**: Game MUST implement collision detection between bullets and asteroids
- **FR-025**: Game MUST implement collision detection between ship and asteroids
- **FR-026**: Game architecture MUST support future addition of hot-seat two-player mode
- **FR-027**: Game MUST spawn a new wave when all asteroids are destroyed
- **FR-028**: Each new wave MUST spawn 1 additional large asteroid compared to the previous wave (wave 1: N asteroids, wave 2: N+1 asteroids, etc.)
- **FR-029**: Each new wave MUST increase all asteroid velocities by 10% compared to the previous wave
- **FR-030**: Wave 1 MUST start with exactly 4 large asteroids

### Key Entities

- **Player Ship**: Triangular spaceship controlled by player; has position, velocity, rotation, facing direction; can fire bullets; destroyed on asteroid collision; respawns at center after death
- **Bullet**: Projectile fired by player ship; travels in straight line; wraps around screen edges; has position, velocity, creation timestamp; despawns after 3 seconds or on asteroid collision
- **Asteroid**: Space rock obstacle; three size variants (large, medium, small); has position, velocity, size, polygonal shape; splits into two smaller asteroids when hit (except small size); destroyed completely when small and hit
- **Game State**: Manages player lives (0-3), current score, game phase (playing/game-over), wave progression, asteroid spawn logic
- **HUD Display**: Shows lives remaining, current score, game over message when applicable

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Game maintains 60 FPS with up to 50 asteroids and 20 bullets on screen simultaneously
- **SC-002**: Input lag from keypress to ship response is imperceptible (<16ms input-to-visual feedback)
- **SC-003**: Game runs without crashing for continuous 30-minute play sessions
- **SC-004**: All game objects (ship, asteroids, bullets) render as crisp vector graphics without aliasing artifacts
- **SC-005**: Collision detection has ≤1% false negative rate (missed collisions) during normal gameplay
- **SC-006**: Players can complete one full game cycle (start → play → game over) within 3 minutes when deliberately losing
- **SC-007**: Game executable launches successfully on macOS 11+ and Ubuntu 20.04+ without dependency errors

## Assumptions

- Players are familiar with classic arcade game controls (keyboard input)
- Screen resolution is at least 800x600 pixels (standard windowed display)
- Players have keyboard input available (no gamepad/touch screen support required for v1)
- Network multiplayer is explicitly out of scope for v1 (hot-seat two-player is future consideration)
- ~~Sound effects and music are out of scope for v1~~ **Updated**: Procedural audio system implemented with thrusters, explosions, wave clear, and game over sounds
- High score persistence (save/load) is out of scope for v1 (scores reset on game restart)
- Wave 1 starts with 4 large asteroids, providing balanced initial difficulty (max 28 objects when fully fragmented)
- Bullet fire rate is limited to prevent spam (e.g., maximum 5 bullets per second)
- Bullet 3-second despawn timer naturally limits bullet count; hard cap (e.g., 20 bullets) can serve as fallback safeguard
- Asteroid spawn locations ensure safe player start (no asteroids spawn in center screen area initially)
- Visual style prioritizes authenticity to 1979 Asteroids arcade aesthetic over modern graphical effects

## Implemented Enhancements

Beyond the core requirements, the following features have been implemented to improve gameplay and usability:

### Audio System (Procedural Generation)

**Thruster Sounds**:
- Main thrust: Multi-layered rumble (35Hz) + engine (70Hz) + whine (120Hz) with noise
- Side thrusters: Continuous 0.5s loop at 180-420Hz with fade envelopes
- Continuous playback with 150ms fade-out for smooth transitions
- Dedicated audio channels (0-2) for independent control

**Impact Sounds**:
- Explosion: Sharp transient + sub-bass + noise + tone (varies by asteroid size)
- Ship destruction: Distinct explosion sound effect
- Wave clear: "Ding-dong" bell chime (E5→C5, 0.8s duration)
- Game over: Ululating "wa Wo wa Wo wa Wo" pattern (220Hz↔330Hz, 4 cycles, 3s)

**Audio Configuration**:
- 22050Hz sample rate, mono, 256-sample buffer (low latency)
- numpy-based waveform synthesis for procedural generation
- Volume-controlled channels: thrust (0.25), side thrusters (0.15), effects (0.6-0.7)

### Visual Effects

**Thrust Visualization**:
- Yellow/orange flame (RGB: 255, 220, 0) for main rear thrust
- Dual opposing side thrusters for rotation (front + rear on opposite sides)
- Thrusters aligned parallel to ship triangle sides with proper offset
- Flame direction points inward (realistic thrust physics)
- Dynamic flame length based on ship velocity

**UI Enhancements**:
- Controls display at bottom of screen ("ARROWS: Move/Rotate | SPACEBAR: Fire")
- Persistent HUD with lives, score, and wave counter
- "Press Fire to Restart" message on game over

### Physics Improvements

**Rotational Inertia**:
- Angular velocity model with acceleration (1200°/s²), drag (0.40), and max speed (250°/s)
- Minimal inertia for responsive controls with realistic momentum
- Exponential drag with threshold cutoff to prevent endless rotation

**Collision Detection**:
- Swept collision detection for fast-moving bullets (prevents tunneling)
- Line-segment-circle intersection tests for bullet trajectories
- Previous position tracking for path-based collision checks

**Ship Physics**:
- Linear thrust with momentum and drag (0.99 per second)
- Screen wrapping (toroidal topology) for all entities
- Fixed time-step physics at 60 FPS for determinism

### Gameplay Features

**Restart System**:
- Press Spacebar during game over to instantly restart
- Asteroids continue moving during game over state
- Smooth transition back to gameplay

**Testing & Debug Tools**:
- `--god` flag: Invincibility mode for testing features
- `--debug` flag: FPS counter and collision box visualization
- `--seed` flag: Deterministic gameplay with fixed RNG seed
- `--fullscreen` flag: Fullscreen mode toggle
- `--fps` flag: Custom target frame rate (default: 60)

## Technical Implementation Notes

**Audio Latency**: 256-sample buffer provides ~11.6ms latency at 22050Hz
**Performance**: Maintains 60 FPS with 50+ asteroids and 20 bullets
**Collision Accuracy**: Swept detection prevents bullet tunneling at high velocities
**Audio Generation**: numpy array-based synthesis enables real-time procedural sounds without external audio files
