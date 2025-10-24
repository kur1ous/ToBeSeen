"""Definitions related to the player-controlled character."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from ..settings import COLORS, WINDOW


@dataclass
class Player:
    position: pygame.Vector2
    size: tuple[int, int] = (48, 48)
    gravity: float = 520.0
    buoyancy_impulse: float = -440.0
    terminal_velocity: float = 240.0
    max_stamina: float = 140.0
    stamina_cost: float = 14.0
    stamina_recovery_rate: float = 12.0
    exhaustion_drain_rate: float = 5.0
    water_drag: float = 4.2

    def __post_init__(self) -> None:
        self._velocity = pygame.Vector2(0, 0)
        self._rect = pygame.Rect(self.position.x, self.position.y, *self.size)
        self._anchor_x = self.position.x
        self._stamina = float(self.max_stamina)
        self._flail_timer = 0.0
        self._flail_strength = 0.0
        self._flail_phase = random.uniform(0, math.tau)
        self._wobble_time = 0.0

    def apply_buoyancy(self) -> bool:
        """Instant upward impulse triggered by the player pressing space."""
        if self._stamina <= 0.0:
            self._flail_strength = min(1.0, self._flail_strength + 0.12)
            return False
        stamina_ratio = self._stamina / self.max_stamina if self.max_stamina else 0.0
        strength_scale = 0.45 + 0.4 * stamina_ratio
        randomness = random.uniform(0.86, 1.03)
        self._velocity.y = self.buoyancy_impulse * strength_scale * randomness
        self._stamina = max(self._stamina - self.stamina_cost, 0.0)
        self._flail_timer = min(self._flail_timer + 0.5, 0.9)
        self._flail_strength = min(1.0, self._flail_strength + 0.45)
        self._flail_phase = random.uniform(0, math.tau)
        return True

    def update(self, dt: float) -> None:
        self._velocity.y += self.gravity * dt
        if self._velocity.y > 0:
            self._velocity.y = min(self._velocity.y, self.terminal_velocity)
            drag = 1.0 - min(0.9, self.water_drag * dt)
            self._velocity.y *= drag
        else:
            # Dampen upward momentum slightly so ascents lose force quickly.
            self._velocity.y *= 0.92
        self.position.y += self._velocity.y * dt
        self.position.x = self._anchor_x
        self._rect.topleft = self.position.xy
        self._clamp_to_window()
        self._wobble_time += dt
        self._flail_timer = max(self._flail_timer - dt, 0.0)
        self._flail_strength = max(self._flail_strength - dt * 0.7, 0.0)

    def tick_stamina(self, dt: float, is_exerting: bool) -> None:
        if self.max_stamina <= 0:
            return
        if is_exerting and self._stamina > 0:
            self._stamina = max(self._stamina - self.exhaustion_drain_rate * dt, 0.0)
        else:
            self._stamina = min(self.max_stamina, self._stamina + self.stamina_recovery_rate * dt)

    def draw(self, surface: pygame.Surface) -> None:
        base_surface = pygame.Surface((self.size[0], self.size[1]), pygame.SRCALPHA)
        pygame.draw.rect(base_surface, COLORS.accent, base_surface.get_rect(), border_radius=8)

        intensity = max(self._flail_strength, 0.15 if self._velocity.y < 0 else 0.05)
        wobble = math.sin(self._wobble_time * 9.5 + self._flail_phase) * 7 * intensity
        angle = math.sin(self._wobble_time * 8.2 + self._flail_phase * 1.4) * 14 * intensity
        scale = 1.0 + 0.15 * intensity * math.sin(self._wobble_time * 11.7 + self._flail_phase * 0.7)
        stretched = pygame.transform.smoothscale(
            base_surface,
            (
                max(1, int(base_surface.get_width() * (1.0 + 0.12 * intensity))),
                max(1, int(base_surface.get_height() * scale)),
            ),
        )
        sprite = pygame.transform.rotozoom(stretched, angle, 1.0)
        sprite_rect = sprite.get_rect(center=self._rect.center)
        sprite_rect.x += int(wobble)
        surface.blit(sprite, sprite_rect)

    def reset(self, position: pygame.Vector2) -> None:
        self.position.xy = position.xy
        self._rect.topleft = self.position.xy
        self._velocity.xy = (0, 0)
        self._anchor_x = self.position.x
        self._stamina = float(self.max_stamina)
        self._flail_timer = 0.0
        self._flail_strength = 0.0
        self._flail_phase = random.uniform(0, math.tau)
        self._wobble_time = 0.0

    def _clamp_to_window(self) -> None:
        self._rect.clamp_ip(pygame.Rect(0, 0, WINDOW.width, WINDOW.height))
        self.position.xy = self._rect.topleft

    def clamp_to_surface(self, surface_y: float, margin: float = 20.0) -> None:
        ceiling = surface_y - margin
        if self._rect.top < ceiling:
            self.position.y = ceiling
            self._rect.top = int(self.position.y)
            self._rect.left = int(self.position.x)
            self.position.xy = self._rect.topleft
            if self._velocity.y < 0:
                self._velocity.y *= 0.35

    @property
    def stamina_ratio(self) -> float:
        if self.max_stamina <= 0:
            return 0.0
        return self._stamina / self.max_stamina

    @property
    def is_exhausted(self) -> bool:
        return self._stamina <= 0.0

    @property
    def rect(self) -> pygame.Rect:
        return self._rect

    @property
    def flail_intensity(self) -> float:
        return max(self._flail_strength, 0.0)
