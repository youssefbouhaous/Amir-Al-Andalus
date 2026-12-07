import logging
import os
import sys

import pygame

from core.game import Game

logger = logging.getLogger(__name__)


def main() -> int:
    # Android: deliver the back button to the game (it pauses / goes back)
    # instead of letting it close the app. Ignored on other systems.
    os.environ.setdefault("SDL_ANDROID_TRAP_BACK_BUTTON", "1")
    if hasattr(sys, "getandroidapilevel"):
        # While the music composer thread works, hand the interpreter back to
        # the game loop sooner (default 5 ms) so frames are not held up on a phone.
        sys.setswitchinterval(0.001)
    logging.basicConfig(
        level=logging.INFO, format="%(levelname)s %(name)s: %(message)s"
    )

    # 44.1 kHz stereo 16-bit is what the procedural audio renders; a small
    # buffer keeps sound effects tight with the action.
    pygame.mixer.pre_init(44100, -16, 2, 512)
    # pygame.init() never raises; it reports modules that failed (e.g. no
    # audio device). The game must still run without sound, so just log it.
    _, failed_modules = pygame.init()
    if failed_modules:
        logger.warning("%d pygame module(s) failed to initialise", failed_modules)

    try:
        Game().run()
    except pygame.error as error:
        logger.critical("Pygame error: %s", error)
        return 1
    except KeyboardInterrupt:
        logger.info("Interrupted, shutting down")
    finally:
        pygame.quit()

    return 0


if __name__ == "__main__":
    sys.exit(main())
