# Implementation Plan: Asteroids Game Clone

**Branch**: `001-asteroids-game` | **Date**: 2026-04-23 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-asteroids-game/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Build a classic Asteroids arcade game clone in Python with monochrome vector graphics. The game features player ship control (rotation, thrust, firing), asteroid destruction with splitting mechanics (large→medium→small), collision detection, a 3-life system, and progressive difficulty across waves. Technical approach uses pygame for cross-platform 2D rendering with hardware acceleration, fixed time-step physics for deterministic simulation, and modular architecture separating input, physics, collision, rendering, and game state systems.

## Technical Context

**Language/Version**: Python 3.11+ (for modern type hints and performance improvements)  
**Game Framework**: pygame 2.5+ (SDL2-based, cross-platform, hardware acceleration support)  
**Rendering**: Hardware-accelerated surfaces via pygame (SDL2 backend), vector line drawing primitives  
**Testing**: pytest 7+ with game state mocks, deterministic RNG seeding for reproducible tests  
**Target Platform**: Desktop (macOS 11+, Ubuntu 20.04+)
**Project Type**: 2D arcade game (single-player, future hot-seat multiplayer support)  
**Performance Goals**: 60 FPS minimum, target frame times: ≤8ms physics, ≤8ms rendering, 
                        ≤1ms input, ≤3ms logic, 4ms reserve  
**Constraints**: No frame drops with 50 asteroids + 20 bullets (70 entities), deterministic replay support 
                  via seedable RNG, monochrome vector graphics only (no sprites/textures)  
**Scale/Scope**: Max 50 asteroids on screen (wave progression caps at sustainable level), 
                  800x600 minimum window, unlimited waves with scaling difficulty

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Code Clarity & Maintainability**
- [x] Feature responsibilities clearly separated (physics/collision/rendering/input/logic)
- [x] No god objects or monolithic update loops
- [x] Type hints used throughout, magic numbers replaced with constants

**II. Performance-First Design**
- [x] Performance budget allocated (≤8ms physics, ≤8ms rendering, ≤1ms input, ≤3ms logic)
- [x] Profiling plan documented for frame-critical code
- [x] Spatial partitioning planned if entity count >50
- [x] Hardware acceleration strategy identified

**III. Test-Driven Development**
- [x] Test plan covers: unit tests (game logic), integration tests (subsystem interactions), 
      gameplay verification (progression, game-over)
- [x] Edge cases identified (boundaries, zero velocities, concurrent collisions)
- [x] 85%+ code coverage target achievable

**IV. Deterministic Simulation**
- [x] Seedable RNG planned for reproducibility
- [x] Fixed time-step physics documented
- [x] Game state serialization strategy defined
- [x] Delta-time handling prevents spiral-of-death

**V. Modular Architecture**
- [x] Clear interfaces between: input, physics, collision, rendering, audio, state management
- [x] Entity composition over inheritance
- [x] Configuration externalized (spawn rates, difficulty, physics constants)
- [x] Game logic decoupled from rendering implementation

✅ **ALL GATES PASSED** - Proceeding to Phase 0 research

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
asteroids/                    # Root project directory
├── src/
│   ├── __init__.py
│   ├── main.py              # Entry point, game loop
│   ├── entities/            # Game entities
│   │   ├── __init__.py
│   │   ├── ship.py          # Player ship entity
│   │   ├── asteroid.py      # Asteroid entity (all sizes)
│   │   └── bullet.py        # Bullet projectile entity
│   ├── systems/             # Game systems
│   │   ├── __init__.py
│   │   ├── physics.py       # Physics simulation (velocity, position updates)
│   │   ├── collision.py     # Collision detection (polygon-based)
│   │   ├── rendering.py     # Vector graphics rendering
│   │   ├── input.py         # Keyboard input handling
│   │   └── spatial.py       # Spatial partitioning (for >50 entities)
│   ├── scenes/              # Game scenes/states
│   │   ├── __init__.py
│   │   ├── gameplay.py      # Main gameplay scene
│   │   └── game_over.py     # Game over screen
│   ├── config/              # Configuration
│   │   ├── __init__.py
│   │   ├── constants.py     # Game constants (speeds, sizes, etc.)
│   │   └── settings.py      # Runtime settings (screen size, FPS)
│   └── utils/               # Utilities
│       ├── __init__.py
│       ├── math.py          # Vector math, angle utilities
│       ├── pool.py          # Object pooling for bullets
│       └── timer.py         # Game timers (bullet despawn, invincibility)
├── tests/
│   ├── __init__.py
│   ├── unit/                # Unit tests
│   │   ├── test_ship.py
│   │   ├── test_asteroid.py
│   │   ├── test_bullet.py
│   │   ├── test_collision.py
│   │   └── test_physics.py
│   ├── integration/         # Integration tests
│   │   ├── test_game_loop.py
│   │   ├── test_shooting.py
│   │   └── test_wave_progression.py
│   └── gameplay/            # Gameplay verification tests
│       ├── test_lives.py
│       ├── test_scoring.py
│       └── test_game_over.py
├── pyproject.toml           # Project metadata and dependencies
├── requirements.txt         # Pip requirements
├── README.md               # Project documentation
└── .python-version         # Python version specification
```

**Structure Decision**: Single-project layout with clear separation of concerns. Entities are data containers with minimal logic. Systems operate on entities following ECS-like patterns (though not full ECS). Scenes manage game state transitions. This structure supports the modular architecture principle while remaining simple enough for a focused arcade game. Future two-player mode can be added by extending the gameplay scene with additional ship entities.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations identified.** All constitution principles are satisfied by the proposed design:
- ✅ Modular architecture (5 separate systems)
- ✅ Performance targets achievable (pygame hardware acceleration + spatial hashing)
- ✅ TDD workflow enabled (pytest with deterministic game state)
- ✅ Deterministic simulation (fixed time-step + seedable RNG)
- ✅ Clear responsibilities (entities vs systems separation)

---

## Phase 0: Research Complete ✅

**Deliverable**: [research.md](research.md)

**Key Decisions**:
1. **Framework**: pygame 2.5+ selected over pyglet/arcade
2. **Physics**: Fixed time-step with accumulator pattern
3. **Collision**: Polygon SAT + spatial hashing for >50 entities
4. **RNG**: Python's random module with seeding
5. **Testing**: pytest 3-tier strategy (unit/integration/gameplay)
6. **Profiling**: cProfile + pytest-benchmark
7. **Configuration**: Externalized constants in config/

---

## Phase 1: Design Complete ✅

**Deliverables**:
- ✅ [data-model.md](data-model.md) - Entities: Ship, Asteroid, Bullet, GameState
- ✅ [contracts/README.md](contracts/README.md) - CLI, keyboard input, display output
- ✅ [quickstart.md](quickstart.md) - Setup, development workflow, troubleshooting

**Entity Design**:
- Ship: Position, velocity, rotation, invincibility state
- Asteroid: 3 sizes, split mechanics (120° angles, ±20% velocity), deterministic shape
- Bullet: 3-second lifetime, wrapping behavior, constant velocity
- GameState: Lives (3), score, wave progression (4→5→6 asteroids, +10% speed/wave)

**Architecture Validated**:
- ✅ Modular systems (physics, collision, rendering, input, state)
- ✅ Entity-component pattern (composition over inheritance)
- ✅ Externalized configuration (constants.py)
- ✅ Serializable game state (testing + future replay support)

---

## Post-Design Constitution Re-Check ✅

**I. Code Clarity & Maintainability**
- [x] Data model clearly defines all entities with type hints
- [x] Systems have single responsibilities (physics ≠ rendering ≠ collision)
- [x] No god objects (GameState is coordinator, not controller)

**II. Performance-First Design**
- [x] Fixed time-step prevents frame-rate dependency
- [x] Spatial hashing strategy defined for >50 entities
- [x] Object pooling planned for bullets
- [x] Hardware acceleration via pygame HWSURFACE

**III. Test-Driven Development**
- [x] Test directories mirror source structure (unit/integration/gameplay)
- [x] Deterministic game state enables reproducible tests
- [x] Collision edge cases documented in data model

**IV. Deterministic Simulation**
- [x] Fixed time-step implemented (accumulator pattern)
- [x] Seedable RNG for asteroid spawning and splitting
- [x] Game state is serializable (dataclasses with asdict/from_dict)

**V. Modular Architecture**
- [x] Systems are decoupled (can test physics without rendering)
- [x] Entities use composition (Ship has Vector2, not inherits from Position)
- [x] Configuration externalized (constants.py, settings.py)

**✅ ALL CHECKS PASSED** - Design ready for implementation

---

## Summary

**Feature**: Classic Asteroids arcade game clone with monochrome vector graphics, progressive difficulty, and deterministic gameplay.

**Technology Stack**:
- Python 3.11+ with pygame 2.5+ (SDL2)
- pytest for testing, mypy for type checking, ruff for linting
- Fixed time-step physics (60 FPS), polygon collision detection

**Key Design Decisions**:
1. Modular architecture: Separate systems for physics, collision, rendering, input
2. Entity-component pattern: Entities are data, systems are behavior
3. Deterministic simulation: Fixed time-step + seedable RNG
4. Externalized configuration: Easy gameplay tuning without code changes
5. Comprehensive testing: 85%+ coverage target with 3-tier test strategy

**Phase 0 (Research)**: ✅ Complete  
**Phase 1 (Design)**: ✅ Complete  
**Phase 2 (Tasks)**: Ready for `/speckit.tasks` command

**Artifacts Generated**:
- [plan.md](plan.md) - This file
- [research.md](research.md) - Technical research and decisions
- [data-model.md](data-model.md) - Entity and relationship design
- [contracts/README.md](contracts/README.md) - External interface contracts
- [quickstart.md](quickstart.md) - Developer setup and workflow guide

**Agent Context Updated**: [.github/copilot-instructions.md](../.github/copilot-instructions.md) now references this plan

**Next Command**: `/speckit.tasks` to generate actionable task list
