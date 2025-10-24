"""Gameplay scene implementation."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pygame

from ..entities import BubbleEmitter, Player, WaterSurface
from ..settings import COLORS, WINDOW
from .base import Scene, SceneDependencies, SceneTransition

MUSIC_PATH = Path(__file__).resolve().parents[3] / "audio" / "Spaces_In_Between.mp3"


class GameplayScene(Scene):
    def __init__(self, deps: SceneDependencies) -> None:
        super().__init__(deps)
        self._player: Optional[Player] = None
        self._hud_font: Optional[pygame.font.Font] = None
        self._story_font: Optional[pygame.font.Font] = None
        self._water: Optional[WaterSurface] = None
        self._bubbles: Optional[BubbleEmitter] = None
        self._time_submerged: float = 0.0
        self._elapsed_time: float = 0.0
        self._story_beats: list[tuple[float, str]] = []
        self._story_index: int = -1
        self._story_text: str = ""
        self._story_alpha: float = 0.0
        self._story_age: float = 0.0
        self._space_failed_flash: float = 0.0
        self._struggle_cooldown: float = 0.0
        self._transitioning: bool = False
        self._fade_alpha: int = 0
        self._fade_duration: float = 3.0
        self._fade_elapsed: float = 0.0
        self._music_playing: bool = False

    def on_enter(self) -> None:
        waterline = WINDOW.height * 0.45
        spawn_position = pygame.Vector2(WINDOW.width / 2 - 24, WINDOW.height * 0.75)
        self._player = Player(spawn_position)
        self._player.apply_buoyancy()  # initial desperate kick upward
        self._water = WaterSurface(waterline)
        self._bubbles = BubbleEmitter()
        self._hud_font = pygame.font.SysFont("consolas", 22)
        self._story_font = pygame.font.SysFont("georgia", 26)
        self._time_submerged = 0.0
        self._elapsed_time = 0.0
        self._story_beats = [
            (0.5, "Cold water claws at your chest."),
            (6.0, "The surface is a blurred halo above you."),
            (12.0, "Every kick drains another memory."),
            (15.0, "Your lungs burn, but you can't stop now."), 
            (18.0, "Help is no where to be seen."),
            (24.0, "Darkness creeps at the edges of your vision."),
            (30.0, "You can't give up. Not yet."),
            
        ]
        self._story_index = -1
        self._story_text = ""
        self._story_alpha = 0.0
        self._story_age = 0.0
        self._space_failed_flash = 0.0
        self._struggle_cooldown = 0.0
        self._transitioning = False
        self._fade_alpha = 0
        self._fade_elapsed = 0.0
        self._start_music()

    def handle_event(self, event: pygame.event.Event) -> Optional[SceneTransition]:
        if event.type == pygame.QUIT:
            return SceneTransition.quit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._start_music_fadeout()
                return SceneTransition.switch("menu")
            if event.key == pygame.K_SPACE and self._player:
                if self._struggle_cooldown <= 0.0:
                    if self._player.apply_buoyancy():
                        self._struggle_cooldown = 0.33
                        self._space_failed_flash = 0.0
                        if self._water:
                            strength = 0.5 + (1.0 - self._player.stamina_ratio) * 0.6
                            self._water.splash(strength)
                        if self._bubbles:
                            origin = pygame.Vector2(self._player.rect.centerx, self._player.rect.bottom)
                            intensity = 0.5 + (1.0 - self._player.stamina_ratio) * 1.2
                            self._bubbles.emit(origin, intensity)
                    else:
                        self._space_failed_flash = 0.25
                        if self._water:
                            self._water.splash(0.2)
                else:
                    self._space_failed_flash = 0.12
                    if self._water:
                        self._water.splash(0.1)
        return None

    def update(self, dt: float) -> Optional[SceneTransition]:
        if not self._player:
            return None
        self._elapsed_time += dt
        self._advance_story(dt)

        self._struggle_cooldown = max(self._struggle_cooldown - dt, 0.0)
        self._space_failed_flash = max(self._space_failed_flash - dt, 0.0)

        self._player.update(dt)
        if self._water:
            self._player.clamp_to_surface(self._water.top_y)

        if not self._transitioning:
            pressed = pygame.key.get_pressed()
            self._player.tick_stamina(dt, bool(pressed[pygame.K_SPACE]))
        else:
            self._player.tick_stamina(dt, False)
        if self._water:
            self._water.update(dt)
            if self._player.position.y + self._player.size[1] > self._water.top_y:
                self._time_submerged += dt
            else:
                self._time_submerged = max(self._time_submerged - dt * 0.5, 0.0)
        if self._bubbles:
            self._bubbles.update(dt)

        if not self._transitioning and self._story_index == len(self._story_beats) - 1:
            if self._story_alpha <= 1.0 and self._story_age > 2.5:
                self._begin_transition()

        if self._transitioning:
            self._fade_elapsed += dt
            progress = min(1.0, self._fade_elapsed / self._fade_duration)
            self._fade_alpha = int(255 * progress)
            if progress >= 1.0:
                return SceneTransition.switch("observation")
        return None

    def on_exit(self) -> None:
        self._start_music_fadeout()

    def draw(self) -> None:
        self.screen.fill(COLORS.background)
        if self._water:
            self._water.draw(self.screen)
        if self._bubbles:
            self._bubbles.draw(self.screen)
        if not self._player or not self._hud_font:
            return
        self._player.draw(self.screen)
        self._draw_warnings()
        self._draw_story()
        self._draw_hud()
        if self._transitioning and self._fade_alpha > 0:
            overlay = pygame.Surface((WINDOW.width, WINDOW.height))
            overlay.set_alpha(self._fade_alpha)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

    def _draw_hud(self) -> None:
        if not self._hud_font or not self._player:
            return
        info = "SPACE - Struggle | ESC - Menu"
        hud_surface = self._hud_font.render(info, True, COLORS.text)
        self.screen.blit(hud_surface, (16, 16))

        bar_rect = pygame.Rect(16, WINDOW.height - 48, 240, 20)
        pygame.draw.rect(self.screen, (15, 36, 58), bar_rect, border_radius=8)
        inner = bar_rect.inflate(-4, -4)
        stamina_ratio = self._player.stamina_ratio
        if stamina_ratio > 0:
            fill_width = max(0, int(inner.width * stamina_ratio))
            fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)
            pygame.draw.rect(self.screen, COLORS.primary, fill_rect, border_radius=6)
        pygame.draw.rect(self.screen, COLORS.text, bar_rect, width=2, border_radius=8)

        label = self._hud_font.render("Stamina", True, COLORS.text)
        self.screen.blit(label, (bar_rect.left, bar_rect.top - 24))

        if self._player.is_exhausted:
            warning = self._hud_font.render("Limbs numb... there's barely any strength left.", True, COLORS.primary)
            self.screen.blit(warning, (bar_rect.left, bar_rect.bottom + 8))

    def _draw_story(self) -> None:
        if not self._story_font or self._story_alpha <= 0 or not self._story_text:
            return
        story_surface = self._story_font.render(self._story_text, True, COLORS.text)
        story_surface.set_alpha(int(self._story_alpha))
        story_rect = story_surface.get_rect(center=(WINDOW.width // 2, int(WINDOW.height * 0.18)))
        self.screen.blit(story_surface, story_rect)

    def _draw_warnings(self) -> None:
        overlay = None
        if self._time_submerged > 0.5:
            drowning = min(self._time_submerged / 5.0, 1.0)
            if self._player:
                drowning *= 0.7 + 0.6 * self._player.flail_intensity
            overlay = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
            tint_strength = int(140 * drowning)
            overlay.fill((15, 40, 80, tint_strength))

        if self._space_failed_flash > 0.0:
            if overlay is None:
                overlay = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 0))
            flash_alpha = int(180 * (self._space_failed_flash / 0.25))
            flash = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
            flash.fill((180, 40, 40, max(0, min(flash_alpha, 200))))
            overlay.blit(flash, (0, 0))

        if overlay is not None:
            self.screen.blit(overlay, (0, 0))

    def _advance_story(self, dt: float) -> None:
        if self._story_index + 1 < len(self._story_beats):
            next_time, text = self._story_beats[self._story_index + 1]
            if self._elapsed_time >= next_time:
                self._story_index += 1
                self._story_text = text
                self._story_alpha = 255
                self._story_age = 0.0

        if not self._story_text:
            return

        self._story_age += dt
        if self._story_age > 4.5:
            self._story_alpha = max(self._story_alpha - dt * 120, 0.0)

    def _start_music(self) -> None:
        if self._music_playing:
            return
        if not MUSIC_PATH.exists():
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error:
            return
        try:
            pygame.mixer.music.load(str(MUSIC_PATH))
            pygame.mixer.music.set_volume(0.6)
            pygame.mixer.music.play(-1, fade_ms=4000)
            self._music_playing = True
        except pygame.error:
            self._music_playing = False

    def _start_music_fadeout(self) -> None:
        if not self._music_playing:
            return
        try:
            pygame.mixer.music.fadeout(int(self._fade_duration * 1000))
        except pygame.error:
            pygame.mixer.music.stop()
        self._music_playing = False

    def _begin_transition(self) -> None:
        if self._transitioning:
            return
        self._transitioning = True
        self._fade_elapsed = 0.0
        self._start_music_fadeout()

