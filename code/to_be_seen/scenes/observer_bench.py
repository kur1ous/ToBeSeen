"""Observer bench epilogue scene."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..settings import COLORS, WINDOW
from .base import Scene, SceneDependencies, SceneTransition


class ObserverBenchScene(Scene):
    def __init__(self, deps: SceneDependencies) -> None:
        super().__init__(deps)
        self._sky_surface = pygame.Surface((WINDOW.width, WINDOW.height))
        self._create_sky_gradient()
        self._story_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None
        self._story_beats: list[tuple[float, str]] = [
            (0.8, "What a beautiful day."),
            (5.2, "The air feels perfect when the sun is out."),
            (10.4, "Hard to imagine anything troubling happening here."),
        ]
        self._story_index: int = -1
        self._story_text: str = ""
        self._story_alpha: float = 0.0
        self._story_age: float = 0.0
        self._story_hold: float = 5.0
        self._elapsed: float = 0.0
        self._fade_alpha: int = 255
        self._fade_duration: float = 2.0
        self._fade_elapsed: float = 0.0
        self._outro_active: bool = False
        self._outro_elapsed: float = 0.0
        self._outro_duration: float = 3.2
        self._outro_alpha: int = 0
        self._bars_height: int = 70
        self._bench_bounce: float = 0.0

    def on_enter(self) -> None:
        self._story_font = pygame.font.SysFont("georgia", 30)
        self._info_font = pygame.font.SysFont("consolas", 18)
        self._story_index = -1
        self._story_text = ""
        self._story_alpha = 0.0
        self._story_age = 0.0
        self._elapsed = 0.0
        self._fade_alpha = 255
        self._fade_elapsed = 0.0
        self._outro_active = False
        self._outro_elapsed = 0.0
        self._outro_alpha = 0
        self._bench_bounce = 0.0

    def handle_event(self, event: pygame.event.Event) -> Optional[SceneTransition]:
        if event.type == pygame.QUIT:
            return SceneTransition.quit()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                return SceneTransition.switch("menu")
            if event.key in (pygame.K_SPACE, pygame.K_RETURN) and not self._outro_active:
                self._story_age = max(self._story_age, self._story_hold)
        return None

    def update(self, dt: float) -> Optional[SceneTransition]:
        self._elapsed += dt
        self._bench_bounce += dt
        if self._fade_alpha > 0:
            self._fade_elapsed += dt
            progress = min(1.0, self._fade_elapsed / self._fade_duration)
            self._fade_alpha = int(255 * (1.0 - progress))

        self._advance_story(dt)

        if (
            not self._outro_active
            and self._story_index == len(self._story_beats) - 1
            and self._story_alpha <= 1.0
            and self._story_age > self._story_hold
        ):
            self._start_outro()

        if self._outro_active:
            self._outro_elapsed += dt
            progress = min(1.0, self._outro_elapsed / self._outro_duration)
            self._outro_alpha = int(255 * progress)
            if progress >= 1.0:
                return SceneTransition.switch("menu")
        return None

    def draw(self) -> None:
        self.screen.blit(self._sky_surface, (0, 0))
        self._draw_horizon()
        self._draw_bench_scene()
        self._draw_cinematic_bars()
        self._draw_story()
        self._draw_info()
        if self._fade_alpha > 0:
            fade_overlay = pygame.Surface((WINDOW.width, WINDOW.height))
            fade_overlay.set_alpha(self._fade_alpha)
            fade_overlay.fill((0, 0, 0))
            self.screen.blit(fade_overlay, (0, 0))
        if self._outro_alpha > 0:
            outro_overlay = pygame.Surface((WINDOW.width, WINDOW.height))
            outro_overlay.set_alpha(self._outro_alpha)
            outro_overlay.fill((0, 0, 0))
            self.screen.blit(outro_overlay, (0, 0))

    def _advance_story(self, dt: float) -> None:
        if self._story_index + 1 < len(self._story_beats):
            next_time, text = self._story_beats[self._story_index + 1]
            if self._elapsed >= next_time:
                self._story_index += 1
                self._story_text = text
                self._story_alpha = 255
                self._story_age = 0.0

        if not self._story_text:
            return

        self._story_age += dt
        if self._story_age > self._story_hold:
            self._story_alpha = max(self._story_alpha - dt * 120, 0.0)

    def _draw_story(self) -> None:
        if not self._story_font or self._story_alpha <= 0 or not self._story_text:
            return
        story_surface = self._story_font.render(self._story_text, True, COLORS.text)
        story_surface.set_alpha(int(self._story_alpha))
        story_rect = story_surface.get_rect(center=(WINDOW.width // 2, int(self._bars_height * 0.6)))
        self.screen.blit(story_surface, story_rect)

    def _draw_info(self) -> None:
        if not self._info_font or self._outro_active:
            return
        info_surface = self._info_font.render("SPACE - Advance | ESC - Menu", True, COLORS.text)
        info_surface.set_alpha(180)
        info_rect = info_surface.get_rect(center=(WINDOW.width // 2, WINDOW.height - int(self._bars_height * 0.4)))
        self.screen.blit(info_surface, info_rect)

    def _draw_cinematic_bars(self) -> None:
        top = pygame.Rect(0, 0, WINDOW.width, self._bars_height)
        bottom = pygame.Rect(0, WINDOW.height - self._bars_height, WINDOW.width, self._bars_height)
        pygame.draw.rect(self.screen, (0, 0, 0), top)
        pygame.draw.rect(self.screen, (0, 0, 0), bottom)

    def _draw_horizon(self) -> None:
        horizon_y = int(WINDOW.height * 0.55)
        water_rect = pygame.Rect(0, horizon_y, WINDOW.width, WINDOW.height - horizon_y)
        pygame.draw.rect(self.screen, (38, 108, 173), water_rect)
        shine_color = (80, 150, 220)
        for i in range(12):
            alpha = max(0, 120 - i * 9)
            width = WINDOW.width
            y = horizon_y + i * 8
            pygame.draw.line(self.screen, (*shine_color, alpha), (0, y), (width, y))

    def _draw_bench_scene(self) -> None:
        ground_y = int(WINDOW.height * 0.75)
        pygame.draw.rect(self.screen, (68, 138, 92), (0, ground_y, WINDOW.width, WINDOW.height - ground_y))
        path_rect = pygame.Rect(0, ground_y, WINDOW.width, 46)
        pygame.draw.rect(self.screen, (180, 164, 132), path_rect)

        observer_x = WINDOW.width * 0.3
        observer_y = ground_y - 24
        pulse = (math.sin(self._bench_bounce * 2.3) + 1.0) * 0.5
        pygame.draw.circle(
            self.screen,
            (COLORS.accent[0], COLORS.accent[1], COLORS.accent[2]),
            (int(observer_x), int(observer_y - 26 - pulse * 2)),
            10,
        )
        body_rect = pygame.Rect(0, 0, 24, 38)
        body_rect.midtop = (int(observer_x), int(observer_y - 18))
        pygame.draw.rect(self.screen, COLORS.primary, body_rect, border_radius=6)

        bench_width = 200
        bench_height = 12
        bench_x = observer_x - bench_width * 0.2
        bench_y = observer_y
        seat_rect = pygame.Rect(int(bench_x), int(bench_y), bench_width, bench_height)
        back_rect = seat_rect.move(0, -22)
        pygame.draw.rect(self.screen, (110, 72, 32), seat_rect)
        pygame.draw.rect(self.screen, (100, 60, 30), back_rect)
        leg_color = (90, 52, 24)
        for offset in (0.05, 0.5, 0.95):
            leg_x = seat_rect.left + int(bench_width * offset)
            pygame.draw.rect(self.screen, leg_color, (leg_x, bench_y + bench_height, 6, 22))

        distant_observer = pygame.Rect(0, 0, 14, 32)
        distant_observer.midbottom = (int(WINDOW.width * 0.82), int(WINDOW.height * 0.6))
        pygame.draw.rect(self.screen, (210, 210, 210), distant_observer, border_radius=4)
        pygame.draw.circle(
            self.screen,
            (230, 230, 230),
            (distant_observer.centerx, distant_observer.top - 6),
            6,
        )

    def _start_outro(self) -> None:
        self._outro_active = True
        self._outro_elapsed = 0.0
        self._outro_alpha = 0

    def _create_sky_gradient(self) -> None:
        for y in range(WINDOW.height):
            t = y / WINDOW.height
            r = int(40 + 120 * t)
            g = int(90 + 90 * t)
            b = int(170 + 60 * t)
            pygame.draw.line(self._sky_surface, (r, g, b), (0, y), (WINDOW.width, y))
