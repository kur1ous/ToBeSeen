"""Finale scene from the drowning man's perspective."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from ..entities import BubbleEmitter, Player, WaterSurface, WaveSettings
from ..settings import COLORS, WINDOW
from .base import Scene, SceneDependencies, SceneTransition


class GameplayFinaleScene(Scene):
    def __init__(self, deps: SceneDependencies) -> None:
        super().__init__(deps)
        self._player: Optional[Player] = None
        self._water: Optional[WaterSurface] = None
        self._bubbles: Optional[BubbleEmitter] = None
        self._hud_font: Optional[pygame.font.Font] = None
        self._story_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None
        self._story_beats: list[tuple[float, str]] = [
            (0.6, "Still beneath the surface."),
            (5.0, "A shape stands on the shore."),
            (10.5, "They only watch."),
            (16.0, "Strength drains faster than breath."),
        ]
        self._story_index: int = -1
        self._story_text: str = ""
        self._story_alpha: float = 0.0
        self._story_age: float = 0.0
        self._story_hold: float = 5.0
        self._elapsed: float = 0.0
        self._fade_alpha: int = 255
        self._fade_duration: float = 2.6
        self._fade_elapsed: float = 0.0
        self._outro_active: bool = False
        self._outro_elapsed: float = 0.0
        self._outro_duration: float = 4.2
        self._outro_alpha: int = 0
        self._observer_pos = pygame.Vector2(WINDOW.width * 0.82, WINDOW.height * 0.32)
        self._observer_pulse: float = 0.0
        self._bars_height: int = 76
        self._exhausted_time: float = 0.0
        self._drowning_tint: float = 0.0
        self._struggle_flash: float = 0.0

    def on_enter(self) -> None:
        waterline = WINDOW.height * 0.52
        wave = WaveSettings(amplitude=24.0, wavelength=190.0, speed=1.08, vertical_offset=-4.0)
        self._water = WaterSurface(waterline, wave)
        spawn = pygame.Vector2(WINDOW.width * 0.5 - 28, WINDOW.height * 0.78)
        self._player = Player(
            spawn,
            stamina_recovery_rate=0.0,
            exhaustion_drain_rate=8.8,
            max_stamina=90.0,
            buoyancy_impulse=-450.0,
            terminal_velocity=280.0,
        )
        self._player.apply_buoyancy()
        self._bubbles = BubbleEmitter()
        self._hud_font = pygame.font.SysFont("consolas", 22)
        self._story_font = pygame.font.SysFont("georgia", 30)
        self._info_font = pygame.font.SysFont("consolas", 20)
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
        self._observer_pulse = 0.0
        self._exhausted_time = 0.0
        self._drowning_tint = 0.0
        self._struggle_flash = 0.0

    def handle_event(self, event: pygame.event.Event) -> Optional[SceneTransition]:
        if event.type == pygame.QUIT:
            return SceneTransition.quit()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                return SceneTransition.switch("menu")
            if event.key == pygame.K_SPACE and self._player and not self._outro_active:
                struggled = self._player.apply_buoyancy()
                splash_strength = 0.25
                if struggled:
                    splash_strength = 0.5 + (1.0 - self._player.stamina_ratio) * 0.6
                    self._struggle_flash = 0.18
                else:
                    self._struggle_flash = 0.32
                if self._water:
                    self._water.splash(splash_strength)
                if self._bubbles:
                    origin = pygame.Vector2(self._player.rect.centerx, self._player.rect.bottom)
                    self._bubbles.emit(origin, 0.6 + (1.0 - self._player.stamina_ratio) * 1.1)
        return None

    def update(self, dt: float) -> Optional[SceneTransition]:
        if self._water:
            self._water.update(dt)
        if self._bubbles:
            self._bubbles.update(dt)
        if self._player:
            self._player.update(dt)
        self._elapsed += dt
        self._observer_pulse += dt

        if self._fade_alpha > 0:
            self._fade_elapsed += dt
            progress = min(1.0, self._fade_elapsed / self._fade_duration)
            self._fade_alpha = int(255 * (1.0 - progress))

        self._advance_story(dt)
        self._update_player_state(dt)

        if self._outro_active:
            self._outro_elapsed += dt
            progress = min(1.0, self._outro_elapsed / self._outro_duration)
            self._outro_alpha = int(255 * progress)
            if progress >= 1.0:
                return SceneTransition.switch("observer_bench")
        return None

    def draw(self) -> None:
        self.screen.fill((6, 8, 22))
        if self._water:
            self._water.draw(self.screen)
        if self._bubbles:
            self._bubbles.draw(self.screen)
        if self._player:
            self._player.draw(self.screen)
        self._draw_observer()
        self._draw_overlays()
        self._draw_cinematic_bars()
        self._draw_story()
        self._draw_hud()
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

    def _update_player_state(self, dt: float) -> None:
        if not self._player:
            return
        if self._water:
            self._player.clamp_to_surface(self._water.top_y)
            submerged = self._player.rect.bottom > self._water.top_y
        else:
            submerged = True
        self._player.tick_stamina(dt, True)
        self._struggle_flash = max(self._struggle_flash - dt, 0.0)
        if submerged:
            self._drowning_tint = min(1.0, self._drowning_tint + dt * 0.45)
        else:
            self._drowning_tint = max(0.0, self._drowning_tint - dt * 0.2)
        if self._player.is_exhausted:
            self._exhausted_time += dt
            if not self._outro_active and self._exhausted_time > 2.4:
                self._start_outro()
        else:
            self._exhausted_time = max(self._exhausted_time - dt * 0.5, 0.0)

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

    def _draw_cinematic_bars(self) -> None:
        top = pygame.Rect(0, 0, WINDOW.width, self._bars_height)
        bottom = pygame.Rect(0, WINDOW.height - self._bars_height, WINDOW.width, self._bars_height)
        pygame.draw.rect(self.screen, (0, 0, 0), top)
        pygame.draw.rect(self.screen, (0, 0, 0), bottom)

    def _draw_story(self) -> None:
        if not self._story_font or self._story_alpha <= 0 or not self._story_text:
            return
        story_surface = self._story_font.render(self._story_text, True, COLORS.text)
        story_surface.set_alpha(int(self._story_alpha))
        story_rect = story_surface.get_rect(center=(WINDOW.width // 2, int(self._bars_height * 0.65)))
        self.screen.blit(story_surface, story_rect)

    def _draw_hud(self) -> None:
        if not self._hud_font or not self._player:
            return
        info_surface = self._hud_font.render("SPACE - Flail | ESC - Menu", True, COLORS.text)
        info_surface.set_alpha(210)
        self.screen.blit(info_surface, (20, 18))
        warning_surface = self._info_font.render("Stamina cannot recover.", True, COLORS.primary)
        warning_surface.set_alpha(200)
        self.screen.blit(warning_surface, (20, 48))
        bar_rect = pygame.Rect(20, WINDOW.height - 60, 240, 20)
        pygame.draw.rect(self.screen, (18, 32, 52), bar_rect, border_radius=8)
        inner = bar_rect.inflate(-4, -4)
        stamina_ratio = self._player.stamina_ratio
        if stamina_ratio > 0:
            fill_width = max(0, int(inner.width * stamina_ratio))
            fill_rect = pygame.Rect(inner.left, inner.top, fill_width, inner.height)
            pygame.draw.rect(self.screen, COLORS.primary, fill_rect, border_radius=6)
        pygame.draw.rect(self.screen, COLORS.text, bar_rect, width=2, border_radius=8)
        if self._player.is_exhausted:
            exhausted_surface = self._hud_font.render("Arms numb. Lungs burning.", True, COLORS.primary)
            exhausted_surface.set_alpha(220)
            self.screen.blit(exhausted_surface, (20, WINDOW.height - 96))

    def _draw_observer(self) -> None:
        if not self._water:
            return
        horizon_y = self._water.top_y - 34
        pulse = (math.sin(self._observer_pulse * 2.1) + 1.0) * 0.5
        shimmer_alpha = int(90 + 80 * pulse)
        glow_radius = 20 + int(6 * pulse)
        glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            glow_surface,
            (COLORS.primary[0], COLORS.primary[1], COLORS.primary[2], shimmer_alpha),
            (glow_radius, glow_radius),
            glow_radius,
        )
        self.screen.blit(glow_surface, (self._observer_pos.x - glow_radius, horizon_y - glow_radius))
        body_rect = pygame.Rect(0, 0, 14, 34)
        body_rect.midbottom = (int(self._observer_pos.x), int(horizon_y + 6))
        pygame.draw.rect(self.screen, COLORS.primary, body_rect, border_radius=4)
        head_radius = 7
        pygame.draw.circle(
            self.screen,
            COLORS.accent,
            (body_rect.centerx, body_rect.top - head_radius + 2),
            head_radius,
        )

    def _draw_overlays(self) -> None:
        if self._drowning_tint <= 0.0 and self._struggle_flash <= 0.0:
            return
        overlay = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
        if self._drowning_tint > 0:
            tint_alpha = int(160 * self._drowning_tint)
            overlay.fill((20, 44, 96, tint_alpha))
        if self._struggle_flash > 0:
            flash_alpha = int(180 * (self._struggle_flash / 0.32))
            flash_surface = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
            flash_surface.fill((200, 60, 60, max(0, min(flash_alpha, 160))))
            overlay.blit(flash_surface, (0, 0), special_flags=pygame.BLEND_ADD)
        self.screen.blit(overlay, (0, 0))

    def _start_outro(self) -> None:
        self._outro_active = True
        self._outro_elapsed = 0.0
        self._outro_alpha = 0
        if self._bubbles:
            self._bubbles.emit(pygame.Vector2(WINDOW.width * 0.5, WINDOW.height + 40), 0.0)
