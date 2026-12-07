"""On-screen touch controls feed the same actions as the keyboard."""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from core.input import Action, InputState
from core.touch import BUTTONS, PAD_CENTER, PAUSE_BUTTON, TouchControls, pad_directions


def frame(x, y):
    return (x, y)  # tests pass frame pixels straight through


def finger(kind, finger_id, pos):
    return pygame.event.Event(kind, touch_id=1, finger_id=finger_id, x=pos[0], y=pos[1], dx=0, dy=0)


class TouchControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_pad_directions(self):
        cx, cy = PAD_CENTER
        self.assertEqual(pad_directions((cx + 50, cy)), {Action.RIGHT})
        self.assertEqual(pad_directions((cx - 50, cy + 10)), {Action.LEFT})
        self.assertEqual(pad_directions((cx, cy + 50)), {Action.DOWN})
        self.assertEqual(pad_directions((cx + 2, cy - 3)), set())
        # Running with the thumb a little low does not crouch.
        self.assertNotIn(Action.DOWN, pad_directions((cx + 60, cy + 25)))

    def test_buttons_hold_and_release_like_keys(self):
        touch = TouchControls(always_visible=True)
        inputs = InputState()
        jump = next(b for b in BUTTONS if b.action is Action.JUMP)

        events = [finger(pygame.FINGERDOWN, 1, jump.center)]
        touch.update(events, frame, play=True)
        inputs.begin_frame(events, touch.held, touch.pressed)
        self.assertTrue(inputs.was_pressed(Action.JUMP))
        self.assertTrue(inputs.is_held(Action.JUMP))

        touch.update([], frame, play=True)
        inputs.begin_frame([], touch.held, touch.pressed)
        self.assertFalse(inputs.was_pressed(Action.JUMP))
        self.assertTrue(inputs.is_held(Action.JUMP))

        events = [finger(pygame.FINGERUP, 1, jump.center)]
        touch.update(events, frame, play=True)
        inputs.begin_frame(events, touch.held, touch.pressed)
        self.assertTrue(inputs.was_released(Action.JUMP))
        self.assertFalse(inputs.is_held(Action.JUMP))

    def test_quick_tap_still_presses(self):
        touch = TouchControls(always_visible=True)
        inputs = InputState()
        events = [finger(pygame.FINGERDOWN, 1, PAUSE_BUTTON.center),
                  finger(pygame.FINGERUP, 1, PAUSE_BUTTON.center)]
        touch.update(events, frame, play=True)
        inputs.begin_frame(events, touch.held, touch.pressed)
        self.assertTrue(inputs.was_pressed(Action.PAUSE))

    def test_two_thumbs_run_and_jump(self):
        touch = TouchControls(always_visible=True)
        jump = next(b for b in BUTTONS if b.action is Action.JUMP)
        events = [finger(pygame.FINGERDOWN, 1, (PAD_CENTER[0] + 50, PAD_CENTER[1])),
                  finger(pygame.FINGERDOWN, 2, jump.center)]
        touch.update(events, frame, play=True)
        self.assertEqual(touch.held, {Action.RIGHT, Action.JUMP})
        # Sliding the thumb across the pad changes direction.
        touch.update([finger(pygame.FINGERMOTION, 1, (PAD_CENTER[0] - 50, PAD_CENTER[1]))], frame, play=True)
        self.assertEqual(touch.held, {Action.LEFT, Action.JUMP})

    def test_menus_hold_nothing(self):
        touch = TouchControls(always_visible=True)
        jump = next(b for b in BUTTONS if b.action is Action.JUMP)
        touch.update([finger(pygame.FINGERDOWN, 1, jump.center)], frame, play=False)
        self.assertEqual(touch.held, set())
        self.assertTrue(touch.tapped)
        self.assertFalse(touch.visible)


if __name__ == "__main__":
    unittest.main()
