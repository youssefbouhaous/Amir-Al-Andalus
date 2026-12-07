"""Render the Android launcher icon from the game's own art.

    python -m tools.build_android_art

Writes android/icon.png: the HUD medallion with the prince's portrait. It is
also the loading screen (buildozer.spec, on the medallion's dark purple).
"""

import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from core import settings

OUT = settings.PROJECT_ROOT / "android"
SIZE = 512
PORTRAIT_PIXELS = 48     # drawn small, then enlarged in whole pixels like the game


def main() -> int:
    pygame.display.init()
    pygame.display.set_mode((1, 1))
    from rendering.art import prince
    from ui.hud import _medallion

    icon = pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)
    medallion = _medallion(SIZE - 8)
    icon.blit(medallion, medallion.get_rect(center=(SIZE // 2, SIZE // 2)))
    portrait = prince.portrait(prince.PRINCE_PALETTE, PORTRAIT_PIXELS)
    portrait = pygame.transform.scale_by(portrait, 6)
    icon.blit(portrait, portrait.get_rect(center=(SIZE // 2, SIZE // 2)))
    OUT.mkdir(exist_ok=True)
    pygame.image.save(icon, str(OUT / "icon.png"))
    pygame.quit()
    print(f"Wrote {OUT / 'icon.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
