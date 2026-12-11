"""Level 1 - The Orange Orchard: the water the Moon-Clock stole.

The orchard is dry: the Moon Troupe's clock has drunk its water. Old Bassal,
the gardener, asks the prince to open the old sluices. Each section is a
small puzzle, and the way to the Moon Troupe only opens once they are solved:

A. Bassal's gate. The garden wall, with a cracked doorway (slide or dash).
C. The dry pond. A thorny pit, too wide to jump. The spring drum throws the
   prince onto the sluice tower; a pound on its bronze plate fills the pond,
   the lily pads float up, and page 2 rises in the great lotus.
D. The sundial court. Sun steps lead to a ledge under the gnomon; strike it
   from below and the moon steps appear, up to the balcony. Qird the macaque
   keeps page 1 there and pelts the prince with oranges (slash one back!).
E. The well courtyard. The orchard wall is too tall to climb; the noria
   beside it is dry and still. The well leads down to...
F. ...the cistern, with page 3 and the bronze plate that sends the water
   back to the noria. It turns, and carries the prince over the wall.
G. The Moon-Clock court. A veil of water held in a false shape bars the
   arena; only the brass nightingale (all three pages) can sing it away.
   A garden gate leads back to the start, for pages left behind.

The prince doesn't have glide, swing or wall-jump yet (they would fly over
every puzzle), and puzzles solved before a fall stay solved. Pages are
counted from 1 here; the map's indexes are 0 (Qird), 1 (lotus), 2 (cistern).
"""

from tools.level_format import LevelDef, O, Obj, Segment, Terrain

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

    def bassal(self, x: int, text: str, solved_text: str = "", solved_group: str = "") -> None:
        self.obj(x, GROUND - 1, O("gardener", text=text, solved_text=solved_text, solved_group=solved_group))

    def crow(self, x: int, y: int) -> None:
        """A brass crow perched on whatever is under cell (x, y)."""
        self.obj(x, y, Obj("enemy", props={"kind": "crow"}))

    def tree(self, x: int, size: int = 2) -> None:
        self.obj(x, GROUND - 1, O("decor", style="orange_tree", size=size))

    def segment(self, room: bool = False) -> Segment:
        return Segment(["".join(r) for r in self.rows], objects=self.objects, backdrops=self.backdrops, room=room)


# --- A. Bassal's gate: the garden wall with a cracked doorway ---------------------------------------------
a = Grid(32)
a.put(2, 21, "@")
a.obj(4, 21, O("arch_door"))                       # the garden gate from the Moon-Clock court arrives here
a.obj(4, 21, O("door", w=1, name="garden_arrive"))
a.bassal(7, "Old Bassal: The Moon-Clock has drunk our water, Prince.\n"
            "Open the old sluices, and the orchard will live.")
a.sign(13, "X / J / Shift: slash!\nYou can attack without a power-up.\nHold jump to leap farther.")
a.put(11, 17, "?BPB?")
a.put(11, 14, "CCC")
a.put(15, 21, "w")
a.sign(19, "The old stones are tired.\nRun, then press DOWN to SLIDE through -\nor C, L or Ctrl to DASH.")
a.box(23, 8, 2, 11, "|")      # the garden wall, rows 8-18
a.box(23, 19, 2, 3, "Z")      # its cracked doorway, rows 19-21

a.put(27, 20, "C.C")
a.tree(28)
a.crow(28, 18)                # brass crows perch in the orange trees

# --- C. The dry pond: drum -> sluice tower -> pound the bronze -> the pond fills ---------------------------
c = Grid(34)
c.bassal(1, "Old Bassal: That bronze plate opens the pond's sluice.\nIn the air, press DOWN to POUND it.",
         "Old Bassal: The pond drinks again!\nAnd see - something gleams in the great lotus.", "pond")
c.put(4, 21, "o")             # the spring drum
c.box(6, 15, 3, 7, "|")       # the sluice tower, 7 tall: the drum's work, not a jump
c.obj(7, 14, O("pound_plate", group="pond"))
c.box(10, GROUND, 12, H - GROUND, ".")              # the pond: a thorny pit until it fills
c.obj(10, GROUND, O("sluice_pool", w=12, h=H - GROUND, group="pond", bed=3))
for left in (10.5, 12.5, 17.5, 19.5):               # pads stranded in the mud float up as it fills
    c.obj(left, 21.25, O("lily_pad", w=2))
c.obj(15, 21.25, O("lily_pad", w=2, flower=True))   # the great lotus...
c.obj(15.5, 20.25, O("page", index=1))              # ...holds a page (it shows once the pond is full)
c.put(26, 21, "K")
c.tree(28)
c.crow(28, 18)
c.put(31, 21, "j")

# --- D. The sundial court: sun steps, the gnomon, moon steps, the balcony, Qird ----------------------------
d = Grid(36)
d.sign(1, "The sundial rules this court.\nStrike its gnomon from below,\nand shade becomes stone.")
d.put(4, 19, "UU")            # sun steps (solid at first)
d.put(8, 16, "UU")
d.box(12, 14, 3, 1, "|")      # stone ledge, top at row 14
d.put(12, 10, "T")            # the gnomon (sun/moon toggle), over the ledge's left end
d.put(17, 12, "OO")           # moon steps (solid after the toggle)
d.put(20, 10, "OO")
d.put(1, 18, "T")             # a second gnomon, from the ground: undo a toggle made too soon
d.box(24, 8, 12, 1, "#")      # the balcony, row 8: 10 across and 6 up from the ledge
d.box(33, 9, 3, 13, "|")      # the hedge under it: no way through on the ground
d.obj(24, 6, O("qird", w=12, h=2, group="qird", page=0))   # Qird keeps page 1 on the balcony
d.put(26, 6, "C.C.C")
d.put(6, 21, "w")
d.put(20, 21, "CCC")
d.obj(26, 21, O("decor", style="fountain"))

# --- E. The well courtyard: the well, the dry noria, the orchard wall --------------------------------------
e = Grid(28)
e.box(0, 8, 2, 1, "#")        # the balcony's end
e.put(2, 21, "K")
e.bassal(4, "Old Bassal: The noria is dry. My grandfather's well\nreaches the old cistern under the orchard.\n"
            "Press DOWN on the well to climb inside.",
         "Old Bassal: The noria turns again!\nRide a bucket up over the orchard wall.", "qanat")
e.put(6, GROUND, "[]")
e.box(6, GROUND + 1, 1, H - GROUND - 1, "{")
e.box(7, GROUND + 1, 1, H - GROUND - 1, "}")
e.obj(6, 21, O("door", w=2, name="well", target_door="cistern_arrive"))
e.obj(10, 21, O("arch_door"))
e.obj(10, 21, O("door", w=1, name="noria_side", target_door="cistern_exit", enter="up"))
# The noria (radius 4 tiles, centre at x 15.5, row 17.5): its wall side rises.
e.obj(11.5, 13.5, O("noria", w=8, h=8, group="qanat", speed=-30, seats=4))
e.box(21, 12, 3, 10, "|")     # the orchard wall, rows 12-21: 10 tiles, beyond jump + up-dash
e.put(25, 19, "C.C")

# --- G. The Moon-Clock court: the veil, the arena, the exit -------------------------------------------------
g = Grid(56)
g.put(2, 21, "K")
g.obj(4, 21, O("arch_door"))
g.obj(4, 21, O("door", w=1, name="garden_gate", target_door="garden_arrive", enter="up"))
g.sign(6, "The garden gate: press UP\nto go back to the orchard's start.")
g.tree(10)
g.crow(10, 18)
g.put(13, 21, "h")
g.put(15, 17, "C.C.C")
g.box(15, 19, 4, 1, "=")
g.sign(19, "A veil of water held by a false spell.\nThree pages wake the brass nightingale:\nits true note will break it.")
g.box(22, 4, 2, 11, "|")      # the court wall, rows 4-14 (a fixed left edge for the arena)
g.obj(22, 15, O("moon_veil", w=2, h=7, group="veil"))     # rows 15-21
g.tree(27)
g.put(51, 21, "G")            # the arena runs from x 24 to the gate (the Moon Troupe's anchor is x 38)

# --- F. The cistern of Qurtuba (a room under the well) ------------------------------------------------------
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
f.put(17, 20, "e")
f.put(25, 20, "h")
f.sign(33, "The qanat's sluice. Its water\nonce turned the noria above.")
f.obj(35, 20, O("pound_plate", group="qanat"))
f.obj(37, 18, O("gate", w=1, h=3, group="qanat"))
f.obj(38, 20, O("arch_door"))
f.obj(38, 20, O("door", w=1, name="cistern_exit", target_door="noria_side", enter="up"))
f.obj(6, 20, O("decor", style="torch"))
f.obj(26, 20, O("decor", style="torch"))
f.backdrops.append((2, 6, 38, 15, "cistern"))

# Where the Moon Troupe stands (jazari/catalog.py): column and floor row.
TROUPE_ANCHOR = (32 + 34 + 36 + 28 + 38, GROUND)


def orange_orchard() -> LevelDef:
    return LevelDef(
        file_name="level1.tmx",
        name="The Orange Orchard",
        subtitle="The water the Moon-Clock stole",
        theme="garden",
        music="dawn",
        next_level="level2.tmx",
        segments=[a.segment(), c.segment(), d.segment(), e.segment(), g.segment(), f.segment(room=True)],
        terrain=Terrain(),
        # Glide, swing and wall-jump come later in the story; here they would fly over every puzzle.
        properties={"par_time": 240, "difficulty": 1, "locked_moves": "glide,swing,walljump",
                    "remember_solved": True},
        legend=LEGEND,
        seed=37,
        height=H,
    )
