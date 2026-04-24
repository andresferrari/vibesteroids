# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: [e.g., Python 3.11+ or NEEDS CLARIFICATION]  
**Game Framework**: [e.g., pygame, pyglet, arcade, or NEEDS CLARIFICATION]  
**Rendering**: [e.g., hardware surfaces, OpenGL, or NEEDS CLARIFICATION]  
**Testing**: [e.g., pytest with game state mocks or NEEDS CLARIFICATION]  
**Target Platform**: [e.g., Desktop (Windows/Mac/Linux), Web (WASM), or NEEDS CLARIFICATION]
**Project Type**: [2D arcade game]  
**Performance Goals**: [60 FPS minimum, target frame times: ≤8ms physics, ≤8ms rendering, 
                        ≤1ms input, ≤3ms logic, 4ms reserve]  
**Constraints**: [e.g., no frame drops during max entity count, deterministic replay support, 
                  or NEEDS CLARIFICATION]  
**Scale/Scope**: [e.g., max concurrent entities, screen resolution, level count, 
                  or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**I. Code Clarity & Maintainability**
- [ ] Feature responsibilities clearly separated (physics/collision/rendering/input/logic)
- [ ] No god objects or monolithic update loops
- [ ] Type hints used throughout, magic numbers replaced with constants

**II. Performance-First Design**
- [ ] Performance budget allocated (≤8ms physics, ≤8ms rendering, ≤1ms input, ≤3ms logic)
- [ ] Profiling plan documented for frame-critical code
- [ ] Spatial partitioning planned if entity count >50
- [ ] Hardware acceleration strategy identified

**III. Test-Driven Development**
- [ ] Test plan covers: unit tests (game logic), integration tests (subsystem interactions), 
      gameplay verification (progression, game-over)
- [ ] Edge cases identified (boundaries, zero velocities, concurrent collisions)
- [ ] 85%+ code coverage target achievable

**IV. Deterministic Simulation**
- [ ] Seedable RNG planned for reproducibility
- [ ] Fixed time-step physics documented
- [ ] Game state serialization strategy defined
- [ ] Delta-time handling prevents spiral-of-death

**V. Modular Architecture**
- [ ] Clear interfaces between: input, physics, collision, rendering, audio, state management
- [ ] Entity composition over inheritance
- [ ] Configuration externalized (spawn rates, difficulty, physics constants)
- [ ] Game logic decoupled from rendering implementation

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
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths. The delivered plan must not include Option labels.
-->

```text
# Game Project Structure (DEFAULT for 2D arcade games)
src/
├── entities/          # Game entities (player, enemies, projectiles)
├── systems/           # Game systems (physics, collision, rendering, input)
├── scenes/            # Game scenes/states (menu, gameplay, game-over)
├── config/            # Configuration (difficulty, spawn rates, constants)
└── utils/             # Utilities (math, spatial partitioning, object pools)

tests/
├── unit/              # Unit tests (game logic, collision math, scoring)
├── integration/       # Integration tests (subsystem interactions)
└── gameplay/          # Gameplay verification tests (progression, win/lose)

assets/                # Game assets (sprites, sounds, fonts)
└── [organized by type]

# [REMOVE IF UNUSED] Alternative: Modular game architecture
game/
├── core/              # Core game loop and engine
├── entities/          # Entity management and components
├── physics/           # Physics simulation
├── rendering/         # Rendering system
├── audio/             # Audio system
└── input/             # Input handling

tests/
└── [same as above]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above. For game projects, justify whether monolithic or 
modular architecture based on complexity and team size.]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
