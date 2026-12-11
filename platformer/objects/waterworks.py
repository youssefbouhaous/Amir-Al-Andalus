"""The orchard's waterworks: water that a puzzle sends somewhere (level 1).

* ``SluicePool``: a pond lying dry - a pit with brambles in the mud - until
  its sluice (a pound plate of the same group) opens. Then it fills, and the
  lily pads and the lotus stranded in the mud float up with the water; the
  page hidden in the lotus only appears once the pond is full.
* ``Noria``: a water-wheel standing still with its dry buckets tipped (no
  footing) until its group opens. Then it creaks into motion and its seats
  carry the prince up.
* ``MoonVeil``: a curtain of water the Moon-Clock holds in a false shape. It
  is as solid as a wall until the brass nightingale sings at it.

Plates find the pool and the wheel in ``world.gates`` (they answer
``set_open`` like a portcullis). ``force_open`` and ``force_solved`` set the
state at once, with no sound: for a puzzle solved before a fall, and for the
level checker.
"""

import math
import random
from typing import TYPE_CHECKING

import pygame

from core.events import EventType
from objects.hazards import Water
from objects.platforms import LilyPad, Wheel, WheelSeat
from objects.prop import Prop
from rendering import emitters
from rendering.camera import Camera
from rendering.glow import blit_glow
from rendering.lighting import Light
from rendering.particles import Kind
from world.collision_map import TileCollision

if TYPE_CHECKING:
    from entities.items import Item
    from entities.player import Player
    from jazari.levels.l01_nightingale import Song
    from world.world import World

T = 32


# --- the pond ------------------------------------------------------------------------------------------
class SluicePool(Water):
    """A pond that fills when its sluice opens. ``rect`` is the whole basin,
    from the full surface down to the map's bottom; the dry mud bed lies
    ``bed_tiles`` below the surface."""

    FILL_TIME = 2.6
    THORN_HEIGHT = 10  # how far the brambles in the dry bed reach up

    def __init__(self, rect: pygame.Rect, group: str, bed_tiles: float = 3.0) -> None:
        super().__init__(rect)
        self.group = group
        self.full_top = float(rect.top)
        self.bed = rect.top + bed_tiles * T
        self.bottom = rect.bottom
        self.basin = pygame.Rect(rect)
        self.level = 0.0  # 0 dry ... 1 full
        self.open = False
        self.pads: list[LilyPad] = []
        # Pages hidden in the closed lotus until the pond is full.
        self.treasures: list["Item"] = []
        self._offsets: dict[int, float] = {}
        self._afloat = False
        self._basin_image: pygame.Surface | None = None
        self._set_rect()

    @property
    def water_top(self) -> float:
        return self.bed + (self.full_top - self.bed) * self.level

    def _set_rect(self) -> None:
        top = round(self.water_top)
        self.rect = pygame.Rect(self.basin.x, top, self.basin.width, max(1, self.bottom - top))

    # --- set up ----------------------------------------------------------------------------------------
    def link(self, world: "World") -> None:
        """Take the lily pads floating on this pond and the pages above it."""
        from entities.items import Page

        for platform in list(world.platforms):
            if isinstance(platform, LilyPad) and self.basin.left <= platform.left + platform.width / 2 <= self.basin.right:
                self.pads.append(platform)
                self._offsets[id(platform)] = platform._rest_y - self.full_top
        above = pygame.Rect(self.basin.x, round(self.full_top - 4 * T), self.basin.width, 4 * T + 8)
        for item in list(world.items):
            if isinstance(item, Page) and above.collidepoint(item.rect.center):
                self.treasures.append(item)
        self._apply(world)

    def _apply(self, world: "World") -> None:
        """Pads give footing and the page shows only while the pond is full."""
        full = self.level >= 1.0
        for pad in self.pads:
            if full and pad not in world.platforms:
                pad._move_to(pad.position.x, pad._rest_y)
                world.platforms.append(pad)
            elif not full and pad in world.platforms:
                world.platforms.remove(pad)
        for item in self.treasures:
            if full and item.alive and item not in world.items:
                world.items.append(item)
            elif not full and item in world.items:
                world.items.remove(item)
        self._afloat = full
        self._place_pads()

    def _place_pads(self) -> None:
        if self._afloat:
            return
        lift = min(1.0, self.level * 4)
        for pad in self.pads:
            y = self.water_top + self._offsets[id(pad)] * lift
            pad._move_to(pad.position.x, min(y, self.bed - 2))

    # --- the sluice ------------------------------------------------------------------------------------
    def set_open(self, value: bool, world: "World") -> None:
        if not value or self.open:
            return
        self.open = True
        world.solved.add(self.group)
        world.events.emit(EventType.GATE_OPENED, (self.basin.left, round(self.full_top)))
        world.events.emit(EventType.SPLASH, (self.basin.left + 16, round(self.bed)))

    def force_open(self, world: "World", value: bool) -> None:
        self.open = value
        self.level = 1.0 if value else 0.0
        self._set_rect()
        if value:
            world.solved.add(self.group)
        else:
            world.solved.discard(self.group)
        self._apply(world)

    # --- hazard ----------------------------------------------------------------------------------------
    @property
    def dry(self) -> bool:
        return self.level < 0.2

    def touch_rect(self) -> pygame.Rect:
        if self.dry:
            top = round(self.bed - self.THORN_HEIGHT)
            return pygame.Rect(self.basin.x, top, self.basin.width, self.bottom - top)
        return super().touch_rect()

    def on_touch(self, player: "Player", world: "World") -> None:
        if not self.dry:
            super().on_touch(player, world)
        elif player.is_controllable:
            emitters.debris(world.particles, player.body.centerx, self.bed - 4, ((96, 66, 40), (70, 90, 50)), 8, 0.6)
            player.die(world, fell=True)

    # --- simulation ------------------------------------------------------------------------------------
    def update(self, dt: float, world: "World") -> None:
        if self.open and self.level < 1.0:
            self.level = min(1.0, self.level + dt / self.FILL_TIME)
            self._set_rect()
            rng = world.particles.rng
            # The sluice pours in at the near bank.
            for _ in range(3):
                world.particles.spawn(self.basin.left + rng.uniform(2, 14), self.full_top + rng.uniform(-6, 4),
                                      rng.uniform(30, 120), rng.uniform(40, 160), life=rng.uniform(0.4, 0.8),
                                      kind=Kind.DOT, size=rng.uniform(2, 3.5), color=(200, 232, 255), gravity=500)
            if rng.random() < 0.4:
                world.particles.spawn(rng.uniform(self.basin.left, self.basin.right), self.water_top, 0, 0,
                                      life=0.7, kind=Kind.RING, size=6, size_end=30, color=(200, 230, 250))
            if self.level >= 1.0:
                self._apply(world)
                for item in self.treasures:
                    if item.alive:
                        emitters.sparkle_burst(world.particles, item.rect.centerx, item.rect.centery,
                                               (255, 230, 150), 16, 160)
                        world.events.emit(EventType.ITEM_SPAWNED, item.rect.center)
        self._place_pads()
        if self.level > 0:
            super().update(dt, world)
        else:
            self._time += dt

    # --- drawing ---------------------------------------------------------------------------------------
    def _render_basin(self) -> pygame.Surface:
        width, height = self.basin.width, self.bottom - round(self.full_top)
        image = pygame.Surface((width, height), pygame.SRCALPHA)
        bed = round(self.bed - self.full_top)
        for y in range(bed):
            t = y / max(1, bed)
            color = (round(84 - 30 * t), round(58 - 22 * t), round(40 - 14 * t), 255)
            pygame.draw.line(image, color, (0, y), (width, y))
        # The old waterline, green with dried moss.
        pygame.draw.rect(image, (96, 110, 70, 255), (0, 6, width, 4))
        pygame.draw.rect(image, (70, 84, 52, 255), (0, 10, width, 2))
        # The cracked mud of the bed.
        pygame.draw.rect(image, (110, 78, 48, 255), (0, bed, width, height - bed))
        pygame.draw.rect(image, (136, 98, 60, 255), (0, bed, width, 3))
        rng = random.Random(self.basin.x)
        for _ in range(width // 14):
            x = rng.uniform(4, width - 4)
            y = bed + rng.uniform(5, max(6, height - bed - 4))
            points = [(x, y)]
            for _step in range(3):
                x += rng.uniform(-7, 7)
                y += rng.uniform(-3, 3)
                points.append((x, y))
            pygame.draw.lines(image, (74, 50, 30, 255), False, points, 1)
        # Brambles: dark thorny stems standing in the mud.
        for _ in range(width // 10):
            x = rng.uniform(3, width - 3)
            tall = rng.uniform(6, self.THORN_HEIGHT + 2)
            lean = rng.uniform(-4, 4)
            top = (x + lean, bed - tall)
            pygame.draw.line(image, (46, 34, 26, 255), (x, bed + 1), top, 2)
            for k in (0.35, 0.7):
                px, py = x + lean * k, bed - tall * k
                side = 1 if rng.random() < 0.5 else -1
                pygame.draw.line(image, (46, 34, 26, 255), (px, py), (px + side * 3, py - 2), 1)
        return image

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        if not self.basin.colliderect(camera.view_rect):
            return
        if self._basin_image is None:
            self._basin_image = self._render_basin()
        surface.blit(self._basin_image, camera.to_screen(self.basin.x, round(self.full_top)))
        if not self._afloat:
            for pad in self.pads:
                pad.draw(surface, camera)
        if self.level > 0:
            super().draw(surface, camera)


# --- the water-wheel -----------------------------------------------------------------------------------
class NoriaSeat(WheelSeat):
    """A seat that follows its wheel's own angle (the wheel may stand still)."""

    def update(self, dt: float, world: "World") -> None:
        x, y = self._point(self._wheel.angle)
        self._move_to(x - self.width / 2, y)


class Noria(Wheel):
    """A noria that only turns once water reaches it (its group opens)."""

    SPIN_UP = 2.5

    def __init__(self, center: tuple[float, float], radius: float, seats: int, speed_deg: float,
                 group: str, seat_width: int = 56) -> None:
        super().__init__(center, radius, seats, speed_deg, "noria", seat_width)
        self.group = group
        self.open = False
        self.spin = 0.0  # 0 still ... 1 full speed
        self.seats = [NoriaSeat(self, index * math.tau / seats, seat_width) for index in range(seats)]
        self._tipped: list[pygame.Surface] | None = None

    def _footing(self, world: "World", value: bool) -> None:
        for seat in self.seats:
            if value and seat not in world.platforms:
                world.platforms.append(seat)
            elif not value and seat in world.platforms:
                world.platforms.remove(seat)

    def set_open(self, value: bool, world: "World") -> None:
        if not value or self.open:
            return
        self.open = True
        world.solved.add(self.group)
        self._footing(world, True)
        world.events.emit(EventType.GATE_OPENED, (round(self.center[0]), round(self.center[1])))

    def force_open(self, world: "World", value: bool) -> None:
        self.open = value
        self.spin = 1.0 if value else 0.0
        if value:
            world.solved.add(self.group)
        else:
            world.solved.discard(self.group)
            self.angle = 0.0
            for seat in self.seats:
                seat.update(0.0, world)
        self._footing(world, value)

    def update(self, dt: float, world: "World") -> None:
        if not self.open:
            return
        self.spin = min(1.0, self.spin + dt / self.SPIN_UP)
        self.angle += self.speed * self.spin * dt
        # Buckets spill as they tip over the top.
        rng = world.particles.rng
        if world.on_screen(self.rect, 40) and rng.random() < 0.6 * self.spin:
            side = 1 if self.speed < 0 else -1
            x = self.center[0] + side * self.radius * rng.uniform(0.2, 0.7)
            y = self.center[1] - self.radius * rng.uniform(0.6, 0.95)
            world.particles.spawn(x, y, side * rng.uniform(10, 40), rng.uniform(-20, 20), life=rng.uniform(0.6, 1.0),
                                  kind=Kind.DOT, size=rng.uniform(2, 3), color=(200, 232, 255), gravity=600)

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        super().draw(surface, camera)
        if self.open:
            return
        # Still: the dry buckets hang tipped on the rim - nothing to stand on.
        if self._tipped is None:
            self._tipped = [pygame.transform.rotate(seat._image, 65 if index % 2 else -65)
                            for index, seat in enumerate(self.seats)]
        for seat, image in zip(self.seats, self._tipped):
            x, y = camera.to_screen(seat.position.x + seat.width / 2, seat.position.y)
            surface.blit(image, image.get_rect(midtop=(x, y - 4)))


# --- the veil ---------------------------------------------------------------------------------------------
class MoonVeil(Prop):
    """A curtain of water held in a false shape. Solid until the nightingale sings."""

    layer = "mid"
    SHIVER = 0.55

    def __init__(self, rect: pygame.Rect, group: str) -> None:
        super().__init__(rect)
        self.solved_group = group
        self.solved = False
        self._shiver = 0.0
        self._time = 0.0
        self._pages = 0
        self._cells = [(tx, ty) for tx in range(rect.left // T, rect.right // T)
                       for ty in range(rect.top // T, rect.bottom // T)]

    def register(self, world: "World") -> None:
        self._apply(world, solid=True)

    def _apply(self, world: "World", solid: bool) -> None:
        for cell in self._cells:
            world.collision.set(*cell, TileCollision.SOLID if solid else TileCollision.EMPTY)

    def hear_song(self, song: "Song", world: "World") -> None:
        if self.solved or self._shiver > 0:
            return
        x = min(max(song.x, self.rect.left), self.rect.right)
        y = min(max(song.y, self.rect.top), self.rect.bottom)
        if song.reaches(x, y):
            self._shiver = self.SHIVER
            world.events.emit(EventType.SWITCH_WARNING, self.rect.center, 0)

    def force_solved(self, world: "World") -> None:
        self.solved = True
        self._shiver = 0.0
        world.solved.add(self.solved_group)
        self._apply(world, solid=False)

    def _burst(self, world: "World") -> None:
        self.force_solved(world)
        rng = world.particles.rng
        for _ in range(40):
            world.particles.spawn(rng.uniform(self.rect.left, self.rect.right), rng.uniform(self.rect.top, self.rect.bottom),
                                  rng.uniform(-160, 160), rng.uniform(-220, 40), life=rng.uniform(0.6, 1.2),
                                  kind=Kind.DOT, size=rng.uniform(2, 4), color=(214, 234, 255), gravity=700)
        emitters.sparkle_burst(world.particles, self.rect.centerx, self.rect.centery, (200, 225, 255), 18, 200)
        emitters.splash(world.particles, self.rect.centerx, self.rect.bottom, 1.6)
        world.events.emit(EventType.SPLASH, self.rect.midbottom)
        world.events.emit(EventType.GROUP_OPENED, self.rect.center, self.solved_group)

    def update(self, dt: float, world: "World") -> None:
        self._time += dt
        wonder = world.wonder
        self._pages = len(wonder.known_pages) if wonder is not None else 0
        if self._shiver > 0:
            self._shiver -= dt
            if self._shiver <= 0:
                self._burst(world)

    def lights(self) -> list[Light]:
        if self.solved:
            return []
        return [Light(self.rect.centerx, self.rect.centery, 110, (150, 190, 255), 0.6, flicker=0.15)]

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        if self.solved:
            return
        x, y = camera.to_screen(self.rect.x, self.rect.y)
        width, height = self.rect.size
        shake = math.sin(self._time * 60) * 3 * (self._shiver / self.SHIVER) if self._shiver > 0 else 0.0
        veil = pygame.Surface((width, height), pygame.SRCALPHA)
        veil.fill((120, 160, 235, 120))
        for k in range(0, width, 6):
            phase = self._time * 2.0 + k * 0.4
            for row in range(0, height, 4):
                sway = math.sin(phase + row * 0.05) * 2
                alpha = 90 + round(60 * math.sin(phase * 1.3 + row * 0.11))
                pygame.draw.line(veil, (226, 238, 255, max(0, alpha)), (k + sway, row), (k + sway, row + 3), 2)
        surface.blit(veil, (x + round(shake), y))
        # Moon glints running down the curtain.
        for k in range(3):
            gy = (self._time * 70 + k * height / 3) % height
            blit_glow(surface, (x + width / 2 + math.sin(self._time + k) * width * 0.3, y + gy), 10, (190, 215, 255), 0.7)
        # Three page slots carved over the arch, lit for the pages the prince holds.
        for k in range(3):
            slot = pygame.Rect(x + width / 2 - 22 + k * 16, y - 18, 12, 14)
            lit = k < self._pages
            pygame.draw.rect(surface, (250, 226, 150) if lit else (70, 60, 70), slot, border_radius=2)
            pygame.draw.rect(surface, (40, 30, 30), slot, 1, border_radius=2)
            if lit:
                blit_glow(surface, slot.center, 12, (255, 220, 140), 0.6)
