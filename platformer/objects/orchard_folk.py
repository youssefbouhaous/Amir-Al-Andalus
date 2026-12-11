"""Characters of the orchard who aren't plain enemies (level 1, recurring later).

* ``Gardener``: Old Bassal. A sign that is a person: he leans on his hoe,
  turns to the prince, and says what a thing is for (never what to press).
  Once his puzzle's group is solved, his words change.
* ``Qird``: the Moon Troupe's pickpocket, a Barbary macaque, who keeps a
  stolen page on a stretch of high ground (the sundial balcony). He lobs
  oranges at the prince - slash one and it flies straight back at him, the
  trick Rashid the Juggler uses in the boss fight. Three hits (a stomp, a
  slash or his own orange) and he lets the page go - it flutters straight to
  the prince, so it can't be lost - and runs off. He bears no grudge for long.
"""

import math
from typing import TYPE_CHECKING

import pygame

from core.events import EventType
from entities.items import Page
from entities.projectiles import Projectile
from objects.interactive import Sign
from objects.prop import Prop
from rendering import emitters
from rendering.art import orchard_folk as art
from rendering.camera import Camera
from rendering.particles import Kind
from world.collision_map import TileCollision

if TYPE_CHECKING:
    from collections.abc import Mapping

    from entities.player import Player
    from rendering.animation import Animation
    from world.world import World

T = 32


# --- Old Bassal -------------------------------------------------------------------------------------------
class Gardener(Sign):
    """Old Bassal: a person-shaped sign whose words change once a puzzle is solved."""

    # Breathing, with a slow blink at the end of the cycle.
    CYCLE = (0, 1, 2, 1, 0, 1, 2, 3)

    def __init__(self, midbottom: tuple[float, float], bubble: pygame.Surface,
                 solved_bubble: pygame.Surface | None = None, solved_group: str = "") -> None:
        super().__init__(midbottom, bubble)
        self.rect = pygame.Rect(0, 0, 32, 48)
        self.rect.midbottom = (round(midbottom[0]), round(midbottom[1]))
        self._frames = art.gardener_frames()
        self._mirrored = tuple(pygame.transform.flip(frame, True, False) for frame in self._frames)
        self._unsolved = bubble
        self._solved = solved_bubble
        self.solved_with = solved_group
        self._time = 0.0
        self.facing = 1

    def update(self, dt: float, world: "World") -> None:
        super().update(dt, world)
        self._time += dt
        self.facing = 1 if world.player.body.centerx >= self.rect.centerx else -1
        if self._solved is not None:
            self._bubble = self._solved if self.solved_with in world.solved else self._unsolved

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        index = self.CYCLE[int(self._time * 2.5) % len(self.CYCLE)]
        frame = (self._frames if self.facing > 0 else self._mirrored)[index]
        x, y = camera.to_screen(self.rect.centerx, self.rect.bottom)
        surface.blit(frame, (x - frame.get_width() // 2, y - frame.get_height()))


# --- Qird's oranges -------------------------------------------------------------------------------------------
class QirdOrange(Projectile):
    """A lobbed orange. It bonks the prince (a knock, not a wound); slash it and it
    flies straight back at the thrower."""

    GRAVITY = 900.0
    RETURN_SPEED = 460.0

    def __init__(self, center: tuple[float, float], velocity: tuple[float, float], thrower: "Qird") -> None:
        super().__init__(center, 12, 4.0)
        self.body.velocity.update(velocity)
        self.thrower = thrower
        self.spin = 0.0

    def update(self, dt: float, world: "World") -> None:
        if not self._tick(dt, world):
            return
        body = self.body
        if not self.friendly:
            attack = world.player.attack_rect
            if attack is not None and attack.colliderect(self.rect.inflate(10, 10)):
                self.friendly = True
                emitters.sparkle_burst(world.particles, body.centerx, body.centery, (255, 200, 90), 8, 120)
                world.events.emit(EventType.PROJECTILE_BLOCKED, (body.centerx, body.centery))
        if self.friendly:
            tx, ty = self.thrower.rect.center
            dx, dy = tx - body.centerx, ty - body.centery
            distance = max(1.0, math.hypot(dx, dy))
            body.velocity.update(dx / distance * self.RETURN_SPEED, dy / distance * self.RETURN_SPEED)
            if not self.thrower.alive or self.thrower.state in ("flee", "gone"):
                self.expire(world)
                return
        else:
            body.velocity.y += self.GRAVITY * dt
        body.x += body.velocity.x * dt
        body.y += body.velocity.y * dt
        self.spin = (self.spin + dt * 600) % 360
        if not self.friendly:
            size = world.collision.tile_size
            if world.collision.get(int(body.centerx // size), int(body.centery // size)) == TileCollision.SOLID:
                self.expire(world)

    def hit_player(self, player: "Player", world: "World") -> None:
        from jazari.base import shove

        shove(world, (1 if self.body.velocity.x >= 0 else -1) * 240, -220)

    def expire(self, world: "World") -> None:
        if self.alive:
            rng = world.particles.rng
            for _ in range(8):
                world.particles.spawn(self.body.centerx, self.body.centery, rng.uniform(-90, 90), rng.uniform(-120, 0),
                                      life=rng.uniform(0.3, 0.6), kind=Kind.DOT, size=rng.uniform(2, 3),
                                      color=(250, 160, 50), gravity=500)
        self.alive = False

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        image = pygame.transform.rotate(art.thrown_orange(), self.spin)
        surface.blit(image, image.get_rect(center=camera.to_screen(self.body.centerx, self.body.centery)))


# --- Qird --------------------------------------------------------------------------------------------------
class Qird(Prop):
    """The macaque keeping a stolen page on a stretch of high ground (``area``)."""

    layer = "mid"
    MAX_HP = 3
    THROW_EVERY = 1.7
    WIND_UP = 0.45  # he shows the orange this long before it flies
    HOP_TIME = 0.5
    STUN_TIME = 0.9
    WIDTH, HEIGHT = 24, 30

    def __init__(self, area: pygame.Rect, group: str, page_index: int,
                 page_animations: "Mapping[str, Animation]", page_found: bool) -> None:
        super().__init__(pygame.Rect(0, 0, self.WIDTH, self.HEIGHT))
        self.solved_group = group
        self.solved = False
        self.area = pygame.Rect(area)
        self.page_index = page_index
        self._page_animations = page_animations
        self._page_found = page_found
        self.left = area.left + 14
        self.right = area.right - 14
        self.floor = area.bottom
        self.x = float(self.right - T)
        self.y = float(self.floor)
        self.facing = -1
        self.hp = self.MAX_HP
        self.state = "wait"
        self.timer = 0.0
        self.anim = "idle"
        self.anim_time = 0.0
        self.invulnerable = 0.0
        self._hop = (self.x, self.x, 40.0)
        self._place()

    def _place(self) -> None:
        self.rect = pygame.Rect(round(self.x - self.WIDTH / 2), round(self.y - self.HEIGHT), self.WIDTH, self.HEIGHT)

    def _play(self, anim: str) -> None:
        if anim != self.anim:
            self.anim = anim
            self.anim_time = 0.0

    def force_solved(self, world: "World") -> None:
        self.solved = True
        self.alive = False
        world.solved.add(self.solved_group)
        if not self._page_found:
            # Beaten before a fall, but his page never reached the prince: it waits on his ground.
            world.items.append(Page((self.area.centerx, self.floor - 28), self.page_index, self._page_animations))

    # --- simulation -------------------------------------------------------------------------------------
    def update(self, dt: float, world: "World") -> None:
        self.anim_time += dt
        self.timer += dt
        self.invulnerable = max(0.0, self.invulnerable - dt)
        player = world.player.body
        if self.state == "wait":
            self._play("idle")
            if abs(player.centerx - self.x) < 12 * T and player.bottom - self.floor < 7 * T:
                self.state, self.timer = "watch", 0.0
                world.events.emit(EventType.MACHINE_CLUNK, self.rect.midtop, "toss")
        elif self.state == "watch":
            self._watch(world)
        elif self.state == "hop":
            start, end, height = self._hop
            t = min(1.0, self.timer / self.HOP_TIME)
            self.x = start + (end - start) * t
            self.y = self.floor - math.sin(math.pi * t) * height
            self._play("hop")
            if t >= 1.0:
                self.y = self.floor
                self.state, self.timer = "watch", 0.0
        elif self.state == "stunned":
            self._play("dizzy")
            if self.timer >= self.STUN_TIME:
                self.state, self.timer = "watch", self.THROW_EVERY * 0.5
                self._hop_away(world, force=True)
        elif self.state == "flee":
            self._play("run")
            self.facing = 1
            self.x += 260 * dt
            if self.x > self.right:
                self.y -= 320 * dt
            if self.timer > 1.8:
                self.alive = False
        self._place()
        if self.state in ("watch", "hop") and self.invulnerable <= 0:
            self._check_hits(world)

    def _watch(self, world: "World") -> None:
        player = world.player.body
        self.facing = 1 if player.centerx > self.x else -1
        same_floor = abs(player.bottom - self.floor) < 1.5 * T
        # He only pelts a prince who is coming up to his balcony (the moon steps, the ledge).
        in_range = abs(player.centerx - self.x) < 12 * T and -2 * T < player.bottom - self.floor < 7 * T
        if self.anim == "throw" and self.anim_time > 0.3:
            self._play("idle")
        if same_floor and abs(player.centerx - self.x) < 4.5 * T and self.timer > 0.25:
            if self.anim == "aim":
                self._play("idle")
            self._hop_away(world)
        elif not in_range:
            self.timer = min(self.timer, self.THROW_EVERY - self.WIND_UP - 0.2)
            if self.anim == "aim":
                self._play("idle")
        elif self.timer >= self.THROW_EVERY:
            self.timer = 0.0
            self._throw(world)
        elif self.timer >= self.THROW_EVERY - self.WIND_UP:
            self._play("aim")

    def _hop_away(self, world: "World", force: bool = False) -> None:
        px = world.player.body.centerx
        target = self.right if px < self.x else self.left
        if abs(target - px) < 3 * T:
            # Cornered: leap right over the prince to the other end.
            target = self.left if target == self.right else self.right
        if not force and abs(target - self.x) < T:
            return
        self._hop = (self.x, float(target), 70.0 if abs(target - self.x) > 6 * T else 44.0)
        self.state, self.timer = "hop", 0.0
        self.facing = 1 if target > self.x else -1

    def _throw(self, world: "World") -> None:
        player = world.player.body
        self._play("throw")
        start = (self.x + self.facing * 8, self.y - 24)
        target_x = player.centerx + player.velocity.x * 0.4
        target_y = player.bottom - 10
        flight = 1.0
        vx = (target_x - start[0]) / flight
        vy = (target_y - start[1] - 0.5 * QirdOrange.GRAVITY * flight * flight) / flight
        world.projectiles.append(QirdOrange(start, (vx, vy), self))
        world.events.emit(EventType.MACHINE_CLUNK, (round(start[0]), round(start[1])), "toss")

    def _check_hits(self, world: "World") -> None:
        player = world.player
        body = player.body
        if player.is_controllable and body.velocity.y > 0 and player.previous_bottom <= self.rect.top + 10 \
                and player.rect.colliderect(self.rect):
            player.bounce()
            self._hit(world, 1 if self.x >= body.centerx else -1)
            return
        attack = player.attack_rect
        if attack is not None and attack.colliderect(self.rect):
            self._hit(world, player.attack_facing)
            return
        for projectile in world.projectiles:
            if isinstance(projectile, QirdOrange) and projectile.alive and projectile.friendly \
                    and projectile.rect.colliderect(self.rect):
                projectile.expire(world)
                self._hit(world, 1 if projectile.body.velocity.x >= 0 else -1)
                return

    def _hit(self, world: "World", direction: int) -> None:
        self.hp -= 1
        self.invulnerable = self.STUN_TIME + 0.5
        self.state, self.timer = "stunned", 0.0
        self.y = self.floor
        self.x = min(self.right, max(self.left, self.x + direction * 12))
        emitters.stomp_impact(world.particles, self.rect.centerx, self.rect.top)
        world.events.emit(EventType.ENEMY_KNOCKED_OUT, self.rect.midtop)
        if self.hp <= 0:
            self._defeat(world)

    def _defeat(self, world: "World") -> None:
        self.state, self.timer = "flee", 0.0
        self.solved = True
        world.solved.add(self.solved_group)
        world.events.emit(EventType.GROUP_OPENED, self.rect.midtop, self.solved_group)
        # The page flutters straight to the prince: it can't fall anywhere and be lost.
        prince = world.player.body
        start = self.rect.midtop
        for k in range(12):
            t = k / 11
            world.particles.spawn(start[0] + (prince.centerx - start[0]) * t, start[1] + (prince.centery - start[1]) * t,
                                  0, -20, life=0.4 + t * 0.4, kind=Kind.TWINKLE, size=4, color=(255, 230, 150))
        world.items.append(Page((prince.centerx, prince.centery - 12), self.page_index, self._page_animations,
                                already_found=self._page_found))

    # --- drawing --------------------------------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        if self.invulnerable > 0 and self.state != "stunned" and int(self.invulnerable * 12) % 2:
            return
        frames = art.qird_frames()[self.anim]
        count, duration = art.QIRD_ANIMATIONS[self.anim]
        image = frames[int(self.anim_time / duration) % count]
        if self.facing < 0:
            image = pygame.transform.flip(image, True, False)
        x, y = camera.to_screen(self.x, self.y)
        surface.blit(image, (round(x - image.get_width() / 2), round(y - image.get_height() + 2)))
        if self.state == "stunned":
            for k in range(3):
                angle = self.anim_time * 6 + k * math.tau / 3
                sx = x + math.cos(angle) * 10
                sy = y - self.HEIGHT - 6 + math.sin(angle) * 3
                pygame.draw.circle(surface, (255, 230, 120), (round(sx), round(sy)), 2)


# --- An arched door --------------------------------------------------------------------------------------
class ArchDoor(Prop):
    """The picture of a door you enter with UP (doors themselves are invisible warps)."""

    layer = "back"

    def __init__(self, midbottom: tuple[float, float]) -> None:
        self._image = art.arch_door()
        rect = self._image.get_rect(midbottom=(round(midbottom[0]), round(midbottom[1])))
        super().__init__(rect)

    def draw(self, surface: pygame.Surface, camera: Camera) -> None:
        surface.blit(self._image, camera.to_screen(self.rect.x, self.rect.y))
