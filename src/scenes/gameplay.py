"""Gameplay scene - main game logic and state.

Constitution principle: Modular Architecture, Test-Driven Development.
"""

import random
from typing import TYPE_CHECKING

from src.config.constants import CONSTANTS, AsteroidSize
from src.config.settings import settings
from src.core.game_state import GamePhase, GameState
from src.entities.asteroid import Asteroid
from src.entities.bullet import Bullet
from src.entities.ship import Ship
from src.entities.explosion import Explosion
from src.systems.input import GameAction, InputSystem
from src.systems.physics import PhysicsSystem
from src.systems.rendering import RenderingSystem
from src.systems.collision import CollisionSystem
from src.systems.audio import AudioSystem
from src.utils.math import Vector2

if TYPE_CHECKING:
    from src.core.game_loop import GameLoop


class GameplayScene:
    """Main gameplay scene managing game state and entities."""

    def __init__(self, game_loop: "GameLoop") -> None:
        """Initialize gameplay scene.

        Args:
            game_loop: Reference to game loop for FPS tracking
        """
        self.game_loop = game_loop
        self.running = True

        # Initialize systems
        self.input_system = InputSystem()
        self.physics_system = PhysicsSystem()
        self.rendering_system = RenderingSystem()
        self.audio_system = AudioSystem()
        self.collision_system = CollisionSystem()

        # Initialize game state
        self.game_state = GameState()

        # Initialize RNG
        if settings.rng_seed is not None:
            random.seed(settings.rng_seed)

        # Initialize entities
        self.ship: Ship | None = None
        self.bullets: list[Bullet] = []
        self.asteroids: list[Asteroid] = []
        self.explosions: list[Explosion] = []
        self.game_time = 0.0  # Track game time for bullet lifetime
        self.ship_thrusting = False  # Track if ship is currently thrusting
        self.ship_rotating_left = False  # Track if ship is rotating left
        self.ship_rotating_right = False  # Track if ship is rotating right

        # Spawn initial ship and wave
        self._spawn_ship()
        self._spawn_wave()

    def _spawn_ship(self) -> None:
        """Spawn player ship at center with invincibility."""
        center = Vector2(CONSTANTS.SCREEN_WIDTH / 2, CONSTANTS.SCREEN_HEIGHT / 2)
        self.ship = Ship(position=center)
        self.ship.make_invincible()
        self.game_state.respawn_ship()

    def _restart_game(self) -> None:
        """Restart the game from game over state."""
        # Clear all entities
        self.bullets = []
        self.asteroids = []
        self.explosions = []
        self.ship = None
        
        # Reset game state
        self.game_state.reset()
        self.game_time = 0.0
        
        # Spawn new ship and wave
        self._spawn_ship()
        self._spawn_wave()

    def handle_input(self) -> None:
        """Handle input events for this frame."""
        self.input_system.handle_events()

        # Handle quit
        if self.input_system.is_action_active(GameAction.QUIT):
            self.running = False

    def update(self, dt: float) -> None:
        """Update game state with fixed time-step.

        Args:
            dt: Delta time in seconds (fixed time-step)
        """
        self.game_time += dt

        # Handle respawning
        if self.game_state.is_respawning():
            # Stop all thruster sounds during respawn
            self.audio_system.stop_thrust()
            self.audio_system.stop_left_thruster()
            self.audio_system.stop_right_thruster()
            
            if self.game_state.update_respawn_timer(dt, CONSTANTS.SHIP_RESPAWN_DELAY):
                self._spawn_ship()
            # Continue updating asteroids and explosions during respawn
            self._update_asteroids(dt)
            self._update_explosions(dt)
            return

        # Handle game over - allow restart with shoot key
        if self.game_state.is_game_over():
            # Stop all thruster sounds during game over
            self.audio_system.stop_thrust()
            self.audio_system.stop_left_thruster()
            self.audio_system.stop_right_thruster()
            
            # Check for restart input
            if self.input_system.is_action_active(GameAction.FIRE):
                self._restart_game()
                return
            
            # Keep asteroids moving in background
            self._update_asteroids(dt)
            self._update_explosions(dt)
            return

        # Update ship
        if self.ship is not None:
            self._update_ship(dt)

        # Update bullets
        self._update_bullets(dt)

        # Update asteroids
        self._update_asteroids(dt)

        # Update explosions
        self._update_explosions(dt)

        # Check for wave completion
        if len(self.asteroids) == 0:
            self.audio_system.play_wave_clear()
            self.game_state.advance_wave()
            self._spawn_wave()

        # Check collisions
        self._check_collisions()

    def _update_ship(self, dt: float) -> None:
        """Update ship state and physics.

        Args:
            dt: Delta time in seconds
        """
        if self.ship is None:
            return

        # Handle rotation
        self.ship_rotating_left = self.input_system.is_action_active(GameAction.ROTATE_LEFT)
        self.ship_rotating_right = self.input_system.is_action_active(GameAction.ROTATE_RIGHT)
        
        if self.ship_rotating_left:
            self.ship.rotate_left(dt)
            self.audio_system.play_right_thruster()  # Right thruster fires when rotating left
        else:
            self.audio_system.stop_right_thruster()
            
        if self.ship_rotating_right:
            self.ship.rotate_right(dt)
            self.audio_system.play_left_thruster()  # Left thruster fires when rotating right
        else:
            self.audio_system.stop_left_thruster()

        # Apply rotational drag (inertia effect)
        self.ship.apply_rotation_drag(dt)
        
        # Update rotation based on angular velocity
        self.ship.update_rotation(dt)

        # Handle thrust
        self.ship_thrusting = self.input_system.is_action_active(GameAction.THRUST)
        if self.ship_thrusting:
            self.ship.thrust(self.physics_system, dt)
            self.audio_system.play_thrust()
        else:
            self.audio_system.stop_thrust()

        # Apply drag
        self.physics_system.apply_drag(self.ship, CONSTANTS.SHIP_DRAG, dt)

        # Update position
        self.physics_system.update(self.ship, dt)

        # Update timers
        self.ship.update_cooldown(dt)
        self.ship.update_invincibility(dt)

        # Handle firing
        if self.input_system.is_action_active(GameAction.FIRE) and self.ship.can_fire():
            self._fire_bullet()

    def _fire_bullet(self) -> None:
        """Fire a bullet from ship."""
        if self.ship is None:
            return

        bullet_velocity = self.ship.fire_bullet()
        bullet = Bullet(
            position=Vector2(self.ship.position.x, self.ship.position.y),
            velocity=bullet_velocity,
            current_time=self.game_time,
        )
        self.bullets.append(bullet)

    def _update_bullets(self, dt: float) -> None:
        """Update all bullets.

        Args:
            dt: Delta time in seconds
        """
        # Update bullet physics
        for bullet in self.bullets:
            self.physics_system.update(bullet, dt)

        # Remove expired bullets
        self.bullets = [b for b in self.bullets if not b.is_expired(self.game_time)]

    def _spawn_wave(self) -> None:
        """Spawn asteroids for current wave."""
        # Calculate number of asteroids for this wave
        num_asteroids = CONSTANTS.WAVE_1_ASTEROID_COUNT + (
            self.game_state.wave - 1
        ) * CONSTANTS.WAVE_ASTEROID_INCREMENT

        # Calculate speed multiplier for this wave
        speed_multiplier = 1.0 + (self.game_state.wave - 1) * CONSTANTS.WAVE_SPEED_INCREASE

        # Center safe zone
        center = Vector2(CONSTANTS.SCREEN_WIDTH / 2, CONSTANTS.SCREEN_HEIGHT / 2)
        safe_zone = CONSTANTS.SAFE_ZONE_RADIUS

        # Spawn asteroids
        for _ in range(num_asteroids):
            # Generate random position outside safe zone
            while True:
                x = random.uniform(0, CONSTANTS.SCREEN_WIDTH)
                y = random.uniform(0, CONSTANTS.SCREEN_HEIGHT)
                pos = Vector2(x, y)

                # Check if outside safe zone
                if (pos - center).length() > safe_zone:
                    break

            # Generate random velocity
            angle = random.uniform(0, 360)
            speed = CONSTANTS.ASTEROID_BASE_SPEED * speed_multiplier
            velocity = Vector2.from_angle(angle, speed)

            # Create asteroid
            asteroid = Asteroid(
                position=pos,
                velocity=velocity,
                size=AsteroidSize.LARGE,
            )
            self.asteroids.append(asteroid)

    def _update_asteroids(self, dt: float) -> None:
        """Update all asteroids.

        Args:
            dt: Delta time in seconds
        """
        for asteroid in self.asteroids:
            # Update rotation
            asteroid.update_rotation(dt)

            # Update physics (movement and wrapping)
            self.physics_system.update(asteroid, dt)

    def _update_explosions(self, dt: float) -> None:
        """Update all explosions.

        Args:
            dt: Delta time in seconds
        """
        for explosion in self.explosions:
            explosion.update(dt)

        # Remove finished explosions
        self.explosions = [e for e in self.explosions if not e.is_finished()]

    def _check_collisions(self) -> None:
        """Check and handle all collisions."""
        # Check bullet-asteroid collisions
        bullets_to_remove = []
        asteroids_to_remove = []
        new_asteroids = []

        for bullet in self.bullets:
            for asteroid in self.asteroids:
                if asteroid in asteroids_to_remove:
                    continue

                # Use swept collision detection to prevent tunneling
                if self.collision_system.check_swept_bullet_collision(bullet, asteroid):
                    bullets_to_remove.append(bullet)
                    asteroids_to_remove.append(asteroid)

                    # Play explosion sound based on asteroid size
                    if asteroid.size == AsteroidSize.LARGE:
                        self.audio_system.play_explosion(large=True)
                    else:
                        self.audio_system.play_explosion(large=False)

                    # Split asteroid
                    children = asteroid.split()
                    new_asteroids.extend(children)

                    # Award score for small asteroids
                    if asteroid.size == AsteroidSize.SMALL:
                        self.game_state.add_score(CONSTANTS.SCORE_PER_SMALL_ASTEROID)

                    break  # Bullet can only hit one asteroid

        # Remove destroyed bullets and asteroids
        self.bullets = [b for b in self.bullets if b not in bullets_to_remove]
        self.asteroids = [a for a in self.asteroids if a not in asteroids_to_remove]
        self.asteroids.extend(new_asteroids)

        # Check ship-asteroid collisions
        if self.ship is not None and not self.ship.is_invincible and not settings.god_mode:
            for asteroid in self.asteroids:
                if self.collision_system.check_polygon_collision(self.ship, asteroid):
                    # Play ship explosion sound
                    self.audio_system.play_ship_explosion()
                    
                    # Stop thrust sound if playing
                    self.audio_system.stop_thrust()
                    
                    # Create explosion at ship position
                    explosion = Explosion(Vector2(self.ship.position.x, self.ship.position.y))
                    self.explosions.append(explosion)
                    
                    # Ship destroyed
                    self.ship = None
                    self.game_state.lose_life()
                    
                    # Play game over sound if no lives left
                    if self.game_state.is_game_over():
                        self.audio_system.play_game_over()
                    
                    break

    def render(self) -> None:
        """Render the current frame."""
        self.rendering_system.clear()

        # Render ship
        if self.ship is not None:
            # Render thrust flame first (behind ship)
            if self.ship_thrusting:
                flame_vertices = self.ship.get_thrust_flame_vertices()
                # Draw flame in yellow/orange
                self.rendering_system.draw_polygon(flame_vertices, color=CONSTANTS.COLOR_THRUST_FLAME)

            # Render side thrusters (when rotating)
            if self.ship_rotating_left:
                # Rotating counter-clockwise: right front pushes left at front, left rear pushes right at back
                right_front = self.ship.get_right_thruster_front_vertices()
                self.rendering_system.draw_polygon(right_front, color=CONSTANTS.COLOR_THRUST_FLAME)
                left_rear = self.ship.get_left_thruster_rear_vertices()
                self.rendering_system.draw_polygon(left_rear, color=CONSTANTS.COLOR_THRUST_FLAME)
            
            if self.ship_rotating_right:
                # Rotating clockwise: left front pushes right at front, right rear pushes left at back
                left_front = self.ship.get_left_thruster_front_vertices()
                self.rendering_system.draw_polygon(left_front, color=CONSTANTS.COLOR_THRUST_FLAME)
                right_rear = self.ship.get_right_thruster_rear_vertices()
                self.rendering_system.draw_polygon(right_rear, color=CONSTANTS.COLOR_THRUST_FLAME)

            # Render ship
            vertices = self.ship.get_vertices()
            self.rendering_system.draw_polygon(vertices)

            # Debug: Show collision radius
            if settings.show_collision_boxes:
                self.rendering_system.draw_debug_collision_box(
                    self.ship.position, self.ship.get_collision_radius()
                )

        # Render bullets
        for bullet in self.bullets:
            vertices = bullet.get_vertices()
            self.rendering_system.draw_polygon(vertices)

            # Debug: Show collision radius
            if settings.show_collision_boxes:
                self.rendering_system.draw_debug_collision_box(
                    bullet.position, bullet.get_collision_radius()
                )

        # Render asteroids
        for asteroid in self.asteroids:
            vertices = asteroid.get_vertices()
            self.rendering_system.draw_polygon(vertices)

            # Debug: Show collision radius
            if settings.show_collision_boxes:
                self.rendering_system.draw_debug_collision_box(
                    asteroid.position, asteroid.get_collision_radius()
                )

        # Render explosions
        for explosion in self.explosions:
            particles = explosion.get_particle_positions()
            for pos, alpha in particles:
                # Draw particle as small line/dash
                # Alpha affects brightness
                brightness = int(255 * alpha)
                color = (brightness, brightness, brightness)
                # Draw small cross/plus for each particle
                size = 3.0
                self.rendering_system.draw_line(
                    Vector2(pos.x - size, pos.y), Vector2(pos.x + size, pos.y), color=color, width=1
                )
                self.rendering_system.draw_line(
                    Vector2(pos.x, pos.y - size), Vector2(pos.x, pos.y + size), color=color, width=1
                )

        # Render HUD
        self._render_hud()

        # Debug: Show FPS
        if settings.show_fps:
            self.rendering_system.draw_debug_fps(self.game_loop.get_fps())

        # Present frame
        self.rendering_system.present()

    def _render_hud(self) -> None:
        """Render HUD (lives, score)."""
        # Lives (top-left)
        lives_text = f"Lives: {self.game_state.lives}"
        self.rendering_system.draw_text(lives_text, Vector2(10, 10))

        # Score (top-right)
        score_text = f"Score: {self.game_state.score}"
        self.rendering_system.draw_text(
            score_text,
            Vector2(CONSTANTS.SCREEN_WIDTH - 150, 10),
        )

        # Wave (top-center)
        wave_text = f"Wave {self.game_state.wave}"
        self.rendering_system.draw_text(
            wave_text,
            Vector2(CONSTANTS.SCREEN_WIDTH / 2, 10),
            centered=True,
        )

        # Game over
        if self.game_state.is_game_over():
            game_over_text = "GAME OVER"
            self.rendering_system.draw_text(
                game_over_text,
                Vector2(CONSTANTS.SCREEN_WIDTH / 2, CONSTANTS.SCREEN_HEIGHT / 2 - 30),
                centered=True,
            )
            
            # Restart instruction
            restart_text = "PRESS FIRE TO RESTART"
            self.rendering_system.draw_text(
                restart_text,
                Vector2(CONSTANTS.SCREEN_WIDTH / 2, CONSTANTS.SCREEN_HEIGHT / 2 + 20),
                centered=True,
                small=True,
            )
        
        # Controls (bottom of screen)
        controls_text = "ARROWS: Move/Rotate  |  SPACEBAR: Fire"
        self.rendering_system.draw_text(
            controls_text,
            Vector2(CONSTANTS.SCREEN_WIDTH / 2, CONSTANTS.SCREEN_HEIGHT - 20),
            centered=True,
            small=True,
        )

    def is_running(self) -> bool:
        """Check if scene should continue running."""
        return self.running
