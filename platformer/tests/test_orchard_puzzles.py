"""Level 1's puzzles, played in the real game: the sluice pond, the noria, the
sundial, Qird, the Moon-Clock's veil, the brass crows, and puzzles that stay
solved after a fall.

Run with: python -m unittest tests.test_orchard_puzzles -v
(tools/check_levels.py level1 proves the whole level can be finished.)
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame

from core import settings
from core.assets import AssetManager
from core.events import EventType, GameEvent
from core.session import GameSession
from entities.player_controller import PlayerIntent
from jazari.catalog import install
from rendering.sprite_library import SpriteLibrary
from world.collision_map import TileCollision
from world.level_loader import LevelLoader
from world.world_builder import build_world

T = 32
DT = 1 / 120
# Where each section of tools/levels/orange_orchard.py starts (tile columns).
A, C, D, E, G, F = 0, 32, 66, 102, 130, 186


class OrchardPuzzleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        pygame.font.init()
        cls.assets = AssetManager(settings.ASSETS_DIR)
        cls.sprites = SpriteLibrary(cls.assets)
        cls.level = LevelLoader(settings.MAPS_DIR).load("level1.tmx")

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    # --- helpers ------------------------------------------------------------------------------------------
    def make(self, pages=(), open_groups=()):
        world = build_world(self.level, self.sprites, self.assets, found_pages=set(pages), open_groups=open_groups)
        install(world, self.level, self.assets, set(pages), False, 0)
        self.events = []
        return world

    def step(self, world, intent=None, seconds=DT):
        view = pygame.Rect(0, 0, settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        for _ in range(max(1, round(seconds / DT))):
            view.center = (round(world.player.body.centerx), round(world.player.body.centery))
            world.player.intent = intent or PlayerIntent()
            world.update(DT, view)
            self.events += world.events.drain()

    def had(self, kind, value=None):
        return any(e.type == kind and (value is None or e.value == value) for e in self.events)

    @staticmethod
    def prop(world, name):
        return next(p for p in world.props if type(p).__name__ == name)

    @staticmethod
    def page_shown(world, index):
        return any(type(i).__name__ == "Page" and i.index == index for i in world.items)

    def pound_from(self, world, x, feet):
        world.player.arrive_at((x, feet))
        self.step(world, PlayerIntent(), 0.2)
        self.step(world, PlayerIntent(jump_pressed=True, jump_held=True))
        self.step(world, PlayerIntent(jump_held=True), 0.3)
        self.step(world, PlayerIntent(down_pressed=True, down_held=True))
        self.step(world, PlayerIntent(down_held=True), 0.6)

    # --- the level ------------------------------------------------------------------------------------------
    def test_level_one_locks_the_moves_that_would_fly_over_its_puzzles(self):
        player = self.make().player
        self.assertTrue({"glide", "swing", "walljump"} <= set(player.locked_moves))
        self.assertTrue(self.level.properties.get("remember_solved"))

    def test_without_wall_jumps_a_wall_gives_no_grip(self):
        world = self.make()
        player = world.player
        # Falling beside the orchard wall's left face, pushing into it.
        player.arrive_at(((E + 21) * T - 12, 15 * T))
        self.step(world, PlayerIntent(move_axis=1), 0.25)
        self.assertEqual(player._wall_side, 0)
        self.assertGreater(player.body.velocity.y, 200)  # falling freely, not sliding
        player.locked_moves = frozenset(set(player.locked_moves) - {"walljump"})
        player.arrive_at(((E + 21) * T - 12, 15 * T))
        self.step(world, PlayerIntent(move_axis=1), 0.25)
        self.assertNotEqual(player._wall_side, 0)

    # --- the pond -------------------------------------------------------------------------------------------
    def test_the_dry_pond_is_a_thorny_pit_with_its_page_hidden(self):
        world = self.make()
        pool = self.prop(world, "SluicePool")
        self.assertFalse(any(pad in world.platforms for pad in pool.pads))
        self.assertFalse(self.page_shown(world, 1))
        world.player.arrive_at(((C + 15.5) * T, 23 * T))
        self.step(world, PlayerIntent(), 0.5)
        self.assertEqual(world.player.state.name, "DEAD")

    def test_pounding_the_sluice_plate_fills_the_pond_and_floats_the_lotus_page(self):
        world = self.make()
        pool = self.prop(world, "SluicePool")
        self.pound_from(world, (C + 7.5) * T, 15 * T)
        self.assertTrue(pool.open)
        self.assertTrue(self.had(EventType.GROUP_OPENED, "pond"))
        self.step(world, PlayerIntent(), 3.0)
        self.assertEqual(pool.level, 1.0)
        self.assertTrue(all(pad in world.platforms for pad in pool.pads))
        self.assertTrue(self.page_shown(world, 1))
        # The great lotus holds the prince, and its page is his.
        lotus = min(pool.pads, key=lambda pad: abs(pad.position.x + pad.width / 2 - (C + 16) * T))
        world.player.arrive_at((lotus.position.x + lotus.width / 2, lotus.position.y))
        self.step(world, PlayerIntent(), 0.6)
        self.assertNotEqual(world.player.state.name, "DEAD")
        self.assertTrue(self.had(EventType.PAGE_COLLECTED, 1))

    # --- the noria ------------------------------------------------------------------------------------------
    def test_the_noria_is_still_until_the_cistern_sluice_then_carries_the_prince_over_the_wall(self):
        world = self.make()
        noria = self.prop(world, "Noria")
        self.assertFalse(any(seat in world.platforms for seat in noria.seats))
        self.pound_from(world, (F + 35.5) * T, 21 * T)
        gate = next(g for g in world.gates if type(g).__name__ == "Gate")
        self.assertTrue(gate.open and noria.open)
        self.step(world, PlayerIntent(), 2.5)
        seat = max(noria.seats, key=lambda s: s.position.y)
        world.player.arrive_at((seat.position.x + seat.width / 2, seat.position.y))
        cx, cy = noria.center
        jumped, t = False, 0.0
        while t < 14:
            body = world.player.body
            if not jumped and body.on_ground and body.centerx > cx + 0.55 * noria.radius \
                    and body.bottom < cy - 0.55 * noria.radius:
                self.step(world, PlayerIntent(move_axis=1, jump_pressed=True, jump_held=True))
                jumped = True
            else:
                self.step(world, PlayerIntent(move_axis=1, jump_held=True) if jumped else PlayerIntent())
            t += DT
            if jumped and body.on_ground:
                break
        body = world.player.body
        self.assertTrue((E + 21) * T <= body.centerx <= (E + 24) * T, body.centerx / T)
        self.assertAlmostEqual(body.bottom, 12 * T, delta=2)

    # --- the sundial ----------------------------------------------------------------------------------------
    def test_striking_the_gnomon_turns_sun_steps_to_shade_and_moon_steps_to_stone(self):
        world = self.make()
        sun, moon = (D + 4, 19), (D + 17, 12)
        self.assertEqual(world.collision.get(*sun), TileCollision.SOLID)
        self.assertEqual(world.collision.get(*moon), TileCollision.EMPTY)
        world.player.arrive_at(((D + 12.5) * T, 14 * T))  # on the ledge, under the gnomon
        self.step(world, PlayerIntent(), 0.2)
        self.step(world, PlayerIntent(jump_pressed=True, jump_held=True))
        self.step(world, PlayerIntent(jump_held=True), 0.8)
        self.assertEqual(world.collision.get(*sun), TileCollision.EMPTY)
        self.assertEqual(world.collision.get(*moon), TileCollision.SOLID)

    # --- Qird -----------------------------------------------------------------------------------------------
    def test_a_slashed_orange_flies_back_and_hits_qird(self):
        from objects.orchard_folk import QirdOrange

        world = self.make()
        qird = self.prop(world, "Qird")
        qird.state = "watch"
        player = world.player
        player.arrive_at((qird.x - 5 * T, qird.floor))
        self.step(world, PlayerIntent(), 0.2)
        orange = QirdOrange((player.body.centerx + 20, player.body.centery), (-60, 0), qird)
        world.projectiles.append(orange)
        self.step(world, PlayerIntent(attack_pressed=True))
        self.assertTrue(orange.friendly)
        self.step(world, PlayerIntent(), 1.0)
        self.assertEqual(qird.hp, qird.MAX_HP - 1)

    def test_an_orange_knocks_the_prince_back_but_never_wounds_him(self):
        from objects.orchard_folk import QirdOrange

        world = self.make()
        qird = self.prop(world, "Qird")
        player = world.player
        player.arrive_at(((D + 26) * T, 8 * T))
        self.step(world, PlayerIntent(), 0.2)
        player._invulnerable_timer = 0.0  # past the arrival's grace
        world.projectiles.append(QirdOrange((player.body.centerx - 30, player.body.centery), (300, 0), qird))
        self.step(world, PlayerIntent(), 0.2)
        self.assertTrue(self.had(EventType.PLAYER_SHOVED))
        self.assertGreater(player.body.velocity.x, 0)
        self.assertFalse(self.had(EventType.PLAYER_DIED))
        self.assertFalse(self.had(EventType.PLAYER_HURT))

    def test_qird_shows_the_orange_before_he_throws_and_only_near_his_balcony(self):
        world = self.make()
        qird = self.prop(world, "Qird")
        world.player.arrive_at(((D + 28) * T, 22 * T))  # on the court's floor, far below him
        self.step(world, PlayerIntent(), 4.0)
        self.assertFalse(any(type(p).__name__ == "QirdOrange" for p in world.projectiles))
        world.player.arrive_at(((D + 24.5) * T, 8 * T))  # up on the far end of his balcony
        aimed = False
        for _ in range(round(4 / DT)):
            self.step(world)
            aimed |= qird.anim == "aim"
            if any(type(p).__name__ == "QirdOrange" for p in world.projectiles):
                break
        self.assertTrue(aimed)
        self.assertTrue(any(type(p).__name__ == "QirdOrange" for p in world.projectiles))

    def test_three_hits_and_qird_lets_the_page_go_to_the_prince(self):
        world = self.make()
        qird = self.prop(world, "Qird")
        world.player.arrive_at(((D + 25) * T, 8 * T))
        t = 0.0
        while t < 30 and not qird.solved and world.player.state.name != "DEAD":
            body = world.player.body
            dx = qird.x - body.centerx
            near_orange = any(type(p).__name__ == "QirdOrange" and not p.friendly
                              and abs(p.body.centerx - body.centerx) < 50 and abs(p.body.centery - body.centery) < 60
                              for p in world.projectiles)
            attack = near_orange or (abs(dx) < 44 and abs(qird.y - body.bottom) < 40)
            axis = (1 if dx > 0 else -1) if abs(dx) > 30 else 0
            jump = qird.state == "hop" and abs(dx) < 60 and body.on_ground
            self.step(world, PlayerIntent(move_axis=axis, attack_pressed=attack, jump_pressed=jump, jump_held=jump))
            t += DT
        self.assertTrue(qird.solved)
        self.assertTrue(self.had(EventType.GROUP_OPENED, "qird"))
        self.step(world, PlayerIntent(), 0.5)
        self.assertTrue(self.had(EventType.PAGE_COLLECTED, 0))
        self.step(world, PlayerIntent(), 2.5)
        self.assertNotIn(qird, world.props)

    # --- the veil -------------------------------------------------------------------------------------------
    def test_the_veil_is_a_wall_until_the_nightingale_sings(self):
        world = self.make()
        world.player.arrive_at(((G + 19) * T, 22 * T))
        self.step(world, PlayerIntent(move_axis=1), 1.5)
        self.assertLessEqual(world.player.body.right, (G + 22) * T + 1)

        world = self.make(pages={0, 1, 2})
        veil = self.prop(world, "MoonVeil")
        self.assertIsNotNone(world.wonder.power)
        world.player.arrive_at(((G + 19) * T, 22 * T))
        self.step(world, PlayerIntent(), 1.0)
        self.step(world, PlayerIntent(power_pressed=True))
        self.step(world, PlayerIntent(), 1.5)
        self.assertTrue(veil.solved)
        self.assertEqual(world.collision.get(G + 22, 18), TileCollision.EMPTY)
        self.assertTrue(self.had(EventType.GROUP_OPENED, "veil"))
        self.step(world, PlayerIntent(move_axis=1), 2.0)
        self.assertNotEqual(world.wonder.guardian.stage, "sleep")

    def test_the_troupe_arena_starts_at_the_court_wall_either_way(self):
        for groups in ((), ("veil",)):
            with self.subTest(groups=groups):
                troupe = self.make(open_groups=groups).wonder.guardian
                self.assertEqual(troupe.left, (G + 24) * T)

    # --- a fall ---------------------------------------------------------------------------------------------
    def test_puzzles_solved_before_a_fall_stay_solved(self):
        session = GameSession("level1.tmx")
        for group in ("pond", "qanat", "veil", "qird"):
            session.apply_event(GameEvent(EventType.GROUP_OPENED, (0, 0), group))
        world = self.make(open_groups=session.opened_groups)
        pool, noria, veil = (self.prop(world, name) for name in ("SluicePool", "Noria", "MoonVeil"))
        self.assertEqual(pool.level, 1.0)
        self.assertTrue(all(pad in world.platforms for pad in pool.pads))
        self.assertTrue(noria.open and all(seat in world.platforms for seat in noria.seats))
        self.assertTrue(veil.solved)
        self.assertEqual(world.collision.get(G + 22, 18), TileCollision.EMPTY)
        self.assertFalse(any(type(p).__name__ == "Qird" and p.alive for p in world.props))
        self.assertTrue(next(g for g in world.gates if type(g).__name__ == "Gate").open)
        # Qird's page, if it never reached the prince, waits on the balcony.
        self.assertTrue(self.page_shown(world, 0))
        session.reset_level_stats()
        self.assertEqual(session.opened_groups, set())

    # --- the folk -------------------------------------------------------------------------------------------
    def test_a_brass_crow_dives_then_flies_home_to_its_perch(self):
        world = self.make()
        crow = min((e for e in world.enemies if type(e).__name__ == "BrassCrow"), key=lambda e: e.body.x)
        home = (crow.body.x, crow.body.y)
        world.player.arrive_at((crow.body.centerx + 2 * T, 22 * T))
        self.step(world, PlayerIntent(), 0.45)
        self.assertEqual(crow.mode.name, "DIVING")
        self.assertGreater(crow.body.y, home[1])  # diving down at the prince
        # The prince runs off; the crow gives up the dive and goes home.
        world.player.arrive_at(((A + 28) * T, 22 * T))
        self.step(world, PlayerIntent(), 6.0)
        self.assertEqual(crow.mode.name, "HANGING")
        self.assertAlmostEqual(crow.body.x, home[0], delta=2)
        self.assertAlmostEqual(crow.body.y, home[1], delta=2)

    def test_old_bassal_has_new_words_once_his_sluice_is_open(self):
        world = self.make()
        bassal = next(p for p in world.props if type(p).__name__ == "Gardener" and p.solved_with == "pond")
        before = bassal._bubble
        world.solved.add("pond")
        self.step(world)
        self.assertIsNot(bassal._bubble, before)


if __name__ == "__main__":
    unittest.main()
