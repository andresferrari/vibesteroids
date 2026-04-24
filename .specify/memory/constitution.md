<!--
Sync Impact Report:
Version: 0.0.0 → 1.0.0
Modified: Initial constitution creation
Added: All core principles (I-V) + Performance Standards + Development Workflow
Removed: None
Templates:
  ✅ Updated: .specify/templates/plan-template.md
     - Constitution Check section now includes all 5 game-specific principles with checkboxes
     - Technical Context updated for game projects (framework, rendering, performance goals)
     - Project Structure replaced with game-specific directory layouts
  ✅ Updated: .specify/templates/tasks-template.md
     - Path Conventions updated for game project structures
     - Foundational phase examples replaced with game infrastructure tasks
     - User Story implementation examples use game entities/systems/scenes
     - Polish phase includes performance profiling and frame budget validation
  ✅ Updated: .specify/templates/spec-template.md
     - Added game-specific guidance for user scenarios (gameplay focus, core loop priority)
     - Success Criteria examples updated with performance/gameplay/balance metrics
  ⚠ No updates needed: .specify/templates/constitution-template.md (generic template preserved)
  ⚠ No updates needed: .specify/templates/checklist-template.md (not reviewed yet)
Follow-up:
  - None - all critical templates aligned with constitution
-->


# Asteroids Game Constitution

## Core Principles

### I. Code Clarity & Maintainability
Code MUST be self-documenting and immediately understandable. Every function, class, and module 
has a single, clear responsibility. Complex game logic MUST be broken into discrete, testable 
components (physics, collision detection, rendering, input handling). No "god objects" or 
monolithic update loops. Magic numbers MUST be replaced with named constants. Type hints MUST 
be used throughout for clarity and tooling support.

**Rationale**: Arcade games grow complex quickly. Clean separation prevents bug cascades and 
enables confident iteration on game mechanics.

### II. Performance-First Design
All game loop code MUST target 60 FPS minimum. Frame-critical code paths (collision detection, 
rendering, physics updates) MUST be profiled and optimized. No unnecessary allocations in hot 
loops. Spatial partitioning MUST be used when entity count exceeds 50. Rendering MUST use 
hardware acceleration (pygame's hardware surfaces or equivalent). Performance degradation MUST 
be detected via automated benchmarks before merge.

**Rationale**: Arcade games demand responsive, smooth gameplay. Performance issues break 
immersion and make games unplayable.

### III. Test-Driven Development (NON-NEGOTIABLE)
Every game mechanic MUST have passing tests BEFORE implementation. Test hierarchy: Unit tests 
for game logic (collision math, scoring, spawn timing) → Integration tests for subsystem 
interactions (input → physics → rendering) → Gameplay verification tests (level progression, 
game-over conditions). No PR merges without maintaining 85%+ code coverage. Physics and 
collision code MUST include edge-case tests (boundary conditions, zero velocities, concurrent 
collisions).

**Rationale**: Untested game code leads to subtle bugs that surface only during play. TDD 
ensures reliability and enables confident refactoring.

### IV. Deterministic Simulation
Game state updates MUST be deterministic given identical inputs. Random number generation MUST 
use seedable generators for reproducibility. Physics calculations MUST use fixed time-steps 
(no frame-rate dependent behavior). Game state MUST be serializable for testing, replay, and 
debugging. Delta-time handling MUST prevent spiral-of-death scenarios.

**Rationale**: Deterministic games are testable, debuggable, and enable features like replays. 
Non-deterministic behavior creates impossible-to-reproduce bugs.

### V. Modular Architecture
Game systems MUST be decoupled: Input handling, physics simulation, collision detection, 
rendering, audio, and game state management are separate modules with clear interfaces. Entity 
management MUST use composition over inheritance. Configuration MUST be externalized (spawn 
rates, difficulty curves, physics constants) for rapid iteration. Game logic MUST NOT depend 
on specific rendering implementations.

**Rationale**: Modular design enables parallel development, isolated testing, and easy 
replacement of subsystems (e.g., switching rendering libraries).

## Performance Standards

### Frame Budget Allocation
- Physics & Collision: ≤8ms per frame
- Rendering: ≤8ms per frame
- Input Processing: ≤1ms per frame
- Game Logic: ≤3ms per frame
- Reserve: 4ms buffer for garbage collection / OS scheduling

### Optimization Mandates
- Profile before optimizing; no premature optimization
- Spatial hashing MUST be used for collision detection beyond 50 entities
- Object pooling REQUIRED for frequently spawned entities (bullets, particles)
- Batch rendering calls; minimize state changes
- Asset loading MUST NOT block the game loop

## Development Workflow

### Pre-Commit Requirements
1. All tests pass (`pytest` with no skips except explicitly marked long-running tests)
2. Type checking passes (`mypy --strict`)
3. Linting passes (`ruff` or `flake8` with project config)
4. No performance regressions (automated benchmark comparison)

### Code Review Gates
- Reviewer MUST verify test coverage for new game mechanics
- Performance-critical changes MUST include before/after profiling data
- New features MUST NOT introduce frame drops in benchmark scenarios
- Game state changes MUST be documented with state transition diagrams if complex

### Definition of Done
- Feature implemented with passing tests
- Performance benchmarks meet frame budget
- Documentation updated (docstrings, README if user-facing)
- Manual playtest confirms expected behavior
- No open TODOs or FIXMEs in production code paths

## Governance

This constitution supersedes all informal practices and prior conventions. Amendments MUST be 
documented with rationale, approved via PR review, and include migration guidance for existing 
code. Violations MUST be flagged in code review and cannot be merged. Complexity that violates 
these principles MUST be justified with documented trade-offs and approved by maintainers.

All code submissions MUST demonstrate compliance with principles I-V. Performance-critical 
changes (Principle II) MUST include profiling evidence. Test coverage (Principle III) is 
automatically enforced via CI/CD.

**Version**: 1.0.0 | **Ratified**: 2026-04-23 | **Last Amended**: 2026-04-23
