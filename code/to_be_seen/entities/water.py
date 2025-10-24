"""Animated water surface used in the drowning gameplay sequence."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

import pygame

from ..settings import COLORS, WINDOW


@dataclass
class WaveSettings:
    amplitude: float = 16.0
    wavelength: float = 180.0
    speed: float = 0.8
    vertical_offset: float = 0.0


class WaterSurface:
    """Draws and animates a simple sine-wave water body."""

    def __init__(self, top_y: float, wave: WaveSettings | None = None) -> None:
        self._top_y = top_y
        self._wave = wave or WaveSettings()
        self._phase = 0.0
        self._surface_rect = pygame.Rect(0, int(self._top_y), WINDOW.width, WINDOW.height - int(self._top_y))
        self._agitation = 0.0

    def update(self, dt: float) -> None:
        self._phase += dt * self._wave.speed * (1.0 + 0.18 * self._agitation) * 2 * math.pi
        self._agitation = max(self._agitation - dt * 0.6, 0.0)

    def draw(self, target: pygame.Surface) -> None:
        polygon = self._create_wave_polygon()
        overlay = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
        body_color = (*COLORS.water_dark, 180)
        crest_color = (*COLORS.water_light, 240)
        pygame.draw.polygon(overlay, body_color, polygon)
        pygame.draw.lines(overlay, crest_color, False, polygon[: -2], width=3)
        target.blit(overlay, (0, 0))

    def _create_wave_polygon(self) -> List[Tuple[float, float]]:
        points: List[Tuple[float, float]] = []
        resolution = 40
        for i in range(resolution + 1):
            x = (i / resolution) * WINDOW.width
            y = self._top_y + self._wave.vertical_offset
            base_wave = math.sin((x / self._wave.wavelength) * 2 * math.pi + self._phase)
            agit_scale = 1.0 + 0.65 * self._agitation
            y += base_wave * self._wave.amplitude * agit_scale
            if self._agitation > 0:
                y += math.sin((x / 42.0) * 2 * math.pi + self._phase * 1.8) * self._agitation * 6.0
                y += math.sin((x / 18.0) * 2 * math.pi - self._phase * 2.4) * self._agitation * 3.0
            points.append((x, y))
        # Close the polygon down to the bottom corners
        points.append((WINDOW.width, WINDOW.height))
        points.append((0.0, WINDOW.height))
        return points

    @property
    def top_y(self) -> float:
        return self._top_y

    def set_top_y(self, new_top: float) -> None:
        self._top_y = new_top
        self._surface_rect.top = int(self._top_y)
        self._surface_rect.height = WINDOW.height - int(self._top_y)

    def splash(self, strength: float) -> None:
        self._agitation = min(self._agitation + strength, 2.0)

