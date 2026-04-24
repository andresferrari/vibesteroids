<!-- SPECKIT START -->
For additional context about technologies to be used, project structure,
shell commands, and other important information, read the current plan:

**Active Feature**: 001-asteroids-game  
**Plan**: specs/001-asteroids-game/plan.md  
**Spec**: specs/001-asteroids-game/spec.md  
**Research**: specs/001-asteroids-game/research.md  
**Data Model**: specs/001-asteroids-game/data-model.md  
**Quickstart**: specs/001-asteroids-game/quickstart.md

**Tech Stack**:
- Python 3.11+
- pygame 2.5+ (SDL2-based, cross-platform 2D rendering)
- pytest (testing framework)
- Fixed time-step physics (60 FPS)
- Vector graphics rendering (monochrome)

**Architecture**:
- Modular systems: physics, collision, rendering, input separated
- Entity-component pattern for game objects
- Deterministic simulation with seedable RNG
- Externalized configuration in src/config/
<!-- SPECKIT END -->
