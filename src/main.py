"""Main entry point for Vibesteroids game.

Constitution principle: Externalize Configuration, Code Clarity.
"""

import argparse
import sys

from src.config.settings import settings
from src.scenes.gameplay import GameplayScene
from src.core.game_loop import GameLoop


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Vibesteroids - Classic arcade game with vector graphics"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode (FPS counter, collision boxes)",
    )

    parser.add_argument(
        "--seed",
        type=int,
        metavar="N",
        help="Set RNG seed for deterministic gameplay (useful for testing)",
    )

    parser.add_argument(
        "--fullscreen",
        action="store_true",
        help="Run in fullscreen mode",
    )

    parser.add_argument(
        "--fps",
        type=int,
        default=60,
        metavar="FPS",
        help="Target frames per second (default: 60)",
    )

    parser.add_argument(
        "--god",
        action="store_true",
        help="Enable god mode (invincibility for testing)",
    )

    return parser.parse_args()


def main() -> int:
    """Main game entry point.

    Returns:
        Exit code (0 for success)
    """
    args = parse_args()

    # Apply settings from CLI args
    settings.debug_mode = args.debug
    settings.show_fps = args.debug
    settings.show_collision_boxes = args.debug
    settings.fullscreen = args.fullscreen
    settings.rng_seed = args.seed
    settings.god_mode = args.god

    try:
        # Create game loop
        loop = GameLoop(target_fps=args.fps)

        # Create gameplay scene
        scene = GameplayScene(game_loop=loop)

        # Run game
        print("Starting Vibesteroids...")
        if settings.rng_seed is not None:
            print(f"Using RNG seed: {settings.rng_seed}")
        if settings.debug_mode:
            print("Debug mode enabled")
        if settings.god_mode:
            print("God mode enabled - Player is invincible")

        loop.run(scene)

        print("Game ended. Thanks for playing!")
        return 0

    except KeyboardInterrupt:
        print("\nGame interrupted by user")
        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if settings.debug_mode:
            import traceback

            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
