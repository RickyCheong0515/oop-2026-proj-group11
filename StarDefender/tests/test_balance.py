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

    def test_longer_flight_does_not_add_volleys(self):
        from barrage import Barrage
        for kind, wave, limit in ((Gunner, 4, 3), (Corsair, 4, 2),
                                  (Gunner, 19, 2), (Corsair, 19, 2)):
            enemy = kind((480, -30), wave)
            field = Barrage()
            for _ in range(1400):
                enemy.update(1/120)
                enemy.attack(field, (480, 565))
                if enemy.rect.top >= HEIGHT:
                    break
            self.assertGreaterEqual(enemy.rect.top, HEIGHT)
            self.assertGreater(enemy.volley, 0)
            self.assertLessEqual(enemy.volley, limit)

    def test_boss_recovery_in_both_phases(self):
        from barrage import Barrage
        from fleet import BOSSES
        for kind in BOSSES:
            boss = kind(5)
            for minimum in (1.55, 1.15):
                boss.reload = 0
                boss.attack(Barrage(), (480, 565))
                self.assertGreaterEqual(boss.reload, minimum)
                boss.take_damage(boss.max_hp // 2)

    def test_letting_a_whole_wave_pass_still_advances(self):
        from random import Random
        from controls import Keyboard
        manager = EnemyManager(Random(19))
        collisions = CollisionManager()
        player, shots, score = Player(), pg.sprite.Group(), ScoreManager()
        player.position.x = 25
        player.update(0, Keyboard())
        for _ in range(120 * 25):
            manager.update(1/120)
            # Keep the escape lane clear of the stationary player.
            for enemy in manager.enemies:
                enemy.position.x = 480
                enemy.sync_rect()
            events = collisions.resolve(player, shots, manager.enemies, score)
            self.assertFalse(events)
            if manager.wave == 2:
                break
        self.assertEqual(manager.wave, 2)
        self.assertEqual((player.hp, score.score), (100, 0))
