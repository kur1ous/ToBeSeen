"""Base classes and helpers for game scenes."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

import pygame


class SceneTransition:
    """Value object describing a desired scene transition."""

    class Kind(Enum):
        STAY = "stay"
        SWITCH = "switch"
        QUIT = "quit"

    def __init__(self, kind: "SceneTransition.Kind", target: Optional[str] = None) -> None:
        self.kind = kind
        self.target = target

    @classmethod
    def stay(cls) -> "SceneTransition":
        return cls(cls.Kind.STAY)

    @classmethod
    def switch(cls, target_scene: str) -> "SceneTransition":
        return cls(cls.Kind.SWITCH, target_scene)

    @classmethod
    def quit(cls) -> "SceneTransition":
        return cls(cls.Kind.QUIT)

    def __repr__(self) -> str:  # pragma: no cover - simple debug helper
        if self.kind is self.Kind.SWITCH:
            return f"SceneTransition(kind={self.kind}, target={self.target})"
        return f"SceneTransition(kind={self.kind})"


@dataclass
class SceneDependencies:
    screen: pygame.Surface
    clock: pygame.time.Clock
    shared_state: dict


class Scene:
    """Abstract base class for a game scene."""

    def __init__(self, deps: SceneDependencies) -> None:
        self._deps = deps

    @property
    def screen(self) -> pygame.Surface:
        return self._deps.screen

    @property
    def clock(self) -> pygame.time.Clock:
        return self._deps.clock

    @property
    def shared_state(self) -> dict:
        return self._deps.shared_state

    def on_enter(self) -> None:
        """Hook called when the scene becomes active."""

    def on_exit(self) -> None:
        """Hook called when the scene is deactivated."""

    def handle_event(self, event: pygame.event.Event) -> Optional[SceneTransition]:
        """Process a single event and return a desired transition, if any."""
        return None

    def update(self, dt: float) -> Optional[SceneTransition]:
        """Advance the scene state. dt is in seconds."""
        return None

    def draw(self) -> None:
        """Render the scene to the screen."""

