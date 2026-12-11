"""The orchard's people and creatures (level 1, and later levels too).

* Old Bassal, the gardener: drawn on the prince's own rig (``people.py``),
  an old man in a white turban and a gardener's apron, leaning on his hoe.
* Qird, the Barbary macaque: the Moon Troupe's pickpocket, in a red
  waistcoat and a fez. Barbary macaques have no tail.
* The brass crow: one of the Moon-Clock's clockwork birds, gilded, with a
  ruby eye. Its sheet follows the bat's rows (hang = perched, walk = flying).

Everything faces right; the game mirrors it.
"""

import math
from functools import lru_cache

import pygame

from core.settings import Color
from rendering.art.kit import Canvas, limb, shade
from rendering.art.people import Costume, draw_person, hand_points
from rendering.art.prince import FRAME, GROUND_Y, Pose

OUTLINE: Color = (40, 22, 26)
WHITE: Color = (255, 255, 255)

# --- Old Bassal ------------------------------------------------------------------------------------------
BASSAL = Costume(
    "bassal", skin=(196, 140, 100), top=(116, 130, 74), top_shade=(82, 96, 52), trim=(220, 204, 156),
    accent=(156, 112, 62), lower=(150, 122, 88), lower_shade=(114, 90, 62), shoe=(108, 70, 42),
    hair=(240, 236, 222), body="apron", head="elder", mask=False,
)
HOE_WOOD: Color = (150, 104, 60)
HOE_IRON: Color = (120, 120, 130)


def _bassal_pose(i: int, n: int) -> Pose:
    s = math.sin(math.tau * i / n)
    # An old man's stoop, both hands on the hoe's handle.
    return Pose(
        lean=6 + 0.8 * s, head_tilt=5, head_dy=0.4 * s,
        back_upper=24 + 1.5 * s, back_elbow=58, front_upper=30 + 1.5 * s, front_elbow=50,
        back_thigh=-3, back_knee=6, front_thigh=5, front_knee=6, hem=0.6 * s, plume=6 + 4 * s,
        eyes="closed" if i == n - 1 else "open", mouth="smile",
    )


@lru_cache(maxsize=1)
def gardener_frames() -> tuple[pygame.Surface, ...]:
    """Four idle frames, 48x48, midbottom on the ground."""
    frames = []
    for i in range(4):
        pose = _bassal_pose(i, 4)
        person = draw_person(pose, BASSAL)
        _back, front = hand_points(pose)
        hx, hy = FRAME / 2 + front[0], GROUND_Y + front[1]
        c = Canvas(FRAME, FRAME, fringe=OUTLINE)
        top = (hx - 3.5, hy - 9)
        foot = (hx + 8, GROUND_Y - 1.2)
        c.line(OUTLINE, top, foot, 2.2)
        c.line(HOE_WOOD, top, foot, 1.3)
        c.polygon(HOE_IRON, [(foot[0] - 0.5, foot[1] - 2.6), (foot[0] + 5.5, foot[1] - 1.6),
                             (foot[0] + 5.2, foot[1] + 0.8), (foot[0] - 0.2, foot[1] + 0.2)], OUTLINE, 0.5)
        hoe = c.finish()
        frame = pygame.Surface((FRAME, FRAME), pygame.SRCALPHA)
        frame.blit(hoe, (0, 0))
        frame.blit(person, (0, 0))
        # The front hand grips the handle over the robe.
        pygame.draw.circle(frame, BASSAL.skin, (round(hx), round(hy)), 2)
        frames.append(frame)
    return tuple(frames)


# --- Qird --------------------------------------------------------------------------------------------------
FUR: Color = (178, 142, 96)
FUR_SHADE: Color = (132, 100, 64)
FUR_LIGHT: Color = (214, 186, 140)
FACE: Color = (232, 168, 150)
FACE_SHADE: Color = (194, 124, 112)
VEST: Color = (204, 42, 54)
VEST_SHADE: Color = (150, 24, 40)
GOLD: Color = (240, 196, 84)
FEZ: Color = (196, 32, 46)
TASSEL: Color = (30, 24, 28)
PARCHMENT: Color = (244, 226, 178)
ORANGE: Color = (250, 150, 40)

QIRD_SIZE = 40
# name: (frames, seconds per frame)
QIRD_ANIMATIONS = {"idle": (2, 0.4), "hop": (2, 0.12), "aim": (1, 1.0), "throw": (2, 0.12), "dizzy": (2, 0.15),
                   "run": (2, 0.08)}


def _qird_pose(name: str, frame: int) -> dict:
    p = dict(hip=(19.0, 28.0), lean=8.0, head_dy=0.0, thigh_back=-30.0, knee_back=-60.0, thigh_front=40.0,
             knee_front=70.0, arm_back=-20.0, elbow_back=20.0, arm_front=30.0, elbow_front=40.0,
             eyes="open", mouth="grin", page=True, orange=False)
    if name == "idle":
        p.update(head_dy=0.5 * frame, arm_front=40 + 10 * frame)
    elif name == "hop":
        if frame == 0:
            p.update(hip=(19.0, 31.0), lean=24, thigh_back=-70, knee_back=-110, thigh_front=80, knee_front=120,
                     arm_back=-40, arm_front=60)
        else:
            p.update(hip=(19.0, 25.0), lean=-4, thigh_back=-10, knee_back=-40, thigh_front=10, knee_front=50,
                     arm_back=-150, elbow_back=-20, arm_front=150, elbow_front=20, mouth="o")
    elif name == "aim":
        # Wind-up: the orange held high behind his head.
        p.update(lean=-10, head_dy=-0.5, arm_front=-160, elbow_front=-50, orange=True, mouth="o")
    elif name == "throw":
        if frame == 0:
            p.update(lean=-6, arm_front=-150, elbow_front=-40, orange=True)
        else:
            p.update(lean=18, arm_front=110, elbow_front=10, mouth="o")
    elif name == "dizzy":
        p.update(hip=(19.0, 33.0), lean=-10 + 8 * frame, thigh_back=-80, knee_back=-80, thigh_front=80,
                 knee_front=80, arm_back=-60, arm_front=60, eyes="x", mouth="o", page=False)
    elif name == "run":
        p.update(hip=(18.0, 28.0), lean=55, thigh_back=-60 + 50 * frame, knee_back=-60, thigh_front=40 - 50 * frame,
                 knee_front=60, arm_back=100 - 60 * frame, elbow_back=10, arm_front=40 + 60 * frame, elbow_front=10,
                 page=False, mouth="o")
    return p


def _limb_pair(c: Canvas, root: tuple[float, float], upper: float, lower: float, color: Color,
               upper_len: float, lower_len: float, radius: float, paw: Color) -> tuple[float, float]:
    joint = limb(root, upper, upper_len)
    end = limb(joint, upper - lower, lower_len)
    c.capsule(color, root, joint, radius, OUTLINE, 0.6)
    c.capsule(color, joint, end, radius * 0.85, OUTLINE, 0.6)
    c.circle(paw, end, radius * 0.75, OUTLINE, 0.4)
    return end


def paint_qird(name: str, frame: int) -> pygame.Surface:
    p = _qird_pose(name, frame)
    c = Canvas(QIRD_SIZE, QIRD_SIZE, fringe=OUTLINE)
    hx, hy = p["hip"]
    a = math.radians(p["lean"])
    sx, sy = hx + math.sin(a) * 11, hy - math.cos(a) * 11
    # Far limbs first, in shade.
    _limb_pair(c, (hx - 1, hy), p["thigh_back"], p["knee_back"], FUR_SHADE, 6.5, 6.0, 2.6, FACE_SHADE)
    back_hand = _limb_pair(c, (sx - 1, sy + 1.5), p["arm_back"], p["elbow_back"], FUR_SHADE, 5.5, 5.0, 2.0, FACE_SHADE)
    if p["page"]:
        c.rect(PARCHMENT, (back_hand[0] - 3.5, back_hand[1] - 5, 7, 8), 1, OUTLINE, 0.5)
        c.line(shade(PARCHMENT, -0.3), (back_hand[0] - 2, back_hand[1] - 3), (back_hand[0] + 2, back_hand[1] - 3), 0.4)
        c.line(shade(PARCHMENT, -0.3), (back_hand[0] - 2, back_hand[1] - 1.5), (back_hand[0] + 1.5, back_hand[1] - 1.5), 0.4)
    # Body, then the red waistcoat with its gold edge.
    c.capsule(FUR, (hx, hy), (sx, sy), 6.0, OUTLINE, 0.8)
    c.ellipse(FUR_LIGHT, (hx + math.sin(a) * 5 - 1, hy - math.cos(a) * 5 - 3.5, 5, 7))
    perp = (math.cos(a), math.sin(a))
    vest = [(sx - perp[0] * 5.5, sy - perp[1] * 5.5 + 1), (sx + perp[0] * 1.5, sy + perp[1] * 1.5 + 1),
            (hx + perp[0] * 1.0 + math.sin(a) * 3, hy + perp[1] * 1.0 - math.cos(a) * 3),
            (hx - perp[0] * 6.0 + math.sin(a) * 2, hy - perp[1] * 6.0 - math.cos(a) * 2)]
    c.polygon(VEST, vest, OUTLINE, 0.7)
    c.lines(GOLD, [vest[1], vest[2]], 0.8)
    c.circle(GOLD, ((vest[1][0] + vest[2][0]) / 2, (vest[1][1] + vest[2][1]) / 2), 0.7)
    # Near limbs.
    _limb_pair(c, (hx + 1, hy), p["thigh_front"], p["knee_front"], FUR, 6.5, 6.0, 2.8, FACE)
    front_hand = _limb_pair(c, (sx + 1, sy + 1.5), p["arm_front"], p["elbow_front"], FUR, 5.5, 5.0, 2.1, FACE)
    if p["orange"]:
        c.circle(ORANGE, (front_hand[0], front_hand[1] - 1.5), 2.6, OUTLINE, 0.5)
        c.circle((255, 210, 120), (front_hand[0] - 0.8, front_hand[1] - 2.4), 0.8)
    # Head: round furry crown, pink face, little ears, a fez with a tassel.
    head = (sx + 2.5 + math.sin(a) * 2, sy - 5.5 + p["head_dy"])
    x, y = head
    c.circle(FACE_SHADE, (x - 4.6, y - 0.6), 1.9, OUTLINE, 0.5)
    c.circle(FUR, head, 6.2, OUTLINE, 0.8)
    c.ellipse(FACE, (x - 0.6, y - 3.2, 7.4, 7.6), OUTLINE, 0.6)
    c.line(FUR_SHADE, (x + 0.2, y - 2.4), (x + 6.2, y - 2.6), 0.9)
    if p["eyes"] == "x":
        for ex in (2.6, 5.2):
            c.line(OUTLINE, (x + ex - 0.9, y - 1.8), (x + ex + 0.9, y), 0.5)
            c.line(OUTLINE, (x + ex - 0.9, y), (x + ex + 0.9, y - 1.8), 0.5)
    else:
        for ex in (2.6, 5.2):
            c.circle(OUTLINE, (x + ex, y - 0.9), 0.95)
            c.circle(WHITE, (x + ex - 0.3, y - 1.3), 0.3)
    c.circle(FACE_SHADE, (x + 6.3, y + 1.6), 0.6)
    if p["mouth"] == "o":
        c.ellipse(OUTLINE, (x + 3.6, y + 2.4, 2.2, 2.0))
    else:
        c.lines(OUTLINE, [(x + 2.8, y + 2.8), (x + 4.4, y + 3.6), (x + 6.0, y + 2.6)], 0.5)
    fez = [(x - 3.6, y - 4.4), (x + 3.2, y - 5.8), (x + 2.4, y - 10.4), (x - 2.6, y - 9.8)]
    c.polygon(FEZ, fez, OUTLINE, 0.6)
    c.line(shade(FEZ, 0.25), (x - 2.0, y - 9.4), (x + 1.6, y - 9.9), 0.5)
    c.lines(TASSEL, [(x, y - 10.1), (x - 3.4, y - 9.2), (x - 4.2, y - 6.4)], 0.5)
    return c.finish()


@lru_cache(maxsize=1)
def qird_frames() -> dict[str, tuple[pygame.Surface, ...]]:
    return {name: tuple(paint_qird(name, k) for k in range(count)) for name, (count, _) in QIRD_ANIMATIONS.items()}


@lru_cache(maxsize=4)
def thrown_orange(size: int = 12) -> pygame.Surface:
    c = Canvas(size, size, fringe=OUTLINE)
    r = size / 2
    c.circle(ORANGE, (r, r), r - 1, OUTLINE, 0.7)
    c.circle((255, 200, 110), (r - r * 0.3, r - r * 0.3), r * 0.3)
    c.polygon((70, 140, 60), [(r, 1.2), (r + 2.6, 0.4), (r + 1.2, 2.4)], OUTLINE, 0.3)
    return c.finish()


# --- The brass crow ----------------------------------------------------------------------------------------
BRASS: Color = (204, 160, 74)
BRASS_SHADE: Color = (150, 110, 46)
BRASS_LIGHT: Color = (244, 212, 128)
BRASS_DARK: Color = (104, 72, 34)
RUBY: Color = (214, 38, 62)


def _crow_head(c: Canvas, x: float, y: float, eyes: str = "open") -> None:
    c.circle(BRASS, (x, y), 4.2, OUTLINE, 0.8)
    c.polygon(BRASS_DARK, [(x + 3.2, y - 1.2), (x + 8.4, y + 0.4), (x + 3.4, y + 1.8)], OUTLINE, 0.5)
    if eyes == "x":
        c.line(OUTLINE, (x + 0.4, y - 1.8), (x + 2.2, y), 0.5)
        c.line(OUTLINE, (x + 0.4, y), (x + 2.2, y - 1.8), 0.5)
    else:
        c.circle(BRASS_LIGHT, (x + 1.3, y - 0.9), 1.5, OUTLINE, 0.4)
        c.circle(RUBY, (x + 1.3, y - 0.9), 0.8)
    c.line(BRASS_LIGHT, (x - 2.6, y - 2.2), (x - 0.2, y - 3.4), 0.5)


def paint_crow(surface: pygame.Surface, animation: str, frame: int) -> None:
    c = Canvas(32, 32, fringe=OUTLINE)
    if animation == "hang":
        # Perched: feet at the bottom of the frame, wings folded, tail down.
        bob = frame * 0.7
        c.line(BRASS_DARK, (14, 26), (13, 31), 0.9)
        c.line(BRASS_DARK, (17, 26), (17.5, 31), 0.9)
        c.polygon(BRASS_SHADE, [(9, 21), (2, 27 - bob), (4, 29 - bob), (11, 24)], OUTLINE, 0.6)
        c.ellipse(BRASS, (8, 16 + bob * 0.3, 15, 11), OUTLINE, 0.8)
        c.ellipse(BRASS_SHADE, (9, 18 + bob * 0.3, 10, 7), OUTLINE, 0.5)
        for k in range(3):
            c.line(BRASS_DARK, (10 + k * 2.6, 20 + bob * 0.3), (11.5 + k * 2.6, 23.5 + bob * 0.3), 0.4)
        _crow_head(c, 21.5, 15 + bob * 0.5)
        surface.blit(c.finish(), (0, 0))
        return
    if animation == "squashed":
        c.ellipse(BRASS, (8, 24, 16, 6), OUTLINE, 0.8)
        c.lines(BRASS_LIGHT, [(16, 24), (17, 20), (15, 18), (17.5, 16)], 0.6)  # a spring popped out
        _crow_head(c, 22, 26, "x")
        surface.blit(c.finish(), (0, 0))
        return
    flap = math.sin(frame / 4 * math.tau)
    wing_y = 13 - flap * 9
    for side, color in ((-1, BRASS_SHADE), (1, BRASS)):
        root = (15 + side * 2, 16)
        tip = (15 + side * 13, wing_y + 2)
        feathers = [root, (15 + side * 7, wing_y - 1), tip, (15 + side * 12, wing_y + 5),
                    (15 + side * 9, wing_y + 4.5), (15 + side * 8, wing_y + 7), (15 + side * 4, 19)]
        c.polygon(color, feathers, OUTLINE, 0.7)
        c.line(BRASS_LIGHT, root, (15 + side * 7, wing_y), 0.5)
    c.polygon(BRASS_SHADE, [(8, 17), (1, 15 + flap), (2, 19 + flap), (8, 20)], OUTLINE, 0.6)
    c.ellipse(BRASS, (7, 13, 16, 9), OUTLINE, 0.8)
    _crow_head(c, 23, 15)
    surface.blit(c.finish(), (0, 0))


# --- An arched garden door (doors you enter with UP) -----------------------------------------------------
STONE: Color = (214, 190, 150)
STONE_SHADE: Color = (170, 140, 104)
WOOD: Color = (130, 78, 44)
WOOD_SHADE: Color = (96, 54, 30)
IRON: Color = (60, 50, 50)
TILE_BLUE: Color = (40, 110, 160)


@lru_cache(maxsize=2)
def arch_door() -> pygame.Surface:
    """A horseshoe-arched wooden door in a stone frame, 44x64, midbottom on the ground."""
    w, h = 44, 64
    c = Canvas(w, h, fringe=OUTLINE)
    cx = w / 2
    # Stone frame with a horseshoe arch and a band of blue tiles.
    c.rect(STONE, (2, 20, w - 4, h - 20), 1, OUTLINE, 0.8)
    c.circle(STONE, (cx, 22), 19, OUTLINE, 0.8)
    c.rect(STONE, (3, 20, w - 6, 10))
    for k in range(7):
        a = math.pi + k * math.pi / 6
        c.line(STONE_SHADE, (cx + math.cos(a) * 12, 22 + math.sin(a) * 12), (cx + math.cos(a) * 18, 22 + math.sin(a) * 18), 0.6)
    c.ring(TILE_BLUE, (cx, 22), 15.2, 1.2)
    # The door itself: planks under a horseshoe top.
    c.circle(WOOD, (cx, 23), 11.5, OUTLINE, 0.7)
    c.rect(WOOD, (cx - 11.5, 23, 23, h - 25), 0, OUTLINE, 0.7)
    c.rect(WOOD, (cx - 10.8, 20, 21.6, 6))
    for x in (-6, 0, 6):
        c.line(WOOD_SHADE, (cx + x, 14 if x == 0 else 16), (cx + x, h - 2.5), 0.6)
    for y in (30, 48):
        c.line(IRON, (cx - 11, y), (cx + 11, y), 1.0)
        for x in (-8, 0, 8):
            c.circle(STONE_SHADE, (cx + x, y), 0.7)
    c.circle((236, 196, 84), (cx + 6.5, 39), 1.4, OUTLINE, 0.4)
    # A step of stone.
    c.rect(STONE_SHADE, (0, h - 3, w, 3), 0, OUTLINE, 0.5)
    return c.finish()
