"""Project-wide configuration values for the ToBeSeen game."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WindowSettings:
    width: int = 960
    height: int = 540
    title: str = "To Be Seen"
    fps: int = 60


@dataclass(frozen=True)
class ColorPalette:
    background: tuple[int, int, int] = (15, 15, 26)
    primary: tuple[int, int, int] = (255, 214, 102)
    accent: tuple[int, int, int] = (111, 255, 233)
    text: tuple[int, int, int] = (232, 232, 232)
    water_light: tuple[int, int, int] = (64, 164, 223)
    water_dark: tuple[int, int, int] = (27, 78, 153)


WINDOW = WindowSettings()
COLORS = ColorPalette()
