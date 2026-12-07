"""On-screen touch controls for phones and tablets.

Touches are turned into the same abstract actions the keyboard and gamepad
produce (see ``core/input.py``), so the player moves, jumps and fights exactly
as with a keyboard: a held finger is a held key, lifting it releases the key.

Two layouts:

* **play** (the level itself): a thumb pad on the left (Left / Right / Up /
  Down, slide the thumb to change direction) and four buttons on the right
  (Jump, Attack, Dash, Power) plus a small pause button.
* **menus**: nothing is drawn. Taps on menu buttons arrive as mouse clicks
  (SDL turns the first finger into a mouse), and on "continue" screens a tap
  anywhere counts as Confirm.

The controls are drawn translucently over the finished 960x540 frame, only
while touch is in use, so the picture underneath is unchanged. Tapping with
three fingers shows or hides the FPS readout (the F1 panel).
"""

import math
from dataclasses import dataclass
from typing import Final

import pygame

from core import settings
from core.input import Action

FRAME_W: Final = 960
FRAME_H: Final = 540

# Thumb pad (frame pixels).
PAD_CENTER: Final = (128, 420)
PAD_RADIUS: Final = 78
PAD_DEADZONE: Final = 16
# Any finger that lands in this area belongs to the pad, also beyond the
# frame's left edge (the black bars of a wide phone screen).
PAD_AREA: Final = pygame.Rect(-400, 250, 400 + 330, 600)

ALPHA: Final = 92
ALPHA_HELD: Final = 170


@dataclass(frozen=True)
class TouchButton:
    action: Action
    label: str
    center: tuple[int, int]
    radius: int

    def distance(self, point: tuple[float, float]) -> float:
        return math.hypot(point[0] - self.center[0], point[1] - self.center[1])


BUTTONS: Final = (
    TouchButton(Action.JUMP, "JUMP", (872, 452), 50),
    TouchButton(Action.ATTACK, "ATK", (762, 476), 40),
    TouchButton(Action.DASH, "DASH", (884, 344), 40),
    TouchButton(Action.POWER, "PWR", (776, 372), 34),
)
PAUSE_BUTTON: Final = TouchButton(Action.PAUSE, "II", (930, 92), 22)
# A finger counts for the nearest action button within this many pixels of
# its edge, so a thumb that is slightly off still hits.
BUTTON_SLACK: Final = 26
# Fingers on the right side of the screen that miss every button do nothing.
BUTTON_AREA_LEFT: Final = 560


class TouchControls:
    """Tracks every finger on screen and the actions they hold."""

    def __init__(self, always_visible: bool | None = None) -> None:
        self._always_visible = settings.ON_ANDROID if always_visible is None else always_visible
        self._touch_seen = False
        # finger key -> (frame position, what it controls: "pad", an Action, or None)
        self._fingers: dict[tuple[int, int], tuple[tuple[float, float], object]] = {}
        self.held: set[Action] = set()
        self.pressed: set[Action] = set()  # pressed this frame (kept even if released at once)
        self.tapped = False       # a finger went down this frame (for "tap to continue")
        self._play = False
        self._sprites: dict[tuple, pygame.Surface] = {}
        self._font: pygame.font.Font | None = None
        self.three_finger_tap = False  # toggles the FPS readout

    @property
    def visible(self) -> bool:
        return self._play and (self._always_visible or self._touch_seen)

    def update(self, events, to_frame, play: bool) -> None:
        """Read this frame's finger events. ``to_frame`` maps (x, y) in 0..1 to frame pixels."""
        if play != self._play:
            # Switching layout (level <-> menu) drops what the fingers held,
            # so a held Jump never leaks into a menu or vice versa.
            self._play = play
            self._fingers = {key: (pos, None) for key, (pos, _) in self._fingers.items()}
        self.tapped = False
        self.three_finger_tap = False
        self.pressed = set()
        for event in events:
            if event.type not in (pygame.FINGERDOWN, pygame.FINGERMOTION, pygame.FINGERUP):
                continue
            key = (getattr(event, "touch_id", 0), event.finger_id)
            if event.type == pygame.FINGERUP:
                self._fingers.pop(key, None)
                continue
            pos = to_frame(event.x, event.y)
            if event.type == pygame.FINGERDOWN:
                self._touch_seen = True
                self.tapped = True
                if len(self._fingers) == 2:   # this is the third finger down
                    self.three_finger_tap = True
                owner = self._claim(pos) if play else None
                self._fingers[key] = (pos, owner)
                if owner == "pad":
                    self.pressed |= pad_directions(pos)
                elif isinstance(owner, Action):
                    self.pressed.add(owner)
            elif key in self._fingers:
                _, owner = self._fingers[key]
                if isinstance(owner, Action) and owner is not Action.PAUSE:
                    # Sliding a thumb from one button to the next switches to it.
                    owner = self._button_at(pos) or owner
                self._fingers[key] = (pos, owner)
        self.held = self._held_actions() if play else set()

    def reset(self) -> None:
        self._fingers.clear()
        self.held = set()
        self.pressed = set()

    # --- Hit testing --------------------------------------------------------------
    def _claim(self, pos: tuple[float, float]):
        if PAUSE_BUTTON.distance(pos) <= PAUSE_BUTTON.radius + 14:
            return Action.PAUSE
        if PAD_AREA.collidepoint(pos):
            return "pad"
        return self._button_at(pos)

    @staticmethod
    def _button_at(pos: tuple[float, float]) -> Action | None:
        if pos[0] < BUTTON_AREA_LEFT or pos[1] < 200:
            return None
        best = min(BUTTONS, key=lambda button: button.distance(pos) - button.radius)
        if best.distance(pos) - best.radius <= BUTTON_SLACK:
            return best.action
        return None

    def _held_actions(self) -> set[Action]:
        held: set[Action] = set()
        for pos, owner in self._fingers.values():
            if owner == "pad":
                held |= pad_directions(pos)
            elif isinstance(owner, Action):
                held.add(owner)
        return held

    # --- Drawing ----------------------------------------------------------------------
    # Each control is drawn once into a small sprite (one per look: idle, held,
    # each pad direction), so a frame only blits a few small images. Redrawing
    # them into a full-screen layer every frame cost a phone several ms.
    def draw(self, surface: pygame.Surface) -> None:
        if not self.visible:
            return
        held = self.held
        pad_held = frozenset(held & _PAD_ACTIONS)
        pad = self._sprite(("pad", pad_held), lambda: _pad_sprite(pad_held))
        surface.blit(pad, pad.get_rect(center=PAD_CENTER))
        for pos, owner in self._fingers.values():
            if owner == "pad":
                thumb = self._sprite(("thumb",), _thumb_sprite)
                surface.blit(thumb, thumb.get_rect(center=thumb_position(pos)))
        for button in (*BUTTONS, PAUSE_BUTTON):
            down = button.action in held
            sprite = self._sprite(("button", button, down), lambda: self._button_sprite(button, down))
            surface.blit(sprite, sprite.get_rect(center=button.center))

    def _sprite(self, key, make) -> pygame.Surface:
        sprite = self._sprites.get(key)
        if sprite is None:
            sprite = self._sprites[key] = make()
        return sprite

    def _button_sprite(self, button: TouchButton, held: bool) -> pygame.Surface:
        if self._font is None:
            self._font = pygame.font.Font(None, 22)
        alpha = ALPHA_HELD if held else ALPHA
        size = button.radius * 2 + 2
        sprite = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        pygame.draw.circle(sprite, (255, 255, 255, alpha // 2), center, button.radius)
        pygame.draw.circle(sprite, (255, 255, 255, alpha), center, button.radius, 3)
        text = self._font.render(button.label, True, (255, 255, 255))
        text.set_alpha(min(255, alpha + 80))
        sprite.blit(text, text.get_rect(center=center))
        return sprite


_PAD_ACTIONS: Final = frozenset((Action.LEFT, Action.RIGHT, Action.UP, Action.DOWN))
THUMB_RADIUS: Final = 24


def _pad_sprite(held: frozenset) -> pygame.Surface:
    size = PAD_RADIUS * 2 + 2
    sprite = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    pygame.draw.circle(sprite, (255, 255, 255, ALPHA // 2), (c, c), PAD_RADIUS)
    pygame.draw.circle(sprite, (255, 255, 255, ALPHA), (c, c), PAD_RADIUS, 3)
    reach = PAD_RADIUS - 20
    arrows = (
        (Action.LEFT, (-1, 0)), (Action.RIGHT, (1, 0)),
        (Action.UP, (0, -1)), (Action.DOWN, (0, 1)),
    )
    for action, (dx, dy) in arrows:
        tip = (c + dx * (reach + 10), c + dy * (reach + 10))
        base = (c + dx * (reach - 10), c + dy * (reach - 10))
        side = (-dy * 12, dx * 12)
        points = [tip, (base[0] + side[0], base[1] + side[1]), (base[0] - side[0], base[1] - side[1])]
        alpha = ALPHA_HELD + 60 if action in held else ALPHA + 40
        pygame.draw.polygon(sprite, (255, 255, 255, min(255, alpha)), points)
    return sprite


def _thumb_sprite() -> pygame.Surface:
    sprite = pygame.Surface((THUMB_RADIUS * 2, THUMB_RADIUS * 2), pygame.SRCALPHA)
    pygame.draw.circle(sprite, (255, 255, 255, ALPHA_HELD), (THUMB_RADIUS, THUMB_RADIUS), THUMB_RADIUS)
    return sprite


def thumb_position(pos: tuple[float, float]) -> tuple[float, float]:
    """Where the thumb marker sits on the pad: under the finger, kept inside the ring."""
    cx, cy = PAD_CENTER
    dx, dy = pos[0] - cx, pos[1] - cy
    limit = PAD_RADIUS - THUMB_RADIUS
    length = math.hypot(dx, dy)
    if length > limit:
        dx, dy = dx / length * limit, dy / length * limit
    return (cx + dx, cy + dy)


def pad_directions(pos: tuple[float, float]) -> set[Action]:
    """The directions a thumb at ``pos`` presses on the pad.

    Left/Right win near the horizontal so running never crouches by accident;
    Up/Down need the thumb clearly above or below the centre.
    """
    dx = pos[0] - PAD_CENTER[0]
    dy = pos[1] - PAD_CENTER[1]
    held: set[Action] = set()
    if abs(dx) > PAD_DEADZONE and abs(dx) >= abs(dy) * 0.5:
        held.add(Action.RIGHT if dx > 0 else Action.LEFT)
    if abs(dy) > PAD_DEADZONE * 1.5 and abs(dy) >= abs(dx) * 0.8:
        held.add(Action.DOWN if dy > 0 else Action.UP)
    return held
