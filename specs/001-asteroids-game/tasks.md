# Tasks: Asteroids Game Clone

**Input**: Design documents from `/specs/001-asteroids-game/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are part of the TDD workflow - tests are written FIRST before implementation (constitution principle III)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Game project**: `src/entities/`, `src/systems/`, `src/scenes/`, `tests/` at repository root
- Paths shown below assume standard game structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project directory structure per implementation plan (src/, tests/, pyproject.toml)
- [ ] T002 [P] Initialize Python project with pyproject.toml (pygame>=2.5.0, Python>=3.11)
- [ ] T003 [P] Create requirements.txt with dev dependencies (pytest, pytest-cov, mypy, ruff)
- [ ] T004 [P] Configure mypy strict mode in mypy.ini
- [ ] T005 [P] Configure ruff linting rules in ruff.toml
- [ ] T006 [P] Create README.md with installation and running instructions
- [ ] T007 [P] Create .python-version file specifying Python 3.11+
- [ ] T008 Create src/__init__.py and all module __init__.py files (entities/, systems/, scenes/, config/, utils/)
- [ ] T009 Create tests/__init__.py and test subdirectory __init__.py files (unit/, integration/, gameplay/)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core game infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T010 Create Vector2 class in src/utils/math.py with type hints (add, sub, mul, length, normalize, rotate, angle, wrap methods)
- [ ] T011 [P] Write unit tests for Vector2 in tests/unit/test_math.py (test all operations, edge cases like zero vectors)
- [ ] T012 Create game constants in src/config/constants.py (GameConstants dataclass with all tuning values from spec)
- [ ] T013 [P] Create settings in src/config/settings.py (Settings dataclass for screen size, FPS, fullscreen)
- [ ] T014 Create main game loop skeleton in src/main.py with pygame initialization and window creation
- [ ] T015 Implement fixed time-step game loop in src/main.py (accumulator pattern, 60 FPS target, delta time handling)
- [ ] T016 [P] Write unit tests for time-step accumulator logic in tests/unit/test_game_loop.py
- [ ] T017 Create InputSystem class in src/systems/input.py (keyboard event polling, key state tracking)
- [ ] T018 [P] Write unit tests for InputSystem in tests/unit/test_input.py (mock pygame events)
- [ ] T019 Create PhysicsSystem class in src/systems/physics.py (position update, velocity update, screen wrapping)
- [ ] T020 [P] Write unit tests for PhysicsSystem in tests/unit/test_physics.py (test wrapping, velocity capping)
- [ ] T021 Create RenderingSystem class in src/systems/rendering.py (clear screen, draw polygons, flip buffer)
- [ ] T022 [P] Write unit tests for RenderingSystem in tests/unit/test_rendering.py (mock pygame surfaces)
- [ ] T023 Create GameState class in src/scenes/gameplay.py (manages score, lives, wave, phase, entity lists)
- [ ] T024 [P] Implement seedable RNG wrapper in src/utils/random.py (for deterministic testing)
- [ ] T025 [P] Write unit tests for GameState initialization in tests/unit/test_game_state.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Ship Control & Shooting (Priority: P1) 🎯 MVP

**Goal**: Player can control ship (rotate, thrust) and fire bullets with proper physics

**Independent Test**: Run game, use arrow keys to rotate/thrust ship, spacebar to fire bullets. Verify momentum, wrapping, and bullet behavior.

### Tests for User Story 1 (TDD - Write FIRST) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T026 [P] [US1] Unit test for Ship entity creation in tests/unit/test_ship.py
- [ ] T027 [P] [US1] Unit test for Ship rotation logic in tests/unit/test_ship.py (left/right, angle normalization)
- [ ] T028 [P] [US1] Unit test for Ship thrust physics in tests/unit/test_ship.py (acceleration, max speed cap)
- [ ] T029 [P] [US1] Unit test for Ship position wrapping in tests/unit/test_ship.py
- [ ] T030 [P] [US1] Unit test for Bullet entity creation in tests/unit/test_bullet.py
- [ ] T031 [P] [US1] Unit test for Bullet lifetime and expiration in tests/unit/test_bullet.py (3-second despawn)
- [ ] T032 [P] [US1] Unit test for Bullet screen wrapping in tests/unit/test_bullet.py
- [ ] T033 [P] [US1] Integration test for ship firing bullets in tests/integration/test_shooting.py (fire rate limiting, bullet spawning)
- [ ] T034 [P] [US1] Integration test for bullet-ship coordination in tests/integration/test_shooting.py (bullets spawn at ship position/direction)

### Implementation for User Story 1

- [ ] T035 [P] [US1] Create Ship entity class in src/entities/ship.py (dataclass with position, velocity, rotation, states)
- [ ] T036 [P] [US1] Implement Ship.rotate() method in src/entities/ship.py (update rotation based on direction)
- [ ] T037 [P] [US1] Implement Ship.thrust() method in src/entities/ship.py (apply acceleration in facing direction)
- [ ] T038 [P] [US1] Implement Ship.update() method in src/entities/ship.py (update timers: fire_cooldown, invincibility_timer)
- [ ] T039 [P] [US1] Implement Ship.get_points() method in src/entities/ship.py (calculate triangle vertices for rendering)
- [ ] T040 [P] [US1] Create Bullet entity class in src/entities/bullet.py (dataclass with position, velocity, creation_time)
- [ ] T041 [P] [US1] Implement Bullet.is_expired() method in src/entities/bullet.py (check 3-second lifetime)
- [ ] T042 [US1] Integrate Ship into PhysicsSystem in src/systems/physics.py (apply thrust, cap velocity, wrap position)
- [ ] T043 [US1] Integrate Bullet into PhysicsSystem in src/systems/physics.py (constant velocity, wrap position, check expiration)
- [ ] T044 [US1] Integrate Ship into RenderingSystem in src/systems/rendering.py (draw triangle with rotation)
- [ ] T045 [US1] Integrate Bullet into RenderingSystem in src/systems/rendering.py (draw small circle)
- [ ] T046 [US1] Implement ship controls in src/systems/input.py (map Left/Right arrows to rotate, Up to thrust, Spacebar to fire)
- [ ] T047 [US1] Implement bullet spawning logic in src/scenes/gameplay.py (create bullet from ship, enforce fire rate limit)
- [ ] T048 [US1] Add Ship and bullet list management to GameState in src/scenes/gameplay.py

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Asteroid Behavior & Destruction (Priority: P2)

**Goal**: Asteroids spawn, move, and split when hit by bullets (large→medium→small)

**Independent Test**: Run game with asteroids spawned. Fire bullets and verify split mechanics (120° angles, ±20% velocity variance).

### Tests for User Story 2 (TDD - Write FIRST) ⚠️

- [ ] T049 [P] [US2] Unit test for Asteroid entity creation in tests/unit/test_asteroid.py (all 3 sizes)
- [ ] T050 [P] [US2] Unit test for Asteroid shape generation in tests/unit/test_asteroid.py (deterministic from seed, 8-12 vertices)
- [ ] T051 [P] [US2] Unit test for Asteroid.split() method in tests/unit/test_asteroid.py (large→2 medium, medium→2 small, small→none)
- [ ] T052 [P] [US2] Unit test for split trajectory angles in tests/unit/test_asteroid.py (verify ±60° from parent)
- [ ] T053 [P] [US2] Unit test for split velocity variance in tests/unit/test_asteroid.py (±20% from parent magnitude)
- [ ] T054 [P] [US2] Unit test for asteroid screen wrapping in tests/unit/test_asteroid.py
- [ ] T055 [P] [US2] Integration test for wave spawning in tests/integration/test_wave_progression.py (wave 1: 4 asteroids, wave 2: 5, etc.)
- [ ] T056 [P] [US2] Integration test for velocity scaling per wave in tests/integration/test_wave_progression.py (+10% per wave)

### Implementation for User Story 2

- [ ] T057 [P] [US2] Create AsteroidSize enum in src/entities/asteroid.py (LARGE, MEDIUM, SMALL)
- [ ] T058 [P] [US2] Create Asteroid entity class in src/entities/asteroid.py (dataclass with position, velocity, size, rotation, shape_seed, base_speed)
- [ ] T059 [P] [US2] Implement Asteroid.get_points() method in src/entities/asteroid.py (generate irregular polygon from seed)
- [ ] T060 [P] [US2] Implement Asteroid.split() method in src/entities/asteroid.py (create 2 children at ±60°, velocity ±20%)
- [ ] T061 [US2] Integrate Asteroid into PhysicsSystem in src/systems/physics.py (constant velocity movement, wrapping)
- [ ] T062 [US2] Integrate Asteroid into RenderingSystem in src/systems/rendering.py (draw irregular polygon)
- [ ] T063 [US2] Implement wave spawning logic in src/scenes/gameplay.py (spawn N large asteroids, avoid center safe zone)
- [ ] T064 [US2] Implement wave progression logic in src/scenes/gameplay.py (detect all asteroids destroyed, spawn next wave with +1 asteroid, +10% speed)
- [ ] T065 [US2] Add asteroid list management to GameState in src/scenes/gameplay.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Collision Detection & Life System (Priority: P3)

**Goal**: Ship-asteroid collision destroys ship and reduces lives; bullet-asteroid collision splits/destroys asteroids

**Independent Test**: Deliberately collide ship with asteroids, verify life loss and respawn. Verify bullet-asteroid collisions work correctly.

### Tests for User Story 3 (TDD - Write FIRST) ⚠️

- [ ] T066 [P] [US3] Unit test for polygon-polygon collision (SAT algorithm) in tests/unit/test_collision.py
- [ ] T067 [P] [US3] Unit test for circle-polygon collision in tests/unit/test_collision.py (bullet-asteroid)
- [ ] T068 [P] [US3] Unit test for collision edge cases in tests/unit/test_collision.py (touching vertices, zero velocity)
- [ ] T069 [P] [US3] Integration test for bullet-asteroid collision handling in tests/integration/test_collisions.py (bullet destroyed, asteroid splits)
- [ ] T070 [P] [US3] Integration test for ship-asteroid collision handling in tests/integration/test_collisions.py (ship destroyed, life lost, respawn)
- [ ] T071 [P] [US3] Integration test for respawn invincibility in tests/integration/test_collisions.py (2-second immunity)
- [ ] T072 [P] [US3] Gameplay test for life system in tests/gameplay/test_lives.py (3 lives, game over at 0)
- [ ] T073 [P] [US3] Gameplay test for respawn behavior in tests/gameplay/test_lives.py (respawn at center, invincibility timer)

### Implementation for User Story 3

- [ ] T074 [P] [US3] Implement SAT collision detection algorithm in src/systems/collision.py (polygon-polygon intersection)
- [ ] T075 [P] [US3] Implement circle-polygon collision in src/systems/collision.py (for bullet-asteroid)
- [ ] T076 [P] [US3] Create CollisionSystem class in src/systems/collision.py (check all entity pairs, handle collision responses)
- [ ] T077 [US3] Implement bullet-asteroid collision response in src/systems/collision.py (destroy bullet, split/destroy asteroid)
- [ ] T078 [US3] Implement ship-asteroid collision response in src/systems/collision.py (check invincibility, destroy ship, reduce lives)
- [ ] T079 [US3] Implement ship respawn logic in src/scenes/gameplay.py (0.5s delay, center position, 2s invincibility)
- [ ] T080 [US3] Implement game over detection in src/scenes/gameplay.py (lives == 0, transition to game over state)
- [ ] T081 [US3] Create GameOverScene in src/scenes/game_over.py (display "GAME OVER" and final score)
- [ ] T082 [US3] Implement HUD rendering in src/systems/rendering.py (display lives count top-left)
- [ ] T083 [US3] Integrate CollisionSystem into main game loop in src/main.py

**Checkpoint**: All user stories 1-3 should now work together

---

## Phase 6: User Story 4 - Scoring System (Priority: P4)

**Goal**: Score increases by 1 when small asteroids are destroyed; score displayed on HUD

**Independent Test**: Shoot asteroids and verify only small asteroid destruction increments score.

### Tests for User Story 4 (TDD - Write FIRST) ⚠️

- [ ] T084 [P] [US4] Unit test for score initialization in tests/unit/test_game_state.py (starts at 0)
- [ ] T085 [P] [US4] Unit test for score increment in tests/unit/test_game_state.py (add_score method)
- [ ] T086 [P] [US4] Gameplay test for scoring rules in tests/gameplay/test_scoring.py (only small asteroids add score)
- [ ] T087 [P] [US4] Gameplay test for score persistence in tests/gameplay/test_scoring.py (score persists across waves)

### Implementation for User Story 4

- [ ] T088 [P] [US4] Add score tracking to GameState in src/scenes/gameplay.py (score: int field)
- [ ] T089 [US4] Implement score increment logic in src/systems/collision.py (increment when small asteroid destroyed)
- [ ] T090 [US4] Implement score HUD rendering in src/systems/rendering.py (display score top-right)
- [ ] T091 [US4] Display final score in GameOverScene in src/scenes/game_over.py (centered below "GAME OVER")

**Checkpoint**: All 4 user stories complete - full game playable

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories, performance optimization, and final validation

- [ ] T092 [P] Add CLI argument parsing in src/main.py (--debug, --seed, --fullscreen, --help)
- [ ] T093 [P] Implement debug visualization mode in src/systems/rendering.py (FPS counter, collision boxes, entity count)
- [ ] T094 [P] Add performance profiling hooks in src/main.py (frame time tracking, warning on >16ms frames)
- [ ] T095 [P] Implement spatial partitioning system in src/systems/spatial.py (spatial hash grid for >50 entities)
- [ ] T096 [P] Integrate spatial partitioning into CollisionSystem in src/systems/collision.py (use when entity count >50)
- [ ] T097 [P] Implement object pooling for bullets in src/utils/pool.py (prevent GC pauses from bullet spam)
- [ ] T098 [P] Add escape key handling in src/systems/input.py (quit game on Escape)
- [ ] T099 [P] Write integration test for complete game cycle in tests/integration/test_game_cycle.py (start → play → game over)
- [ ] T100 [P] Write gameplay test for wave progression in tests/gameplay/test_wave_progression.py (verify wave 1-3 difficulty scaling)
- [ ] T101 [P] Add docstrings to all public methods (constitution: code clarity)
- [ ] T102 [P] Run mypy type checking and fix all errors (--strict mode)
- [ ] T103 [P] Run ruff linting and fix all issues
- [ ] T104 Run pytest with coverage report (ensure 85%+ coverage)
- [ ] T105 Run performance benchmarks with pytest-benchmark (verify frame budgets met)
- [ ] T106 Manual playtest session - verify all acceptance scenarios from spec.md
- [ ] T107 Validate quickstart.md instructions (fresh install test on macOS and Linux)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User Story 1 (P1): Can start after Foundational - No dependencies on other stories
  - User Story 2 (P2): Can start after Foundational - No dependencies on other stories (can parallelize with US1)
  - User Story 3 (P3): Depends on US1 and US2 (needs ship and asteroids to collide)
  - User Story 4 (P4): Depends on US2 and US3 (needs collision detection and asteroid destruction)
- **Polish (Phase 7)**: Depends on all user stories being complete

### Within Each User Story

- **Tests FIRST** (TDD principle): All unit/integration/gameplay tests written before implementation
- Tests must FAIL initially (red phase)
- Implementation tasks make tests pass (green phase)
- Then refactor as needed

### Parallel Opportunities

- **Setup phase**: All tasks T002-T009 can run in parallel
- **Foundational phase**: Test tasks (T011, T016, T018, T020, T022, T025) can run parallel with their corresponding implementations after skeleton is created
- **User Story 1**: Test tasks T026-T034 can run in parallel; Implementation tasks T035-T041 can run in parallel (different files)
- **User Story 2**: Test tasks T049-T056 can run in parallel; Implementation tasks T057-T060 can run in parallel
- **User Story 1 & 2** can be developed in parallel by different developers after Foundational phase
- **Polish phase**: Most tasks (T092-T103) can run in parallel (different concerns)

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (TDD - write first):
Task T026: "Unit test for Ship entity creation"
Task T027: "Unit test for Ship rotation logic"
Task T028: "Unit test for Ship thrust physics"
Task T030: "Unit test for Bullet entity creation"
Task T033: "Integration test for ship firing bullets"

# Launch all entity implementations together:
Task T035: "Create Ship entity class in src/entities/ship.py"
Task T040: "Create Bullet entity class in src/entities/bullet.py"

# Then integrate into systems:
Task T042: "Integrate Ship into PhysicsSystem"
Task T044: "Integrate Ship into RenderingSystem"
Task T046: "Implement ship controls in InputSystem"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks everything)
3. Complete Phase 3: User Story 1 (ship control + shooting)
4. **STOP and VALIDATE**: Test User Story 1 independently (ship moves, rotates, fires bullets)
5. Manual playtest to verify "fun factor"

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Playable ship demo (MVP!)
3. Add User Story 2 → Test independently → Asteroids + shooting demo
4. Add User Story 3 → Test independently → Full collision + lives system
5. Add User Story 4 → Test independently → Complete game with scoring
6. Polish phase → Performance tuning + edge case testing

### TDD Workflow (Constitution Principle III)

For EVERY feature:
1. **Write test first** (ensure it fails - RED phase)
2. **Implement minimum code** to make test pass (GREEN phase)
3. **Refactor** for clarity and performance (keep tests GREEN)
4. **Repeat** for next test

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - **Developer A**: User Story 1 (ship + bullets)
   - **Developer B**: User Story 2 (asteroids + wave spawning)
3. **Developer A + B together**: User Story 3 (collision detection - requires both US1 and US2)
4. **Developer A or B**: User Story 4 (scoring - straightforward)
5. **Team**: Polish phase (performance, edge cases, validation)

---

## Constitution Compliance Checkpoints

After each phase, verify:

**I. Code Clarity**: 
- [ ] All functions <50 lines
- [ ] Type hints on all public methods
- [ ] Magic numbers replaced with named constants
- [ ] No god objects (GameState coordinates, doesn't control)

**II. Performance**:
- [ ] Frame time <16.67ms (60 FPS maintained)
- [ ] Physics system <8ms per frame
- [ ] Collision system <8ms per frame
- [ ] Rendering system <8ms per frame

**III. Test Coverage**:
- [ ] 85%+ code coverage
- [ ] All edge cases have tests
- [ ] Tests are deterministic (use seeded RNG)

**IV. Deterministic Simulation**:
- [ ] Fixed time-step used
- [ ] RNG is seedable
- [ ] Game state is serializable

**V. Modular Architecture**:
- [ ] Systems are decoupled (can test physics without rendering)
- [ ] Entities use composition
- [ ] Configuration externalized

---

## Notes

- **[P] tasks** = different files, no dependencies, safe to parallelize
- **[Story] label** maps task to specific user story for traceability
- **TDD is NON-NEGOTIABLE**: Tests written and failing BEFORE implementation (constitution principle III)
- Each user story should be independently completable and testable
- Stop at any checkpoint to validate story independently
- Commit after each task or logical group
- Run full test suite before merging to main branch

**Total Tasks**: 107  
**MVP Tasks** (Phases 1-3): 48 tasks  
**Full Game** (Phases 1-6): 91 tasks  
**Polished Release** (All phases): 107 tasks

**Estimated Effort**:
- MVP (User Story 1): ~2-3 days
- Full Game (All 4 user stories): ~5-7 days
- Polished Release (with performance tuning): ~7-10 days
