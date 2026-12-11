"""Run tools/check_levels on the prototype with a Windows worker pool (spawn, not fork).

One fix on top of the checker, made here at module level so that the spawned
workers (which re-import this file) get it too: the checker resets the world
before every move, which closes burst cracked stone again - so a prince who
stopped inside a cracked doorway is placed inside solid stone and pushed down
into the ground. In the game, burst stone stays open. So stone the prince is
standing in counts as already burst.
"""
import sys
from pathlib import Path

from tools import check_levels
from world.collision_map import TileCollision

_place = check_levels.Explorer._place  # noqa: SLF001


def _place_in_burst_stone(self, node, vx):  # noqa: ANN001, ANN202
    _place(self, node, vx)
    world = self.world
    body = self.player.rect
    for cell, block in list(world.blocks.items()):
        if type(block).__name__ == "CrackedBlock" and block.rect.colliderect(body):
            world.blocks.pop(cell, None)
            world.collision.set(*cell, TileCollision.EMPTY)


check_levels.Explorer._place = _place_in_burst_stone  # noqa: SLF001

# "walljump" in locked_moves (the new lock the redesign needs): stand it in by
# giving the prince no wall coyote time, so a wall jump never fires.
_init = check_levels.Explorer.__init__


def _init_walljump_lock(self, *args, **kwargs):  # noqa: ANN001, ANN202
    import dataclasses

    _init(self, *args, **kwargs)
    player = self.world.player
    if "walljump" in player.locked_moves:
        player.physics = dataclasses.replace(player.physics, wall_coyote_time=0.0)


check_levels.Explorer.__init__ = _init_walljump_lock


def spawn_pool(file_name, maps_dir, open_groups):  # noqa: ANN001, ANN202
    import multiprocessing

    context = multiprocessing.get_context("spawn")
    return context.Pool(check_levels.WORKERS, initializer=check_levels._init_worker,  # noqa: SLF001
                        initargs=(file_name, maps_dir, open_groups))


check_levels._pool = spawn_pool  # noqa: SLF001

# ORCHARD_SHUT=pond,qanat: those groups never open (their plate is never pressed).
import os  # noqa: E402

_SHUT = {g for g in os.environ.get("ORCHARD_SHUT", "").split(",") if g}
_bfs = check_levels.Explorer._bfs  # noqa: SLF001


def _bfs_shut(self, start, verbose):  # noqa: ANN001, ANN202
    self.open_groups -= _SHUT
    return _bfs(self, start, verbose)


check_levels.Explorer._bfs = _bfs_shut  # noqa: SLF001


def main() -> int:
    import pygame

    from tools.level_format import TILESET_FILE, TILESET_IMAGE, build_level, write_tileset_image, write_tileset_tsx, write_xml

    here = Path(__file__).parent
    sys.path.insert(0, str(here))
    import prototype_map as proto

    maps = here / "maps"
    images = here / "images"
    maps.mkdir(exist_ok=True)
    images.mkdir(exist_ok=True)
    pygame.init()
    pygame.display.set_mode((1, 1))
    write_tileset_image(images / TILESET_IMAGE)
    write_tileset_tsx(maps / TILESET_FILE, f"../images/{TILESET_IMAGE}")
    write_xml(build_level(proto.LEVEL), maps / proto.LEVEL.file_name)
    if "--write-only" in sys.argv:
        return 0
    ok = check_levels.check(proto.LEVEL.file_name, maps, verbose=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
