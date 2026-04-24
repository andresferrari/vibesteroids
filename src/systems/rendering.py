"""Rendering system for vector graphics display.

Constitution principle: Modular Architecture, Performance-First Design.
"""

from typing import Protocol

import pygame

from src.config.constants import CONSTANTS
from src.config.settings import settings
from src.utils.math import Vector2


class Renderable(Protocol):
    """Protocol for entities that can be rendered."""

    def get_vertices(self) -> list[Vector2]:
        """Get vertices for polygon rendering."""
        ...


class RenderingSystem:
    """Handles all rendering operations."""

    def __init__(
        self,
        width: int = CONSTANTS.SCREEN_WIDTH,
        height: int = CONSTANTS.SCREEN_HEIGHT,
        title: str = "Vibesteroids",
    ) -> None:
        """Initialize rendering system.

        Args:
            width: Screen width in pixels
            height: Screen height in pixels
            title: Window title
        """
        pygame.init()

        # Create display surface
        self.width = width
        self.height = height
        flags = pygame.DOUBLEBUF | pygame.HWSURFACE
        if settings.fullscreen:
            flags |= pygame.FULLSCREEN

        try:
            self.screen = pygame.display.set_mode((width, height), flags, vsync=settings.vsync)
        except (TypeError, pygame.error):
            # Fallback for platforms/drivers that do not support explicit vsync.
            self.screen = pygame.display.set_mode((width, height), flags)
        pygame.display.set_caption(title)

        # Font for UI text
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        # Performance tracking
        self.clock = pygame.time.Clock()

    def clear(self) -> None:
        """Clear screen to background color."""
        self.screen.fill(CONSTANTS.COLOR_BACKGROUND)

    def present(self) -> None:
        """Present the rendered frame to screen."""
        pygame.display.flip()

    def draw_polygon(self, vertices: list[Vector2], color: tuple[int, int, int] | None = None) -> None:
        """Draw a closed polygon from vertices.

        Args:
            vertices: List of vertex positions
            color: RGB color tuple (default: foreground color)
        """
        if len(vertices) < 3:
            return

        if color is None:
            color = CONSTANTS.COLOR_FOREGROUND

        # Convert Vector2 to tuples for pygame
        points = [(int(v.x), int(v.y)) for v in vertices]

        # Draw polygon outline
        pygame.draw.polygon(self.screen, color, points, width=2)

    def draw_line(
        self,
        start: Vector2,
        end: Vector2,
        color: tuple[int, int, int] | None = None,
        width: int = 2,
    ) -> None:
        """Draw a line between two points.

        Args:
            start: Start position
            end: End position
            color: RGB color tuple (default: foreground color)
            width: Line width in pixels
        """
        if color is None:
            color = CONSTANTS.COLOR_FOREGROUND

        pygame.draw.line(
            self.screen, color, (int(start.x), int(start.y)), (int(end.x), int(end.y)), width
        )

    def draw_circle(
        self,
        center: Vector2,
        radius: float,
        color: tuple[int, int, int] | None = None,
        width: int = 2,
    ) -> None:
        """Draw a circle outline.

        Args:
            center: Center position
            radius: Circle radius
            color: RGB color tuple (default: foreground color)
            width: Line width (0 for filled)
        """
        if color is None:
            color = CONSTANTS.COLOR_FOREGROUND

        pygame.draw.circle(
            self.screen, color, (int(center.x), int(center.y)), int(radius), width
        )

    def draw_text(
        self,
        text: str,
        position: Vector2,
        color: tuple[int, int, int] | None = None,
        centered: bool = False,
        small: bool = False,
    ) -> None:
        """Draw text on screen.

        Args:
            text: Text string to render
            position: Position for text
            color: RGB color tuple (default: foreground color)
            centered: If True, center text at position
            small: If True, use smaller font
        """
        if color is None:
            color = CONSTANTS.COLOR_FOREGROUND

        font = self.small_font if small else self.font
        text_surface = font.render(text, True, color)

        if centered:
            rect = text_surface.get_rect(center=(int(position.x), int(position.y)))
            self.screen.blit(text_surface, rect)
        else:
            self.screen.blit(text_surface, (int(position.x), int(position.y)))

    def draw_debug_fps(self, fps: float) -> None:
        """Draw FPS counter (debug mode).

        Args:
            fps: Current frames per second
        """
        if settings.show_fps or settings.debug_mode:
            self.draw_text(
                f"FPS: {fps:.1f}",
                Vector2(self.width - 100, 10),
                color=(0, 255, 0),  # Green
                small=True,
            )

    def draw_debug_collision_box(
        self, center: Vector2, radius: float, color: tuple[int, int, int] = (255, 0, 0)
    ) -> None:
        """Draw collision bounding circle (debug mode).

        Args:
            center: Circle center
            radius: Circle radius
            color: RGB color (default: red)
        """
        if settings.show_collision_boxes or settings.debug_mode:
            self.draw_circle(center, radius, color=color, width=1)

    def shutdown(self) -> None:
        """Clean up rendering resources."""
        pygame.quit()
