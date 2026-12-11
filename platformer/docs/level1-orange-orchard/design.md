# Level 1 redesign: The Orange Orchard

**The problem today.** Level 1 is a flat 200-tile run: three pages lie in the
open, two ponds and a drum, scorpions and jars, then the Moon Troupe. Nothing
asks the player to think, and it looks empty before the boss.

**The idea.** The story already says *the Moon-Clock has drunk the orchard's
water*. So the level is about bringing the water back, the way al-Andalus
watered its gardens: sluices, wells, an underground cistern and a noria
(water-wheel). Each puzzle sends water somewhere, and the water opens the way.
The way to the Moon Troupe opens only when the orchard drinks again.

![The prototype map, drawn with the game's art](map.png)

*The prototype map, drawn with the game's own art (top: the first half of the
orchard; bottom left: the second half; bottom right: the cistern under it). The
pond is drawn full and the noria's seats as fixed steps; in the game the pond
starts dry and the noria still. Figures in plain colours stand in for the new
characters. The source is `prototype_map.py`.*

## The route

| # | Place | Tiles | The puzzle | It teaches | Page |
|---|---|---|---|---|---|
| A | Old Bassal's gate | 0–31 | A garden wall with a cracked doorway | Cracked stone breaks: slide or dash | |
| 1–2 | The dry pond | 32–65 | Drum up the sluice tower, pound the plate, the pond fills | Ground pound; drums | 1 |
| 3–4 | The sundial court | 66–101 | Sun steps, strike the gnomon, moon steps; Qird on the balcony | Sun/moon blocks; slashing oranges back | 0 |
| 5–6 | The well courtyard | 102–131 | The orchard wall can't be climbed; the noria is still; the well | Doors (wells) | |
| 7 | The cistern (under the orchard) | room | Crumbling slabs, bats, a cracked arch, the sluice plate | Everything so far, together | 2 |
| 6 | The noria | 117–125 | It turns now: ride a seat up and over the wall | | |
| 8–9 | The Moon-Clock court | 132–177 | The moon-water veil: only the nightingale's song bursts it | Using the new power | |

The pages, then the power, are on the only road to the boss: you cannot reach
the Moon Troupe without solving all four puzzles. In the game, every page you
find opens the manuscript, and the third (in the cistern) grants the Brass
Nightingale. Its first use is the veil, right before the fight that needs it.

## The prince's moves in level 1

The checker's first run found that **no puzzle mattered**: the prince
wall-climbed the garden wall (tap jump while holding toward a wall climbs any
wall), and from its top one jump, an up-dash and a glide carried him **50 tiles**,
over the pond and into the sundial court. The glide covers about three tiles
sideways for every tile of fall, so any high place skips everything after it.

The story already holds the answer: the glide comes with Zahra's shawl in book
two ("The moon is gone - but the shawl remains"), and book two teaches the
swing and the wall-jump too. Book one simply never locks them. So level 1 locks
**glide, swing and wall-jump** (the level's `locked_moves`; the wall-jump lock is
new) and keeps **dash, slide and ground pound**, which its puzzles teach. With
that, a wall taller than a jump plus an up-dash (about 6.6 tiles) is a real
wall, and a gap wider than a running jump plus a dash (about 7 tiles) is a real
gap. Levels 2–15 are unchanged for now (see the questions).

## Section by section

### A. Old Bassal's gate (tiles 0–31)

The prince starts in the orchard at dawn. **Old Bassal**, the gardener, leans on
his hoe beside a dry irrigation channel:

> "The Moon-Clock has drunk our water, Prince. Open the old sluices and the
> orchard will live."

The coin blocks and the pomegranate are as before; one scorpion. The path ends
at the orchard's garden wall (14 tiles high). Its doorway is bricked with
**cracked sandstone**. Bassal: *"The old stones are tired. Run and press DOWN
to slide through, or DASH."* This teaches the move the cistern needs later, with
nothing at stake.

### 1–2. The dry pond (tiles 32–65)

The pond is **dry**: a 12-tile pit with thorn bushes in the mud and the lily
pads stranded on the bottom. In the middle lies a great closed **lotus**, with
**page 1** glinting inside. The pit is too wide to jump, even from the tower.

On the near bank stands an old **sluice tower** (7 tiles high) with a bronze
**pound plate** on top, too high to jump or dash to. A **drum** sits at its foot. Bassal:
*"That bronze opens the pond's sluice. From above, press DOWN to strike it with
your weight."*

Drum up, ground-pound the plate: water roars out of the tower, the pond fills,
and the lily pads float up into stepping stones (they still dip under your
weight). The lotus rises with them and opens: hop onto it for page 1. A **brass crow** perched in a
cypress on the far bank swoops at you while you hop.

A checkpoint stands on the far bank, past the puzzle.

### 3–4. The sundial court (tiles 66–101)

The Court of the Oranges, around a great **sundial**. A tall hedge closes the
ground path; the only way on is the **balcony** above it (14 tiles up, and too
far from the ledge to reach without the moon steps).

As you come in, **Qird the macaque** drops from an orange tree, snatches **page
0** from its pedestal, and scrambles up to the balcony, chattering.

- **Sun steps** (sun blocks, solid at first) lead up to a stone ledge in the
  middle of the court.
- Above the ledge hangs the **gnomon** (the sun/moon toggle). Strike it from
  below: the sun steps fade and the two **moon steps** become solid, leading
  from the ledge to the balcony.
- If you strike the gnomon too soon (from the ground, or from a sun step), the
  sun steps vanish under you and the ledge is out of reach. A second gnomon,
  low by the court's entrance, lets you set the sun back. No way to get stuck.

On the balcony Qird lobs oranges at you. **Slash an orange in the air and it
flies back at him**: the very trick Rashid the Juggler uses in the boss fight,
taught here first. Three hits (a stomp, a slash, or a returned orange) and Qird
drops page 0 and flees along the treetops, shaking his fist. He'll be back.

The balcony runs on over the hedge and drops into the well courtyard.

### 5–6. The well courtyard and the orchard wall (tiles 102–131)

A checkpoint. Ahead, the **orchard wall**: 10 tiles of stone, no handholds.
Beside it the great **noria** stands still, its dry buckets hanging tipped (no
footing). A sign on it:
*"The noria sleeps. Its water lies below."* Bassal, by the old well: *"My
grandfather's well drinks from the cistern under the orchard."*

Press DOWN on the **well**: the prince climbs inside.

### 7. The cistern of Qurtuba (a room under the orchard)

Arches and columns in the dark, torches, still water channels (deadly, as all
deep water is).

1. A channel too wide to jump, bridged by **crumbling slabs**: keep moving.
2. A pier wall with a **cracked arch**: slide or dash through (the move from
   section A). **Page 2** waits just behind it: the third page, so the
   manuscript's grant ceremony plays here and the **Brass Nightingale** lands
   on the prince's shoulder.
3. A second channel with a one-way ledge above it; **bats** hang from the
   vault over both channels.
4. At the far end, the cistern's **sluice plate**. Pound it: the sluice gate
   lifts, water rushes off toward the surface, and the way out (a doorway up)
   opens.

Leaving by the doorway brings the prince up beside the noria.

### 6 again. The noria (tiles 116–124)

Fed again, the noria creaks and turns. Ride a seat up, step onto the top of the
orchard wall (a brass crow guards it), and drop into the Moon-Clock court.

### 8–9. The Moon-Clock court (tiles 132–177)

A checkpoint, then the court: a hedgehog (it can't be stomped, so slash it), a
ledge-wise scorpion, jars, orange trees.

The arch into the Moon Troupe's arena is sealed by the **moon-water veil**: a
curtain of water held in a false shape by the Moon-Clock's spell. Three
page-shaped slots on the arch glow for the pages you hold. The manuscript's own
words are carved on it: *"Water held by a spell trembles at a true note."*
Press POWER: the nightingale sings, the veil shivers and bursts.

Beyond it, the Moon Troupe's arena (the existing fight, unchanged), then the exit
arch.

The nightingale's song also shakes the orange trees, which drop golden oranges
that turn into coins (as it does today): a small reward for trying the new power
everywhere.

## Fairness

- **No dead ends.** Cracked doorways and the gnomon can always be undone or
  passed; there is a checkpoint after each puzzle (the pond, the court, the
  wall) and every route forward was checked (below).
- **Solved puzzles stay solved.** Today a death rebuilds the world, which would
  dry the pond and stop the noria again. The game will remember the sluices you
  opened (like it remembers pages), so a fall never undoes a puzzle.
- **Hints, never answers.** Bassal says what a thing is for, never what to press
  and where. The signs about buttons stay for the first time a move is needed.

## Checked against the real physics

The prototype map was played by `tools/check_levels.py`, which explores the
level with the game's own player physics, collision, drums, doors, plates,
gates and cracked stone. The new parts were stood in by existing ones (see the
top of `prototype_map.py`), and `check_prototype.py` runs it: from
`platformer/`, with `PYTHONPATH=.` and `ORCHARD_CHECK=1` set (it writes the map
into a `maps/` folder beside itself). The variants below are the switches
`ORCHARD_DRY=1`, `ORCHARD_NO_MOON=1` and `ORCHARD_SHUT=qanat`.

Reachable is not enough: each puzzle must also be **necessary**. So the map was
checked once solved, and once with each puzzle left unsolved:

| Puzzle left unsolved | Result |
|---|---|
| None (control) | Goal reached; pages 3/3; checkpoints 3/3; no soft-locks |
| The pond stays dry | Stuck before the pond (tile 41); the drum and plate are still reachable |
| The gnomon is never struck | Stuck under the balcony (tile 98); page 0 out of reach |
| The cistern's sluice stays shut | The orchard wall can't be crossed |

The sundial was also played in the real game (sun and moon blocks are not
modelled by the checker): from the ledge, strike the gnomon, then moon step,
moon step, balcony.

Two checker fixes came out of this (in `check_prototype.py`): burst cracked
stone now stays burst between moves (it closed again around the prince and
pushed him into the ground), and the worker pool now runs on Windows.

## The new characters

### Old Bassal, the gardener (friendly, recurring)

An old Andalusi gardener (named after Ibn Bassal, the 11th-century agronomist of
Toledo who wrote the book on watering gardens). White turban, olive robe, a
hoe over his shoulder, a clay watering jug. He stands where a puzzle starts and
says, in a speech bubble like the signs, what a thing is for. His lines change
once the puzzle is solved ("The pond drinks again!").

He recurs: he knows the old waterworks of al-Andalus (the aqueduct in level 4,
the cistern in level 13), so he turns up wherever water is the puzzle.

### Qird, the macaque (rival thief, recurring)

A Barbary macaque from Jabal Tariq (Gibraltar) in a tiny red waistcoat and fez,
the Moon Troupe's pickpocket. Quick, cheeky, never truly beaten: when hit three
times he drops what he stole and runs off.

- **Level 1:** steals page 0, lobs oranges from the balcony (slash them back).
- **Later:** pinches coins from the rooftops of the Amber Market (level 2), steals
  a key in the library (level 3), rides the Wind Caravan's camels (level 8). In
  the last chapter, ignored by the troupe, he changes sides and opens a secret
  door to the Ifrit's Crown.

### Brass crows (enemy, recurring)

The Moon-Clock's clockwork crows, gilded and ticking. They perch on trees and
walls; when the prince passes below, they dive in an arc and flap back to their
perch. Stomp or slash them; the nightingale's song knocks them out of the air.
They build on the bat's swoop, with new art and a perch.

### Harder enemies in level 1

Scorpions, hopping jars, a hedgehog (slash, don't stomp), three brass crows, bats
in the cistern, and Qird. Still a first level, but each one asks for a different
answer.

## The Phoenix (later: a boss of its own)

**Where:** level 6, *The Starlit Summit*, the end of the first part of the
journey. The night sky there makes its fire glow brightest. (Level 14, just
before the Ifrit, is the alternative, but two fire bosses in a row would feel
alike.)

**Who:** al-ʿAnqāʾ, the bird of legend, which the Ifrit has caught and set
against the prince.

**How it looks:** wings patterned like zellige tilework in gold and turquoise;
long tail feathers that flow like the prince's scarf (the same ribbon
physics); layered glow and light from the lighting pass; trails of embers;
flames that change from crimson, to gold, to white-blue with each rebirth; a
burst of light and a ring of fire when it is reborn.

**The fight:** three lives. It swoops and drops burning feathers that stand in the
ground as brief pillars of flame; it lands on a perch to preen, and then its
tail is in reach. Each time it falls it becomes an ash egg in its nest, and the
prince has a few seconds to pour water on it (the summit's own sluices, a callback
to level 1) before it hatches stronger.

This deserves its own design pass once level 1 is built.

## What has to be built

In pygame first (the levels are authored in `tools/levels/campaign.py`), then
ported to Godot with golden traces, as the rest of the game was.

| Part | What it is | Size |
|---|---|---|
| The new map | `orchard()` rewritten from `prototype_map.py`, the cistern as a room | Medium |
| Sluice pool | Water that fills to a level when its plate's group opens; lily pads ride it | Medium |
| Turning noria | A wheel that stays still until its group opens, then spins up; still, its seats give no footing | Small |
| Wall-jump lock | `locked_moves` learns "walljump"; level 1 locks glide, swing and wall-jump | Small |
| Moon-water veil | A solid curtain that bursts on the song; page slots on the arch | Medium |
| Old Bassal | A sign that is a person: sprite, idle animation, lines that change | Medium |
| Qird | Steals, climbs, throws oranges (Rashid's), drops the page, flees | Large |
| Brass crows | The bat's swoop with a perch and new art | Small–medium |
| Solved puzzles persist | The session remembers opened sluices, like pages | Small |
| The Moon Troupe's place | The catalog's arena position for the new map | Small |
| Level checker | Burst cracked stone stays burst between moves; a Windows worker pool | Small |
| Godot | The same parts, the map re-baked, traces for each | Large |

Suggested order: the map and the sluice pool and noria first (the level is
playable with signs for Bassal), then the veil, then the characters, then the
Godot port.

## Questions

1. Locking glide, swing and wall-jump in level 1 is what makes the puzzles
   work. Should book one go further and hand the moves out gradually (for
   example the wall-jump in level 2, the swing in level 4, the glide at the end
   of book one), so every level can have real puzzles?
2. Should the pages be required (as designed: no veil without the song), or
   should the veil also break the hard way (for example with three slashes),
   so the Moon Troupe can still be fought without the power?
3. Is Old Bassal's real-history name right for the game, or should he be fully
   invented?
4. Level 6 for the Phoenix, or level 14?

## As built (pygame, branch `orchard-puzzles`)

Built as designed, with these changes found while play-testing:

- **Qird's oranges knock, they don't wound.** A small prince dies from any hit,
  so an orange only shoves him back (the game's existing `shove`). It can still
  knock him off the balcony. Qird shows the orange for half a second before he
  throws, and he only throws at a prince on or near his balcony.
- **Brass crows perch in the orange trees** (sections A, C and G). A crow on a
  ledge high above the prince never noticed him, and one on the brick row dived
  into the bricks. A crow flaps up off its perch, dives once, and flies home.
- **The well courtyard is 28 tiles wide** (not 30), so level 1 (228 tiles) is no
  longer the same width as level 2. The Moon Troupe's anchor is column 168.
- **No bats in the cistern.** Level 1 is a day level; a scorpion and a hedgehog
  guard it instead.
- **The court wall over the veil** (rows 4–14) is permanent, so the troupe's
  arena starts at the same place whether the veil is burst or not.
- **Up-doors get a picture.** Doors are invisible warps, so the garden gate, the
  cistern's exit and the noria-side door are drawn as horseshoe-arched doors.
- **The lotus page sits lower**, so a prince standing on the lotus takes it.

The level checker now knows the new parts: sun/moon switch blocks (which set
is solid is part of each place), sluice pools, norias, the veil (open once
every page is found), Qird's page (reaching his ground), burst cracked stone,
and a Windows worker pool. `python -m tools.check_levels level1` gives: goal
reached, pages 3/3, checkpoints 3/3, no soft-locks. With any one puzzle left
unsolved (pond, cistern sluice, veil, gnomon), the goal can't be reached.

`tests/test_orchard_puzzles.py` plays each puzzle in the real game.
`in_game.png` shows each section.
