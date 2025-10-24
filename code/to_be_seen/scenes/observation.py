"""Observation scene: witness the drowning from afar."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import pygame

from ..entities import WaterSurface
from ..settings import COLORS, WINDOW
from .base import Scene, SceneDependencies, SceneTransition


@dataclass
class ChoiceOption:
    key: str
    label: str
    lines: list[str]
    position: pygame.Vector2
    radius: float = 48.0
    transition: Optional[str] = None
    repeatable: bool = False
    locks_movement: bool = True
    line_hold: float = 4.0
    active: bool = True


class ObservationScene(Scene):
    def __init__(self, deps: SceneDependencies) -> None:
        super().__init__(deps)
        self._circle_pos = pygame.Vector2(WINDOW.width * 0.25, WINDOW.height * 0.7)
        self._velocity = pygame.Vector2(0, 0)
        self._acceleration = 520.0
        self._damping = 5.2
        self._speed_cap = 260.0
        self._circle_radius = 28
        self._water: Optional[WaterSurface] = None
        self._fade_alpha = 255
        self._fade_duration = 2.5
        self._fade_elapsed = 0.0
        self._bars_height = 80
        self._narration_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None
        self._distant_pulse = 0.0
        self._narration_beats: list[tuple[float, str]] = [
            (0.6, "Far from shore, you watch helplessly."),
            (6.0, "The waves carry their cries farther away."),
            (12.0, "Witnessing becomes its own torment."),
            (18.0, "You can only hope they find peace."),
        ]
        self._narration_index: int = -1
        self._narration_text: str = ""
        self._narration_alpha: float = 0.0
        self._narration_age: float = 0.0
        self._elapsed_time: float = 0.0
        self._option_font: Optional[pygame.font.Font] = None
        self._prompt_font: Optional[pygame.font.Font] = None
        self._choice_font: Optional[pygame.font.Font] = None
        self._options_enabled: bool = False
        self._options: list[ChoiceOption] = []
        self._active_option: Optional[ChoiceOption] = None
        self._choice_lines: list[str] = []
        self._choice_index: int = -1
        self._choice_alpha: float = 0.0
        self._choice_age: float = 0.0
        self._choice_hold: float = 4.0
        self._movement_locked: bool = False
        self._pending_transition: Optional[str] = None
        self._outro_active: bool = False
        self._outro_elapsed: float = 0.0
        self._outro_duration: float = 3.2
        self._outro_alpha: int = 0
        self._choice_prompt_time: float = 0.0
        self._choice_static_text: Optional[str] = None
        self._choice_static_alpha: float = 0.0
        self._choice_static_timer: float = 0.0
        self._choice_static_delay: float = 0.0
        self._choice_static_fade_speed: float = 0.0
        self._options_unlocked: bool = False
        self._ignore_option_key = "ignore"
        self._call_option_key = "call"
        self._observe_option_key = "observe"

    def on_enter(self) -> None:
        waterline = WINDOW.height * 0.45
        self._water = WaterSurface(waterline)
        self._fade_alpha = 255
        self._fade_elapsed = 0.0
        self._circle_pos.update(WINDOW.width * 0.22, WINDOW.height * 0.7)
        self._velocity.update(0, 0)
        self._narration_font = pygame.font.SysFont("georgia", 30)
        self._info_font = pygame.font.SysFont("consolas", 20)
        self._option_font = pygame.font.SysFont("georgia", 24)
        self._prompt_font = pygame.font.SysFont("consolas", 18)
        self._choice_font = pygame.font.SysFont("georgia", 34)
        self._distant_pulse = 0.0
        self._narration_index = -1
        self._narration_text = ""
        self._narration_alpha = 0.0
        self._narration_age = 0.0
        self._elapsed_time = 0.0
        self._options_enabled = False
        self._options = self._create_options()
        self._active_option = None
        self._choice_lines = []
        self._choice_index = -1
        self._choice_alpha = 0.0
        self._choice_age = 0.0
        self._choice_hold = 4.0
        self._movement_locked = False
        self._pending_transition = None
        self._outro_active = False
        self._outro_elapsed = 0.0
        self._outro_alpha = 0
        self._choice_prompt_time = 0.0
        self._choice_static_text = None
        self._choice_static_alpha = 0.0
        self._choice_static_timer = 0.0
        self._choice_static_delay = 0.0
        self._choice_static_fade_speed = 0.0
        self._options_unlocked = False

    def handle_event(self, event: pygame.event.Event) -> Optional[SceneTransition]:
        if event.type == pygame.QUIT:
            return SceneTransition.quit()
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_q):
            return SceneTransition.switch("menu")
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
            if self._active_option is not None:
                if self._choice_alpha >= 240:
                    self._choice_age = max(self._choice_age, self._choice_hold + 1.0)
            elif self._options_enabled and not self._outro_active:
                option = self._find_option_near_player()
                if option:
                    self._activate_option(option)
        return None

    def _create_options(self) -> list[ChoiceOption]:
        y = WINDOW.height * 0.62
        return [
            ChoiceOption(
                key=self._call_option_key,
                label="Call For Help",
                lines=[
                    "You call for help.",
                    "No one arrives on time.",
                ],
                position=pygame.Vector2(WINDOW.width * 0.32, y),
                line_hold=4.5,
            ),
            ChoiceOption(
                key=self._observe_option_key,
                label="Observe",
                lines=[
                    "You observe him.",
                    "He observes you back.",
                    "You both share a moment of understanding.",
                    "You both see each other."
                ],
                position=pygame.Vector2(WINDOW.width * 0.68, y),
                transition="gameplay_finale",
                line_hold=3.2,
            ),
        ]

    def _find_option_near_player(self) -> Optional[ChoiceOption]:
        if not self._options_enabled:
            return None
        for option in self._options:
            if not option.active:
                continue
            if self._circle_pos.distance_to(option.position) <= option.radius:
                return option
        return None

    def _activate_option(self, option: ChoiceOption) -> None:
        self._active_option = option
        self._choice_lines = list(option.lines)
        self._choice_index = 0
        self._choice_age = 0.0
        self._choice_alpha = 0.0
        self._choice_hold = option.line_hold
        self._movement_locked = option.locks_movement or False
        self._options_enabled = False
        self._pending_transition = option.transition
        self._choice_static_text = None
        self._choice_static_alpha = 0.0
        self._choice_static_timer = 0.0
        self._choice_static_delay = 0.0
        self._choice_static_fade_speed = 0.0
        if self._movement_locked:
            self._velocity.update(0, 0)

    def update(self, dt: float) -> Optional[SceneTransition]:
        if self._water:
            self._water.update(dt)

        pressed = pygame.key.get_pressed()
        direction = pygame.Vector2(0, 0)
        if not self._movement_locked:
            if pressed[pygame.K_a] or pressed[pygame.K_LEFT]:
                direction.x -= 1
            if pressed[pygame.K_d] or pressed[pygame.K_RIGHT]:
                direction.x += 1
            if pressed[pygame.K_w] or pressed[pygame.K_UP]:
                direction.y -= 1
            if pressed[pygame.K_s] or pressed[pygame.K_DOWN]:
                direction.y += 1

        damping = max(0.0, 1.0 - self._damping * dt)
        if direction.length_squared() > 0 and not self._movement_locked:
            direction = direction.normalize()
            self._velocity += direction * self._acceleration * dt
        else:
            self._velocity *= damping

        if self._movement_locked:
            self._velocity *= damping

        if self._velocity.length() > self._speed_cap:
            self._velocity.scale_to_length(self._speed_cap)

        self._circle_pos += self._velocity * dt
        bounds = pygame.Rect(0, 0, WINDOW.width, WINDOW.height)
        self._circle_pos.x = max(self._circle_radius + 20, min(bounds.width - self._circle_radius - 20, self._circle_pos.x))
        self._circle_pos.y = max(self._circle_radius + self._bars_height, min(bounds.height - self._circle_radius - self._bars_height, self._circle_pos.y))

        self._fade_elapsed += dt
        if self._fade_alpha > 0:
            progress = min(1.0, self._fade_elapsed / self._fade_duration)
            self._fade_alpha = int(255 * (1.0 - progress))

        self._distant_pulse += dt
        self._elapsed_time += dt
        self._advance_narration(dt)

        if not self._options_unlocked and self._narration_index >= len(self._narration_beats) - 1:
            self._options_unlocked = True
            self._options_enabled = any(option.active for option in self._options)

        if self._options_enabled and not self._active_option:
            self._choice_prompt_time += dt
        else:
            self._choice_prompt_time = 0.0

        finished_option = self._advance_choice(dt)
        self._update_static_text(dt)

        if finished_option:
            self._finalize_choice(finished_option)

        if self._outro_active:
            self._outro_elapsed += dt
            progress = min(1.0, self._outro_elapsed / self._outro_duration)
            self._outro_alpha = int(255 * progress)
            if progress >= 1.0 and self._pending_transition:
                return SceneTransition.switch(self._pending_transition)

        return None

    def draw(self) -> None:
        self.screen.fill((12, 12, 20))
        if self._water:
            self._water.draw(self.screen)
        self._draw_horizon_glow()
        self._draw_distant_scene()
        self._draw_player_circle()
        self._draw_options()
        self._draw_cinematic_bars()
        self._draw_text()
        self._draw_choice_text()
        if self._fade_alpha > 0:
            overlay = pygame.Surface((WINDOW.width, WINDOW.height))
            overlay.set_alpha(self._fade_alpha)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
        if self._outro_alpha > 0:
            outro_overlay = pygame.Surface((WINDOW.width, WINDOW.height))
            outro_overlay.set_alpha(self._outro_alpha)
            outro_overlay.fill((0, 0, 0))
            self.screen.blit(outro_overlay, (0, 0))

    def _draw_horizon_glow(self) -> None:
        gradient = pygame.Surface((WINDOW.width, WINDOW.height), pygame.SRCALPHA)
        for y in range(0, WINDOW.height, 2):
            alpha = max(0, 120 - int(abs(y - WINDOW.height * 0.5)))
            color = (*COLORS.water_light, max(0, min(alpha, 120)))
            pygame.draw.line(gradient, color, (0, y), (WINDOW.width, y))
        self.screen.blit(gradient, (0, 0), special_flags=pygame.BLEND_ADD)

    def _draw_distant_scene(self) -> None:
        if not self._water:
            return
        horizon_y = self._water.top_y - 36
        pulse = (math.sin(self._distant_pulse * 2.0) + 1) * 0.5
        brightness = int(120 + 80 * pulse)
        drowning_color = (brightness, 100, 120)
        body_rect = pygame.Rect(0, 0, 18, 18)
        body_rect.center = (WINDOW.width * 0.76, horizon_y)
        pygame.draw.rect(self.screen, drowning_color, body_rect, border_radius=4)
        ripple_color = (*COLORS.water_light, 140)
        for ring in range(3):
            radius = 12 + ring * 8 + pulse * 4
            pygame.draw.circle(self.screen, ripple_color, body_rect.center, int(radius), width=2)

    def _draw_player_circle(self) -> None:
        shadow_size = self._circle_radius * 2 + 12
        shadow_surface = pygame.Surface((shadow_size, shadow_size), pygame.SRCALPHA)
        pygame.draw.circle(
            shadow_surface,
            (0, 0, 0, 100),
            (shadow_size // 2, shadow_size // 2),
            self._circle_radius,
        )
        shadow_pos = self._circle_pos + pygame.Vector2(0, 10)
        self.screen.blit(shadow_surface, (shadow_pos.x - shadow_size // 2, shadow_pos.y - shadow_size // 2))
        pygame.draw.circle(
            self.screen,
            COLORS.primary,
            (int(self._circle_pos.x), int(self._circle_pos.y)),
            self._circle_radius,
            width=4,
        )
        pygame.draw.circle(
            self.screen,
            COLORS.accent,
            (int(self._circle_pos.x), int(self._circle_pos.y)),
            self._circle_radius - 6,
        )

    def _draw_cinematic_bars(self) -> None:
        top = pygame.Rect(0, 0, WINDOW.width, self._bars_height)
        bottom = pygame.Rect(0, WINDOW.height - self._bars_height, WINDOW.width, self._bars_height)
        pygame.draw.rect(self.screen, (0, 0, 0), top)
        pygame.draw.rect(self.screen, (0, 0, 0), bottom)

    def _draw_text(self) -> None:
        if not self._narration_font or not self._info_font:
            return
        if self._narration_text and self._narration_alpha > 0:
            narration_surface = self._narration_font.render(self._narration_text, True, COLORS.text)
            narration_surface.set_alpha(int(self._narration_alpha))
            narration_rect = narration_surface.get_rect(
                center=(WINDOW.width // 2, int(self._bars_height * 0.6))
            )
            self.screen.blit(narration_surface, narration_rect)
        if self._outro_active:
            return

        info = "Move with WASD / Arrows | ESC - Menu"
        if self._options_unlocked:
            info = "Move: WASD / Arrows | SPACE near a choice | ESC - Menu"
        if self._active_option is not None:
            return

        info_surface = self._info_font.render(info, True, COLORS.text)
        info_surface.set_alpha(200)
        info_rect = info_surface.get_rect(center=(WINDOW.width // 2, WINDOW.height - int(self._bars_height * 0.4)))
        self.screen.blit(info_surface, info_rect)

    def _advance_narration(self, dt: float) -> None:
        if self._narration_index + 1 < len(self._narration_beats):
            next_time, text = self._narration_beats[self._narration_index + 1]
            if self._elapsed_time >= next_time:
                self._narration_index += 1
                self._narration_text = text
                self._narration_alpha = 255
                self._narration_age = 0.0

        if not self._narration_text:
            return

        self._narration_age += dt
        if self._narration_age > 5.0:
            self._narration_alpha = max(self._narration_alpha - dt * 120, 0.0)

    def _advance_choice(self, dt: float) -> Optional[ChoiceOption]:
        if self._active_option is None or not self._choice_lines:
            return None

        self._choice_age += dt
        fade_speed = 320.0
        target_alpha = 255.0

        if self._choice_alpha < target_alpha and self._choice_age < 0.4:
            self._choice_alpha = min(target_alpha, self._choice_alpha + fade_speed * dt)
            return None

        hold_time = self._choice_hold
        if self._choice_index == len(self._choice_lines) - 1:
            hold_time += 1.2

        if self._choice_age >= hold_time:
            self._choice_alpha = max(0.0, self._choice_alpha - fade_speed * dt)
            if self._choice_alpha <= 0.0:
                if self._choice_index + 1 < len(self._choice_lines):
                    self._choice_index += 1
                    self._choice_age = 0.0
                    self._choice_alpha = 0.0
                else:
                    finished = self._active_option
                    if not finished.repeatable:
                        finished.active = False
                    self._active_option = None
                    self._choice_lines = []
                    self._choice_index = -1
                    self._choice_age = 0.0
                    self._choice_alpha = 0.0
                    self._choice_hold = 4.0
                    return finished
        return None

    def _update_static_text(self, dt: float) -> None:
        if not self._choice_static_text:
            return
        self._choice_static_timer += dt
        if self._choice_static_delay and self._choice_static_timer < self._choice_static_delay:
            return
        if self._choice_static_fade_speed <= 0:
            return
        self._choice_static_alpha = max(0.0, self._choice_static_alpha - self._choice_static_fade_speed * dt)
        if self._choice_static_alpha <= 0.0:
            self._choice_static_text = None
            self._choice_static_alpha = 0.0
            self._choice_static_timer = 0.0

    def _finalize_choice(self, option: ChoiceOption) -> None:
        self._choice_prompt_time = 0.0
        self._pending_transition = option.transition

        if option.lines:
            self._choice_static_text = option.lines[-1]
            self._choice_static_alpha = 255.0
        else:
            self._choice_static_text = None
            self._choice_static_alpha = 0.0
        self._choice_static_timer = 0.0
        self._choice_static_delay = 1.5
        self._choice_static_fade_speed = 60.0

        if option.key == self._ignore_option_key:
            self._movement_locked = False
            self._choice_static_delay = 1.0
            self._choice_static_fade_speed = 110.0
        elif option.key == self._call_option_key:
            self._movement_locked = False
            self._choice_static_delay = 3.5
            self._choice_static_fade_speed = 35.0
        elif option.key == self._observe_option_key:
            self._movement_locked = True
            for opt in self._options:
                if opt is not option:
                    opt.active = False
            self._options_enabled = False
            self._choice_static_delay = 0.0
            self._choice_static_fade_speed = 0.0
            if option.transition:
                self._start_outro(option.transition)
        else:
            self._movement_locked = option.locks_movement
        if not self._outro_active:
            self._options_enabled = any(opt.active for opt in self._options)

        if not self._movement_locked:
            self._velocity.update(0, 0)

    def _start_outro(self, target_scene: str) -> None:
        if self._outro_active:
            return
        self._pending_transition = target_scene
        self._outro_active = True
        self._outro_elapsed = 0.0
        self._outro_alpha = 0
        self._movement_locked = True

    def _draw_options(self) -> None:
        if not self._option_font:
            return
        if not self._options_unlocked and self._active_option is None:
            return
        for option in self._options:
            if not option.active and option is not self._active_option:
                continue

            marker_radius = int(option.radius * 0.55)
            marker_size = marker_radius * 2 + 6
            marker_surface = pygame.Surface((marker_size, marker_size), pygame.SRCALPHA)

            near = self._circle_pos.distance_to(option.position) <= option.radius and self._options_enabled
            base_color = COLORS.accent if option.key != self._observe_option_key else COLORS.primary
            alpha = 220 if option is self._active_option else (210 if near else 150 if option.active else 90)

            pygame.draw.circle(
                marker_surface,
                (*base_color, max(0, min(alpha - 60, 200))),
                (marker_size // 2, marker_size // 2),
                marker_radius,
            )
            pygame.draw.circle(
                marker_surface,
                (*base_color, alpha),
                (marker_size // 2, marker_size // 2),
                marker_radius,
                width=3,
            )
            self.screen.blit(
                marker_surface,
                (option.position.x - marker_size / 2, option.position.y - marker_size / 2),
            )

            label_surface = self._option_font.render(option.label, True, COLORS.text)
            label_alpha = 230 if option is self._active_option else 210 if near else 170 if option.active else 110
            label_surface.set_alpha(label_alpha)
            label_rect = label_surface.get_rect(midtop=(option.position.x, option.position.y + option.radius * 0.55))
            self.screen.blit(label_surface, label_rect)

            if (
                near
                and self._options_enabled
                and self._active_option is None
                and self._prompt_font is not None
            ):
                pulse = (math.sin(self._choice_prompt_time * 4.0) + 1.0) * 0.5
                prompt_alpha = int(120 + 90 * pulse)
                prompt_surface = self._prompt_font.render("Press SPACE", True, COLORS.text)
                prompt_surface.set_alpha(prompt_alpha)
                prompt_rect = prompt_surface.get_rect(midtop=(label_rect.centerx, label_rect.bottom + 6))
                self.screen.blit(prompt_surface, prompt_rect)

    def _draw_choice_text(self) -> None:
        if not self._choice_font:
            return

        if self._active_option and self._choice_lines and self._choice_index >= 0:
            line = self._choice_lines[self._choice_index]
            choice_surface = self._choice_font.render(line, True, COLORS.text)
            choice_surface.set_alpha(int(self._choice_alpha))
            choice_rect = choice_surface.get_rect(center=(WINDOW.width // 2, int(WINDOW.height * 0.58)))
            self.screen.blit(choice_surface, choice_rect)

        if self._choice_static_text and self._choice_static_alpha > 0 and self._choice_font:
            static_surface = self._choice_font.render(self._choice_static_text, True, COLORS.text)
            static_surface.set_alpha(int(self._choice_static_alpha))
            static_rect = static_surface.get_rect(center=(WINDOW.width // 2, int(WINDOW.height * 0.7)))
            self.screen.blit(static_surface, static_rect)
