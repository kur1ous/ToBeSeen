"""Primary application object for the ToBeSeen Pygame project."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pygame

from .scene_manager import SceneFactory, SceneManager
from .scenes import (
    GameplayFinaleScene,
    GameplayScene,
    MainMenuScene,
    ObservationScene,
    ObserverBenchScene,
)
from .scenes.base import SceneDependencies
from .settings import WINDOW


@dataclass
class AppConfig:
    show_fps: bool = True


class GameApp:
    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self._config = config or AppConfig()
        self._screen: Optional[pygame.Surface] = None
        self._clock: Optional[pygame.time.Clock] = None
        self._manager: Optional[SceneManager] = None
        self._running = False
        self._shared_state: dict = {}

    def initialize(self) -> None:
        pygame.init()
        pygame.display.set_caption(WINDOW.title)
        self._screen = pygame.display.set_mode((WINDOW.width, WINDOW.height))
        self._clock = pygame.time.Clock()
        dependencies = SceneDependencies(
            screen=self._screen,
            clock=self._clock,
            shared_state=self._shared_state,
        )
        self._manager = SceneManager(dependencies)
        self._register_scenes()
        self._manager.set_initial("menu")

    def _register_scenes(self) -> None:
        assert self._manager is not None

        self._manager.register(
            SceneFactory(
                name="menu",
                builder=lambda deps: MainMenuScene(deps),
            )
        )
        self._manager.register(
            SceneFactory(
                name="gameplay",
                builder=lambda deps: GameplayScene(deps),
            )
        )
        self._manager.register(
            SceneFactory(
                name="observation",
                builder=lambda deps: ObservationScene(deps),
            )
        )
        self._manager.register(
            SceneFactory(
                name="gameplay_finale",
                builder=lambda deps: GameplayFinaleScene(deps),
            )
        )
        self._manager.register(
            SceneFactory(
                name="observer_bench",
                builder=lambda deps: ObserverBenchScene(deps),
            )
        )

    def run(self) -> None:
        if self._manager is None or self._clock is None or self._screen is None:
            raise RuntimeError("GameApp must be initialized before running")

        self._running = True
        while self._running:
            dt_ms = self._clock.tick(WINDOW.fps)
            dt = dt_ms / 1000.0
            for event in pygame.event.get():
                command = self._manager.handle_event(event)
                if command == "quit":
                    self._running = False
            if not self._running:
                break

            command = self._manager.update(dt)
            if command == "quit":
                self._running = False
                break

            self._manager.draw()
            if self._config.show_fps and self._clock:
                fps = self._clock.get_fps()
                pygame.display.set_caption(f"{WINDOW.title} - {fps:5.1f} FPS")
            pygame.display.flip()
        pygame.quit()

