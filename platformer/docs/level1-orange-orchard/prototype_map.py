"""Prototype of the redesigned level 1 (The Orange Orchard), for the reachability checker.

New parts are stood in by existing ones the checker understands:
- the pond's sluice (pound plate fills the pond) -> a portcullis (group "pond") at the pond's
  edge that the plate opens; the pond is drawn already full, lily pads afloat.
- the noria that turns once the cistern's sluice is open -> its seats as fixed steps behind a
  portcullis (group "qanat") that the cistern's plate opens.
- Qird the macaque runs off with page 0 to the sundial balcony -> page 0 sits on the balcony.
- the moon-water veil the nightingale's song bursts -> left out (always open).
- Old Bassal the gardener -> signs.
"""

import os

from tools.level_format import LevelDef, O, Segment, Terrain

# The checker keeps sun/moon blocks as the map starts them: for it, the moon steps are ledges.
MOON = "=" if os.environ.get("ORCHARD_CHECK") else "O"
# Check variants: a puzzle left unsolved must block the way.
if os.environ.get("ORCHARD_NO_MOON"):
    MOON = "."
DRY = bool(os.environ.get("ORCHARD_DRY"))  # the pond as a 12-tile pit, no pads, no stand-in gate

H = 26
GROUND = 22
LEGEND = {"[": "pipe_top_left", "]": "pipe_top_right", "{": "pipe_left", "}": "pipe_right", "Z": O("cracked")}


class Grid:
    def __init__(self, width: int, ground: int | None = GROUND, fill: str = "#") -> None:
        self.w = width
        self.rows = [["."] * width for _ in range(H)]
        self.objects: list = []
        self.backdrops: list = []
        if ground is not None:
            self.box(0, ground, width, H - ground, fill)

    def box(self, x: int, y: int, w: int, h: int, ch: str) -> None:
        for row in range(y, y + h):
            for col in range(x, x + w):
                self.rows[row][col] = ch

    def put(self, x: int, y: int, text: str) -> None:
        for i, ch in enumerate(text):
            self.rows[y][x + i] = ch

    def obj(self, x: float, y: float, o) -> None:  # noqa: ANN001
        self.objects.append((x, y, o))

    def sign(self, x: int, text: str, y: int = GROUND - 1) -> None:
        self.obj(x, y, O("sign", text=text))

    def segment(self, room: bool = False) -> Segment:
        return Segment(["".join(r) for r in self.rows], objects=self.objects, backdrops=self.backdrops, room=room)


# --- A. Bassal's gate: the garden wall with a cracked doorway (teaches cracked stone) ---------
a = Grid(32)
a.put(3, 21, "@")
a.sign(6, "Old Bassal: The Moon-Clock has drunk our water, Prince.\nOpen the old sluices and the orchard will live.")
a.put(11, 17, "?BPB?")
a.put(11, 14, "CCC")
a.put(15, 21, "w")
a.sign(19, "Old Bassal: The old stones are tired.\nRun and press DOWN to slide through - or DASH.")
a.box(23, 8, 2, 11, "|")      # the garden wall, rows 8-18
a.box(23, 19, 2, 3, "Z")      # its cracked doorway, rows 19-21
a.put(27, 20, "C.C")
a.obj(28, 21, O("decor", style="orange_tree", size=2))

# --- C. The dry pond: drum -> sluice tower -> pound the bronze -> the pond fills -------------
c = Grid(34)
c.sign(1, "Old Bassal: That bronze plate opens the pond's sluice.\nFrom above, press DOWN to strike it with your weight.")
c.put(4, 21, "o")             # drum
c.box(6, 15, 3, 7, "|")       # sluice tower, top at row 15 (7 tiles: the drum, not a jump)
c.obj(7, 14, O("pound_plate", group="pond"))
c.box(10, GROUND, 12, H - GROUND, "~")             # the pond (drawn full; dry, it is a thorny pit)
if not DRY:
    # The pads float up as the pond fills; page 1 rides up in the great lotus.
    for left in (10.5, 12.5, 17.5, 19.5):
        c.obj(left, 21.25, O("lily_pad", w=2))
    c.obj(15, 21.25, O("lily_pad", w=2, flower=True))
    c.obj(15.5, 19.25, O("page", index=1))
c.put(26, 21, "K")
c.put(30, 21, "j")
c.obj(24, 21, O("decor", style="koi", span=80))

# --- D. The sundial court: sun stairs, the gnomon, moon stairs, the balcony ------------------
d = Grid(36)
d.sign(1, "Old Bassal: The sundial rules this court.\nStrike it from below and shade becomes stone.")
d.put(4, 19, "UU")            # sun steps (solid at first)
d.put(8, 16, "UU")
d.box(12, 14, 3, 1, "|")      # stone ledge, top at row 14
d.put(12, 10, "T")            # the gnomon (sun/moon toggle), over the ledge's left end
d.put(17, 12, MOON * 2)       # moon steps (solid after the toggle)
d.put(20, 10, MOON * 2)
d.put(1, 18, "T")             # a second gnomon, from the ground: undo a toggle made too soon
d.box(24, 8, 12, 1, "#")      # the balcony, row 8: 10 across and 6 up from the ledge
d.box(33, 9, 3, 13, "|")      # the hedge under it: no way through on the ground
d.obj(30, 7, O("page", index=0))   # Qird drops page 0 here
d.put(26, 6, "C.C.C")
d.put(6, 21, "w")
d.put(20, 21, "CCC")
d.obj(26, 21, O("decor", style="fountain"))

# --- E. The well courtyard: the well, the dry noria, the orchard wall -------------------------
e = Grid(30)
e.box(0, 8, 2, 1, "#")        # the balcony's end
e.put(3, 21, "K")
e.put(8, GROUND, "[]")
e.box(8, GROUND + 1, 2, H - GROUND - 1, "{")
for row in range(GROUND + 1, H):
    e.rows[row][9] = "}"
e.obj(8, 21, O("door", w=2, name="well", target_door="cistern_arrive"))
e.sign(5, "Old Bassal: My grandfather's well drinks from\nthe old cistern under the orchard.")
e.obj(13, 21, O("door", w=1, name="noria_side", target_door="cistern_exit", enter="up"))
e.obj(17, 9, O("gate", w=1, h=13, group="qanat"))  # stand-in: the noria is still
# Stand-in for the turning noria: its seats as steps (the checker freezes moving platforms).
e.put(18, 19, "==")
e.put(19, 16, "==")
e.put(18, 13, "==")
e.box(21, 12, 3, 10, "|")     # the orchard wall, rows 12-21: 10 tiles, beyond jump + up-dash
e.sign(15, "The noria sleeps. Its water lies below.", y=21)

# --- G. The Moon-Clock court: the veil (song), the arena, the exit -----------------------------
g = Grid(46)
g.put(3, 21, "K")
g.put(8, 21, "h")
g.put(12, 21, "e")
g.put(15, 17, "C.C.C")
g.box(16, 19, 4, 1, "=")
g.sign(19, "The Moon-Clock's veil: water held by a false spell.\nIt trembles at a true note.")
g.put(42, 21, "G")
g.obj(25, 21, O("decor", style="orange_tree", size=2))

# --- F. The cistern of Qurtuba (a room under the well) -----------------------------------------
f = Grid(42, ground=None)
f.box(0, 0, 42, 6, "#")
f.box(0, 6, 2, 20, "#")
f.box(40, 6, 2, 20, "#")
f.box(2, 21, 38, 5, "#")
f.obj(3, 20, O("door", w=1, name="cistern_arrive"))
f.box(10, 21, 5, 4, "~")      # first channel, crumbling slabs over it
f.put(10, 18, "XXXXX")
f.box(20, 6, 2, 11, "|")      # a pier wall with a cracked arch, rows 17-20
f.box(20, 17, 2, 4, "Z")
f.obj(24, 19, O("page", index=2))
f.box(27, 21, 6, 4, "~")      # second channel, a ledge above it
f.box(28, 18, 4, 1, "=")
f.put(29, 8, "b")
f.put(16, 8, "b")
f.obj(35, 20, O("pound_plate", group="qanat"))
f.obj(37, 18, O("gate", w=1, h=3, group="qanat"))
f.obj(38, 20, O("door", w=1, name="cistern_exit", target_door="noria_side", enter="up"))
f.obj(6, 20, O("decor", style="torch"))
f.obj(26, 20, O("decor", style="torch"))
f.backdrops.append((2, 6, 38, 15, "cistern"))

LEVEL = LevelDef(
    file_name="orchard_check.tmx" if os.environ.get("ORCHARD_CHECK") else "orchard_proto.tmx",
    name="The Orange Orchard",
    subtitle="The water the Moon-Clock stole",
    theme="garden",
    music="dawn",
    next_level="level2.tmx",
    segments=[a.segment(), c.segment(), d.segment(), e.segment(), g.segment(), f.segment(room=True)],
    terrain=Terrain(),
    # Book one's first level: glide, swing and wall-jump come later in the story.
    properties={"par_time": 240, "difficulty": 1, "locked_moves": "glide,swing,walljump"},
    legend=LEGEND,
    seed=37,
    height=H,
)
