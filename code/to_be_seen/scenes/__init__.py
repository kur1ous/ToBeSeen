"""Scene implementations for the ToBeSeen game."""

from .main_menu import MainMenuScene
from .gameplay import GameplayScene
from .observation import ObservationScene
from .gameplay_finale import GameplayFinaleScene
from .observer_bench import ObserverBenchScene

__all__ = [
	"MainMenuScene",
	"GameplayScene",
	"ObservationScene",
	"GameplayFinaleScene",
	"ObserverBenchScene",
]
