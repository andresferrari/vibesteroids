---

description: "Task list template for feature implementation"
---

# Tasks: [FEATURE NAME]

**Input**: Design documents from `/specs/[###-feature-name]/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Game project**: `src/entities/`, `src/systems/`, `src/scenes/`, `tests/` at repository root
- **Modular game**: `game/core/`, `game/entities/`, `game/physics/`, `game/rendering/`
- Paths shown below assume standard game structure - adjust based on plan.md structure

<!-- 
  ============================================================================
  IMPORTANT: The tasks below are SAMPLE TASKS for illustration purposes only.
  
  The /speckit.tasks command MUST replace these with actual tasks based on:
  - User stories from spec.md (with their priorities P1, P2, P3...)
  - Feature requirements from plan.md
  - Entities from data-model.md
  - Endpoints from contracts/
  
  Tasks MUST be organized by user story so each story can be:
  - Implemented independently
  - Tested independently
  - Delivered as an MVP increment
  
  DO NOT keep these sample tasks in the generated tasks.md file.
  ============================================================================
-->

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure per implementation plan
- [ ] T002 Initialize [language] project with [framework] dependencies
- [ ] T003 [P] Configure linting and formatting tools

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core game infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Examples of foundational tasks for game projects (adjust based on your project):

- [ ] T004 Setup game loop with fixed time-step physics (deterministic updates)
- [ ] T005 [P] Implement base entity system with composition architecture
- [ ] T006 [P] Setup rendering system with hardware acceleration
- [ ] T007 [P] Create input handling system with event queue
- [ ] T008 Implement physics system with spatial partitioning (for >50 entities)
- [ ] T009 [P] Setup collision detection framework
- [ ] T010 [P] Create configuration system for game constants (externalized tuning)
- [ ] T011 [P] Implement seedable RNG for deterministic gameplay
- [ ] T012 [P] Setup game state serialization for testing/replay
- [ ] T013 [P] Configure performance profiling and frame time monitoring
- [ ] T014 [P] Create object pooling system for frequently spawned entities

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - [Title] (Priority: P1) 🎯 MVP

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T015 [P] [US1] Unit tests for game mechanic in tests/unit/test_[mechanic].py
- [ ] T016 [P] [US1] Integration test for system interaction in tests/integration/test_[name].py
- [ ] T017 [P] [US1] Gameplay verification test in tests/gameplay/test_[scenario].py

### Implementation for User Story 1

- [ ] T018 [P] [US1] Create [Entity] class in src/entities/[entity].py
- [ ] T019 [P] [US1] Create [Component] in src/entities/[component].py
- [ ] T020 [US1] Implement [System] in src/systems/[system].py (depends on T018, T019)
- [ ] T021 [US1] Add game mechanic in src/scenes/[scene].py
- [ ] T022 [US1] Configure game constants in src/config/[feature].py
- [ ] T023 [US1] Add collision logic for [entity interaction]
- [ ] T024 [US1] Implement spawn/despawn logic with object pooling

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - [Title] (Priority: P2)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [ ] T025 [P] [US2] Unit tests for game mechanic in tests/unit/test_[mechanic].py
- [ ] T026 [P] [US2] Integration test for system interaction in tests/integration/test_[name].py
- [ ] T027 [P] [US2] Gameplay verification test in tests/gameplay/test_[scenario].py

### Implementation for User Story 2

- [ ] T028 [P] [US2] Create [Entity] class in src/entities/[entity].py
- [ ] T029 [US2] Implement [System] in src/systems/[system].py
- [ ] T030 [US2] Add game mechanic in src/scenes/[scene].py
- [ ] T031 [US2] Integrate with User Story 1 components (if needed)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - [Title] (Priority: P3)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [ ] T024 [P] [US3] Contract test for [endpoint] in tests/contract/test_[name].py
- [ ] T025 [P] [US3] Integration test for [user journey] in tests/integration/test_[name].py

### Implementation for User Story 3

- [ ] T026 [P] [US3] Create [Entity] model in src/models/[entity].py
- [ ] T027 [US3] Implement [Service] in src/services/[service].py
- [ ] T028 [US3] Implement [endpoint/feature] in src/[location]/[file].py

**Checkpoint**: All user stories should now be independently functional

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] TXXX [P] Performance profiling and optimization (verify frame budget compliance)
- [ ] TXXX [P] Additional edge-case testing (boundaries, concurrent collisions, zero velocities)
- [ ] TXXX Code cleanup and refactoring for clarity
- [ ] TXXX [P] Documentation updates (README, quickstart, game mechanics)
- [ ] TXXX [P] Difficulty tuning via configuration adjustments
- [ ] TXXX [P] Additional unit tests (if coverage <85%) in tests/unit/
- [ ] TXXX [P] Asset optimization (sprite sheets, audio compression)
- [ ] TXXX Frame time budget validation across all scenarios
- [ ] TXXX Run quickstart.md validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together (if tests requested):
Task: "Unit tests for [mechanic] in tests/unit/test_[mechanic].py"
Task: "Integration test for [system interaction] in tests/integration/test_[name].py"
Task: "Gameplay verification in tests/gameplay/test_[scenario].py"

# Launch all entities/components for User Story 1 together:
Task: "Create [Entity] class in src/entities/[entity].py"
Task: "Create [Component] in src/entities/[component].py"
Task: "Configure game constants in src/config/[feature].py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
