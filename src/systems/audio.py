"""Audio system for sound effects.

Constitution principle: Modular Architecture.
"""

import math
import pygame
import numpy as np
from typing import Dict

from src.config.constants import CONSTANTS
from src.config.settings import settings


class AudioSystem:
    """Handles audio playback and sound generation."""

    def __init__(self) -> None:
        """Initialize audio system with pygame mixer."""
        self.initialized = False
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.thrust_channel: pygame.mixer.Channel | None = None
        self.left_thruster_channel: pygame.mixer.Channel | None = None
        self.right_thruster_channel: pygame.mixer.Channel | None = None
        
        if not settings.audio_enabled or not CONSTANTS.AUDIO_ENABLED:
            return
            
        try:
            # Initialize pygame mixer
            pygame.mixer.init(
                frequency=CONSTANTS.AUDIO_SAMPLE_RATE,
                size=-16,  # 16-bit signed
                channels=CONSTANTS.AUDIO_CHANNELS,
                buffer=CONSTANTS.AUDIO_BUFFER_SIZE,
            )
            
            # Pre-allocate mixer channels for better performance
            pygame.mixer.set_num_channels(8)
            
            # Reserve channels for thruster sounds
            self.thrust_channel = pygame.mixer.Channel(0)  # Main thrust
            self.left_thruster_channel = pygame.mixer.Channel(1)  # Left side thruster
            self.right_thruster_channel = pygame.mixer.Channel(2)  # Right side thruster
            
            # Generate sound effects
            self._generate_sounds()
            self.initialized = True
            
        except Exception as e:
            print(f"Warning: Failed to initialize audio system: {e}")
            self.initialized = False

    def _generate_sounds(self) -> None:
        """Generate procedural sound effects."""
        sample_rate = CONSTANTS.AUDIO_SAMPLE_RATE
        
        # Main thrust sound - deep engine roar/whine
        self.sounds["thrust"] = self._generate_thrust_sound(sample_rate)
        
        # Side thruster sound - softer, shorter puff
        self.sounds["side_thruster"] = self._generate_side_thruster_sound(sample_rate)
        
        # Explosion sound - short, snappy noise burst for minimal latency
        self.sounds["explosion_small"] = self._generate_explosion_sound(sample_rate, duration=0.2)
        self.sounds["explosion_large"] = self._generate_explosion_sound(sample_rate, duration=0.35)
        
        # Ship destruction - longer, more dramatic explosion
        self.sounds["ship_explosion"] = self._generate_explosion_sound(sample_rate, duration=0.6, pitch_start=200)
        
        # Wave clear sound - positive "ding!"
        self.sounds["wave_clear"] = self._generate_wave_clear_sound(sample_rate)
        
        # Game over sound - sad descending tones (Pacman-style)
        self.sounds["game_over"] = self._generate_game_over_sound(sample_rate)

    def _generate_thrust_sound(self, sample_rate: int, duration: float = 0.6) -> pygame.mixer.Sound:
        """Generate main thrust engine sound - deep roar with whine.
        
        Args:
            sample_rate: Audio sample rate
            duration: Sound duration in seconds
            
        Returns:
            pygame Sound object
        """
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        # Multi-layered engine sound:
        # 1. Very low frequency rumble (30-40Hz)
        rumble_freq = 35
        rumble = np.sin(2 * np.pi * rumble_freq * t)
        
        # 2. Mid-low engine tone (60-80Hz) with slight vibrato
        engine_freq = 70 + 5 * np.sin(2 * np.pi * 3 * t)  # 3Hz vibrato
        engine = np.sin(2 * np.pi * engine_freq * t)
        
        # 3. Higher whine overtone (120Hz)
        whine_freq = 120
        whine = np.sin(2 * np.pi * whine_freq * t) * 0.4
        
        # 4. Broadband noise for texture (turbulence)
        noise = np.random.normal(0, 1, samples)
        # Low-pass filter the noise (simple moving average)
        window_size = 20
        noise = np.convolve(noise, np.ones(window_size)/window_size, mode='same')
        
        # Mix layers: emphasize low rumble and engine tone
        wave = rumble * 0.35 + engine * 0.4 + whine * 0.15 + noise * 0.1
        
        # Apply envelope (fade in/out for looping)
        envelope = np.ones(samples)
        fade_samples = int(sample_rate * 0.08)  # 80ms fade
        envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
        envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)
        wave = wave * envelope
        
        # Normalize and convert to 16-bit integer
        wave = np.clip(wave * 32767 * 0.9, -32768, 32767).astype(np.int16)
        
        # Convert to stereo if needed
        if CONSTANTS.AUDIO_CHANNELS == 2:
            wave = np.column_stack((wave, wave))
        
        return pygame.mixer.Sound(wave)

    def _generate_side_thruster_sound(self, sample_rate: int, duration: float = 0.5) -> pygame.mixer.Sound:
        """Generate side thruster sound - continuous hiss for looping.
        
        Args:
            sample_rate: Audio sample rate
            duration: Sound duration in seconds
            
        Returns:
            pygame Sound object
        """
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        # Continuous filtered noise for smooth looping
        noise = np.random.normal(0, 1, samples)
        
        # Multiple frequency bands for richer sound
        # Higher frequency components for thruster hiss
        tone1 = np.sin(2 * np.pi * 180 * t) * 0.25
        tone2 = np.sin(2 * np.pi * 280 * t) * 0.2
        tone3 = np.sin(2 * np.pi * 420 * t) * 0.15
        
        wave = noise * 0.5 + tone1 + tone2 + tone3
        
        # Smooth envelope for seamless looping (fade in/out)
        envelope = np.ones(samples)
        fade_samples = int(sample_rate * 0.05)  # 50ms fade
        envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
        envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)
        wave = wave * envelope
        
        # Normalize and convert to 16-bit integer
        wave = np.clip(wave * 32767 * 0.6, -32768, 32767).astype(np.int16)
        
        # Convert to stereo if needed
        if CONSTANTS.AUDIO_CHANNELS == 2:
            wave = np.column_stack((wave, wave))
        
        return pygame.mixer.Sound(wave)

    def _generate_explosion_sound(
        self, sample_rate: int, duration: float = 0.5, pitch_start: int = 150
    ) -> pygame.mixer.Sound:
        """Generate explosion sound with punch - sharp attack and rumble.
        
        Args:
            sample_rate: Audio sample rate
            duration: Sound duration in seconds
            pitch_start: Starting pitch in Hz
            
        Returns:
            pygame Sound object
        """
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        # Sharp initial transient (explosion "crack")
        attack_samples = int(sample_rate * 0.02)  # 20ms sharp attack
        initial_crack = np.zeros(samples)
        initial_crack[:attack_samples] = np.random.normal(0, 2.5, attack_samples)  # Very loud initial burst
        
        # Sub-bass rumble for punch (20-60Hz)
        sub_bass_freq = 40 * np.exp(-2 * t / duration)  # Descending from 40Hz
        sub_bass = np.sin(2 * np.pi * sub_bass_freq * t) * 1.2
        
        # Descending pitch sweep (mid frequencies)
        pitch_end = 30
        frequency = pitch_start * np.exp(-3 * t / duration)
        
        # Generate noise burst with pitch modulation
        noise = np.random.normal(0, 1, samples)
        
        # Add tonal component for impact
        phase = np.cumsum(2 * np.pi * frequency / sample_rate)
        tone = np.sin(phase)
        
        # Layer all components: initial crack + sub bass + noise + tone
        # Give more weight to the initial transient and sub-bass for "punch"
        wave = initial_crack * 0.5 + sub_bass * 0.3 + noise * 0.5 + tone * 0.2
        
        # Sharp attack with exponential decay envelope
        envelope = np.exp(-2.5 * t / duration)
        # Keep initial transient at full volume
        envelope[:attack_samples] = 1.0
        wave = wave * envelope
        
        # Normalize and convert to 16-bit integer
        wave = np.clip(wave * 32767, -32768, 32767).astype(np.int16)
        
        # Convert to stereo if needed
        if CONSTANTS.AUDIO_CHANNELS == 2:
            wave = np.column_stack((wave, wave))
        
        return pygame.mixer.Sound(wave)

    def _generate_wave_clear_sound(self, sample_rate: int, duration: float = 0.8) -> pygame.mixer.Sound:
        """Generate wave clear sound - distinct "ding-dong!" chime.
        
        Args:
            sample_rate: Audio sample rate
            duration: Sound duration in seconds
            
        Returns:
            pygame Sound object
        """
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        # Two-tone bell: "Ding" (E5 high) then "Dong" (C5 low)
        # High ding (E5 = 659Hz)
        ding_duration = duration * 0.35
        ding_samples = int(sample_rate * ding_duration)
        t_ding = t[:ding_samples]
        ding = np.sin(2 * np.pi * 659 * t_ding)
        # Add harmonics for richer bell tone
        ding += 0.3 * np.sin(2 * np.pi * 659 * 2 * t_ding)  # First harmonic
        ding += 0.15 * np.sin(2 * np.pi * 659 * 3 * t_ding)  # Second harmonic
        
        # Small gap
        gap_duration = duration * 0.1
        gap_samples = int(sample_rate * gap_duration)
        
        # Low dong (C5 = 523Hz)
        dong_start = ding_samples + gap_samples
        t_dong = t[dong_start:]
        dong_samples = len(t_dong)
        t_dong_normalized = np.linspace(0, duration - ding_duration - gap_duration, dong_samples, False)
        dong = np.sin(2 * np.pi * 523 * t_dong_normalized)
        # Add harmonics for richer bell tone
        dong += 0.3 * np.sin(2 * np.pi * 523 * 2 * t_dong_normalized)
        dong += 0.15 * np.sin(2 * np.pi * 523 * 3 * t_dong_normalized)
        
        # Combine tones
        wave = np.zeros(samples)
        wave[:ding_samples] = ding
        wave[dong_start:] = dong
        
        # Apply envelopes to each tone separately
        # Ding envelope - sharp attack, medium decay
        ding_envelope = np.exp(-3.5 * t_ding / ding_duration)
        attack_samples = int(sample_rate * 0.005)  # 5ms attack
        ding_envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        wave[:ding_samples] *= ding_envelope
        
        # Dong envelope - sharp attack, slower decay
        dong_envelope = np.exp(-2.5 * t_dong_normalized / (duration - ding_duration - gap_duration))
        dong_envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        wave[dong_start:] *= dong_envelope
        
        # Normalize and convert to 16-bit integer
        wave = np.clip(wave * 32767 * 0.9, -32768, 32767).astype(np.int16)
        
        # Convert to stereo if needed
        if CONSTANTS.AUDIO_CHANNELS == 2:
            wave = np.column_stack((wave, wave))
        
        return pygame.mixer.Sound(wave)

    def _generate_game_over_sound(self, sample_rate: int, duration: float = 3.0) -> pygame.mixer.Sound:
        """Generate game over sound - sad ululating "wa Wo wa Wo wa Wo" pattern.
        
        Args:
            sample_rate: Audio sample rate
            duration: Sound duration in seconds
            
        Returns:
            pygame Sound object
        """
        samples = int(sample_rate * duration)
        t = np.linspace(0, duration, samples, False)
        
        # Ululation pattern: alternating between low and high notes
        # "wa" (low) = 220Hz (A3)
        # "Wo" (high) = 330Hz (E4)
        # Pattern: wa Wo wa Wo wa Wo wa Wo (8 notes total)
        
        num_cycles = 4  # 4 complete "wa Wo" cycles
        cycle_duration = duration / num_cycles
        note_duration = cycle_duration / 2  # Each note is half a cycle
        note_samples = int(sample_rate * note_duration)
        
        wave = np.zeros(samples)
        
        # Alternating frequencies
        low_freq = 220  # A3 - "wa"
        high_freq = 330  # E4 - "Wo"
        
        current_pos = 0
        for cycle in range(num_cycles):
            # "wa" (low note)
            if current_pos + note_samples <= samples:
                t_note = np.linspace(0, note_duration, note_samples, False)
                
                # Slight downward pitch bend for "wa" sadness
                freq_wa = low_freq * (1.0 - 0.08 * (t_note / note_duration))
                phase_wa = np.cumsum(2 * np.pi * freq_wa / sample_rate)
                
                # Generate tone with harmonics
                tone_wa = np.sin(phase_wa)
                tone_wa += 0.3 * np.sin(2 * phase_wa)
                tone_wa += 0.15 * np.sin(3 * phase_wa)
                
                # Envelope: quick attack, sustained decay
                envelope_wa = np.exp(-1.5 * t_note / note_duration)
                attack_samples = int(sample_rate * 0.02)
                envelope_wa[:attack_samples] = np.linspace(0, 1, attack_samples)
                
                wave[current_pos:current_pos + note_samples] = tone_wa * envelope_wa
                current_pos += note_samples
            
            # "Wo" (high note)
            if current_pos + note_samples <= samples:
                t_note = np.linspace(0, note_duration, note_samples, False)
                
                # Slight downward pitch bend for "Wo"
                freq_wo = high_freq * (1.0 - 0.08 * (t_note / note_duration))
                phase_wo = np.cumsum(2 * np.pi * freq_wo / sample_rate)
                
                # Generate tone with harmonics
                tone_wo = np.sin(phase_wo)
                tone_wo += 0.3 * np.sin(2 * phase_wo)
                tone_wo += 0.15 * np.sin(3 * phase_wo)
                
                # Envelope: quick attack, sustained decay
                envelope_wo = np.exp(-1.5 * t_note / note_duration)
                attack_samples = int(sample_rate * 0.02)
                envelope_wo[:attack_samples] = np.linspace(0, 1, attack_samples)
                
                wave[current_pos:current_pos + note_samples] = tone_wo * envelope_wo
                current_pos += note_samples
        
        # Overall fade out (slower fade for longer duration)
        overall_fade = np.linspace(1.0, 0.2, samples)
        wave = wave * overall_fade
        
        # Normalize and convert to 16-bit integer
        wave = np.clip(wave * 32767 * 0.85, -32768, 32767).astype(np.int16)
        
        # Convert to stereo if needed
        if CONSTANTS.AUDIO_CHANNELS == 2:
            wave = np.column_stack((wave, wave))
        
        return pygame.mixer.Sound(wave)

    def play_thrust(self) -> None:
        """Play thrust sound (looping)."""
        if not self.initialized or not self.thrust_channel:
            return
            
        sound = self.sounds.get("thrust")
        if sound:
            # Check if thrust is already playing on the dedicated channel
            if not self.thrust_channel.get_busy():
                # Play on loop with dedicated channel
                sound.set_volume(CONSTANTS.THRUST_VOLUME)
                self.thrust_channel.play(sound, loops=-1)  # -1 = infinite loop

    def stop_thrust(self) -> None:
        """Stop thrust sound with fade-out."""
        if not self.initialized or not self.thrust_channel:
            return
            
        # Fade out over 150ms for smooth stop
        if self.thrust_channel.get_busy():
            self.thrust_channel.fadeout(150)

    def play_left_thruster(self) -> None:
        """Play left side thruster sound (looping)."""
        if not self.initialized or not self.left_thruster_channel:
            return
            
        sound = self.sounds.get("side_thruster")
        if sound:
            # Check if left thruster is already playing
            if not self.left_thruster_channel.get_busy():
                sound.set_volume(CONSTANTS.SIDE_THRUSTER_VOLUME)
                self.left_thruster_channel.play(sound, loops=-1)

    def stop_left_thruster(self) -> None:
        """Stop left side thruster sound with fade-out."""
        if not self.initialized or not self.left_thruster_channel:
            return
            
        if self.left_thruster_channel.get_busy():
            self.left_thruster_channel.fadeout(150)

    def play_right_thruster(self) -> None:
        """Play right side thruster sound (looping)."""
        if not self.initialized or not self.right_thruster_channel:
            return
            
        sound = self.sounds.get("side_thruster")
        if sound:
            # Check if right thruster is already playing
            if not self.right_thruster_channel.get_busy():
                sound.set_volume(CONSTANTS.SIDE_THRUSTER_VOLUME)
                self.right_thruster_channel.play(sound, loops=-1)

    def stop_right_thruster(self) -> None:
        """Stop right side thruster sound with fade-out."""
        if not self.initialized or not self.right_thruster_channel:
            return
            
        if self.right_thruster_channel.get_busy():
            self.right_thruster_channel.fadeout(150)

    def play_explosion(self, large: bool = False) -> None:
        """Play explosion sound.
        
        Args:
            large: If True, play large explosion sound
        """
        if not self.initialized:
            return
            
        sound_name = "explosion_large" if large else "explosion_small"
        sound = self.sounds.get(sound_name)
        if sound:
            sound.set_volume(CONSTANTS.EXPLOSION_VOLUME)
            # Find available channel and play immediately (channels 1-7, channel 0 is for thrust)
            channel = pygame.mixer.find_channel(True)  # True = force if no free channels
            if channel:
                channel.play(sound)
            else:
                sound.play()  # Fallback to any available channel

    def play_ship_explosion(self) -> None:
        """Play ship destruction explosion sound."""
        if not self.initialized:
            return
            
        sound = self.sounds.get("ship_explosion")
        if sound:
            sound.set_volume(CONSTANTS.EXPLOSION_VOLUME)
            # Find available channel and play immediately
            channel = pygame.mixer.find_channel(True)  # True = force if no free channels
            if channel:
                channel.play(sound)
            else:
                sound.play()  # Fallback to any available channel

    def play_wave_clear(self) -> None:
        """Play wave clear sound - positive ding."""
        if not self.initialized:
            return
            
        sound = self.sounds.get("wave_clear")
        if sound:
            sound.set_volume(CONSTANTS.WAVE_CLEAR_VOLUME)
            # Find available channel and play immediately
            channel = pygame.mixer.find_channel(True)
            if channel:
                channel.play(sound)
            else:
                sound.play()

    def play_game_over(self) -> None:
        """Play game over sound - sad descending tones."""
        if not self.initialized:
            return
            
        sound = self.sounds.get("game_over")
        if sound:
            sound.set_volume(CONSTANTS.GAME_OVER_VOLUME)
            # Find available channel and play immediately
            channel = pygame.mixer.find_channel(True)
            if channel:
                channel.play(sound)
            else:
                sound.play()

    def cleanup(self) -> None:
        """Clean up audio resources."""
        if self.initialized:
            pygame.mixer.quit()
