import unittest
import pygame as pg
from entities import BasicEnemy, FastEnemy, Player
from fleet import Corsair, Gunner
from managers import CollisionManager, EnemyManager
from scores import ScoreManager
from settings import HEIGHT, PLAY_TOP


class BalanceTests(unittest.TestCase):
    def test_escapes_do_not_score_drop_or_consume_invulnerability(self):
        player = Player()
        score = ScoreManager()
        enemies = pg.sprite.Group()
        for kind in (BasicEnemy, FastEnemy, Gunner, Corsair):
            ship = kind((200, HEIGHT))
            ship.rect.top = HEIGHT
            enemies.add(ship)
        events = CollisionManager().resolve(player, pg.sprite.Group(), enemies, score)
        self.assertEqual(events, [])
        self.assertFalse(enemies)
        self.assertEqual((player.hp, player.invulnerable, score.score), (100, 0, 0))

    def test_escape_does_not_mask_contact_damage(self):
        player = Player()
        enemies = pg.sprite.Group(FastEnemy((200, 800)), BasicEnemy(player.position))
        CollisionManager().resolve(player, pg.sprite.Group(), enemies, ScoreManager())
        self.assertEqual(player.hp, 80)

    def test_visible_crossing_time_at_speed_cap(self):
        for kind, minimum in ((BasicEnemy, 3.7), (FastEnemy, 3.0)):
            ship = kind((480, -30), 99)
            visible = 0
            for _ in range(1200):
                if ship.rect.top >= HEIGHT:
                    break
                visible += ship.rect.bottom > PLAY_TOP
                ship.update(1 / 120)
            self.assertGreaterEqual(ship.rect.top, HEIGHT)
            self.assertGreaterEqual(visible / 120, minimum)

    def test_late_waves_space_out_arrivals(self):
        manager = EnemyManager()
        manager.wave = 99
        manager.spawn_timer = 0
        manager.update(1/120)
        self.assertGreaterEqual(manager.spawn_timer, .42)
        manager.update(.4)
        self.assertEqual(len(manager.enemies), 1)
