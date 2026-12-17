import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import unittest
import pygame as pg
from controls import Keyboard
from entities import Player, BasicEnemy
from weapons import Standard, TripleShot, Laser


class WeaponTests(unittest.TestCase):
    def test_spread_and_side_culling(self):
        player = Player()
        player.equip(TripleShot())
        left, center, right = player.shoot()
        self.assertFalse(player.shoot())
        shots = pg.sprite.Group(left, center, right)
        shots.update(.2)
        self.assertLess(left.rect.centerx, center.rect.centerx)
        self.assertEqual(right.rect.centerx - center.rect.centerx,
                         center.rect.centerx - left.rect.centerx)
        left.position.x = -100
        shots.update(.01)
        self.assertEqual(len(shots), 2)

    def test_replacement_refresh_and_expiry(self):
        player = Player()
        player.equip(TripleShot())
        player.update(5, Keyboard())
        player.equip(Laser())
        self.assertIsInstance(player.weapon, Laser)
        self.assertEqual(player.weapon_time, 12)
        for _ in range(1440):
            player.update(1/120, Keyboard())
        self.assertIsInstance(player.weapon, Standard)

    def test_laser_hits_each_target_once(self):
        pulse, = Laser().fire((200, 300))
        enemies = pg.sprite.Group(BasicEnemy((200, 275)), BasicEnemy((200, 240)))
        self.assertEqual(len(pulse.targets(enemies)), 2)
        self.assertFalse(pulse.targets(enemies))
        self.assertTrue(pulse.damage >= 2)

    def test_shield_and_repair(self):
        player = Player()
        player.take_damage(20)
        self.assertEqual(player.repair(), 20)
        self.assertEqual(player.repair(), 0)
        player.protect()
        player.update(5, Keyboard())
        self.assertFalse(player.take_damage(20))
        player.update(1, Keyboard())
        self.assertTrue(player.take_damage(100))
        self.assertEqual(player.repair(), 0)
