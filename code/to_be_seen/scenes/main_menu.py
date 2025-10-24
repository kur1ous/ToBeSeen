"""Main menu scene implementation."""

from __future__ import annotations

from typing import Optional

import pygame

from ..settings import COLORS, WINDOW
from .base import Scene, SceneDependencies, SceneTransition


class MainMenuScene(Scene):
    def __init__(self, deps: SceneDependencies) -> None:
        super().__init__(deps)
        self._title_font: Optional[pygame.font.Font] = None
        self._menu_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None
        self._selection_index: int = 0
        self._options = ["Start", "Quit"]

    def on_enter(self) -> None:
        self._title_font = pygame.font.SysFont("arial", 64, bold=True)
        self._menu_font = pygame.font.SysFont("arial", 32)
        self._info_font = pygame.font.SysFont("arial", 22)

    def handle_event(self, event: pygame.event.Event) -> Optional[SceneTransition]:
        if event.type == pygame.QUIT:
            return SceneTransition.quit()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self._selection_index = (self._selection_index - 1) % len(self._options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._selection_index = (self._selection_index + 1) % len(self._options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._activate_option()
        return None

    def _activate_option(self) -> SceneTransition:
        option = self._options[self._selection_index]
        if option == "Start":
            return SceneTransition.switch("gameplay")
        return SceneTransition.quit()

    def draw(self) -> None:
        self.screen.fill(COLORS.background)
        if not self._title_font or not self._menu_font or not self._info_font:
            return

        title_surface = self._title_font.render(WINDOW.title, True, COLORS.primary)
        title_rect = title_surface.get_rect(center=(WINDOW.width // 2, WINDOW.height // 3))
        self.screen.blit(title_surface, title_rect)

        for idx, option in enumerate(self._options):
            is_selected = idx == self._selection_index
            color = COLORS.accent if is_selected else COLORS.text
            option_surface = self._menu_font.render(option, True, color)
            option_rect = option_surface.get_rect(center=(WINDOW.width // 2, WINDOW.height // 2 + idx * 48))
            self.screen.blit(option_surface, option_rect)

        instructions = "You wake underwater. Mash SPACE to stay alive."
        info_surface = self._info_font.render(instructions, True, COLORS.text)
        info_rect = info_surface.get_rect(center=(WINDOW.width // 2, WINDOW.height * 0.8))
        self.screen.blit(info_surface, info_rect)

