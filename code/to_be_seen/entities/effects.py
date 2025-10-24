"""Reusable visual effect helpers for the ToBeSeen project."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List

import pygame

from ..settings import COLORS, WINDOW


@dataclass
class BubbleParticle:
    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: float
    lifetime: float
    max_lifetime: float

    def update(self, dt: float) -> bool:
        self.position += self.velocity * dt
        self.velocity.y -= 28 * dt
        self.velocity.x *= 0.98
        self.lifetime += dt
        return self.lifetime < self.max_lifetime

    def draw(self, overlay: pygame.Surface) -> None:
        progress = self.lifetime / self.max_lifetime if self.max_lifetime else 1.0
        alpha = max(0.0, 1.0 - progress)
        color = (*COLORS.water_light, int(160 * alpha))
        pygame.draw.circle(
            overlay,
            color,
            (int(self.position.x), int(self.position.y)),
            max(1, int(self.radius * (0.8 + 0.4 * (1.0 - progress)))),
        )


class BubbleEmitter:
    """Simple particle emitter that spawns bubbles rising toward the surface."""

    def __init__(self) -> None:
        self._particles: List[BubbleParticle] = []

    def emit(self, origin: pygame.Vector2, intensity: float = 1.0) -> None:
        intensity = max(0.15, min(intensity, 2.5))
        count = int(2 + 3 * intensity)
        for _ in range(count):
            pos = pygame.Vector2(origin.x + random.uniform(-18, 18), origin.y + random.uniform(-6, 10))
            velocity = pygame.Vector2(random.uniform(-15, 15), random.uniform(-80, -40) * intensity)
            radius = random.uniform(3.0, 6.0) * (0.6 + 0.4 * intensity)
            life = random.uniform(0.8, 1.6)
            self._particles.append(
                BubbleParticle(
                    position=pos,
                    velocity=velocity,
                    radius=radius,
                    lifetime=0.0,
                    max_lifetime=life,
                )
            )

    def update(self, dt: float) -> None:
        alive: List[BubbleParticle] = []
        for particle in self._particles:
            if particle.update(dt):
                if particle.position.y > -20:
                    alive.append(particle)
        self._particles = alive[:256]

    def draw(self, surface: pygame.Surface) -> None:
        if not self._particles:
            return
        overlay = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
        for particle in self._particles:
            particle.draw(overlay)
        surface.blit(overlay, (0, 0))
