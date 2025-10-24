"""Game entities such as the player and NPCs."""

from .player import Player
from .water import WaterSurface, WaveSettings
from .effects import BubbleEmitter

__all__ = ["Player", "WaterSurface", "WaveSettings", "BubbleEmitter"]
