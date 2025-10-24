"""Scene management for the ToBeSeen game."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Optional

import pygame

from .scenes.base import Scene, SceneDependencies, SceneTransition


@dataclass
class SceneFactory:
    name: str
    builder: Callable[[SceneDependencies], Scene]


class SceneManager:
    """Keeps track of game scenes and their transitions."""

    def __init__(self, context: SceneDependencies) -> None:
        self._context = context
        self._factories: Dict[str, SceneFactory] = {}
        self._current_scene: Optional[Scene] = None

    def register(self, factory: SceneFactory) -> None:
        if factory.name in self._factories:
            raise ValueError(f"Scene '{factory.name}' already registered")
        self._factories[factory.name] = factory

    def set_initial(self, scene_name: str) -> None:
        self._current_scene = self._build_scene(scene_name)
        self._current_scene.on_enter()

    def update(self, dt: float) -> Optional[str]:
        if not self._current_scene:
            return None

        transition = self._current_scene.update(dt)
        if transition is None:
            return None

        if transition.kind is SceneTransition.Kind.SWITCH:
            if transition.target is None:
                raise ValueError("SceneTransition switch requires a target scene name")
            self._swap_scene(transition.target)
            return transition.target

        if transition.kind is SceneTransition.Kind.QUIT:
            return SceneTransition.Kind.QUIT.value

        return None

    def draw(self) -> None:
        if self._current_scene:
            self._current_scene.draw()

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if not self._current_scene:
            return None
        transition = self._current_scene.handle_event(event)
        if transition is None:
            return None

        if transition.kind is SceneTransition.Kind.SWITCH:
            if transition.target is None:
                raise ValueError("SceneTransition switch requires a target scene name")
            self._swap_scene(transition.target)
            return transition.target

        if transition.kind is SceneTransition.Kind.QUIT:
            return SceneTransition.Kind.QUIT.value

        return None

    def _swap_scene(self, scene_name: str) -> None:
        if not self._current_scene:
            return
        self._current_scene.on_exit()
        self._current_scene = self._build_scene(scene_name)
        self._current_scene.on_enter()

    def _build_scene(self, scene_name: str) -> Scene:
        factory = self._factories.get(scene_name)
        if not factory:
            raise KeyError(f"Scene '{scene_name}' not registered")
        return factory.builder(self._context)

    @property
    def current_scene(self) -> Optional[Scene]:
        return self._current_scene
