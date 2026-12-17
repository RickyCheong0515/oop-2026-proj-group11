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


class DropTests(unittest.TestCase):
    def test_only_kills_advance_complete_bags(self):
        from pickups import Drops, COLORS
        from managers import Impact
        drops = Drops()
        drops.spawn([Impact("crash", (300, 200)), Impact("hit", (300, 200)),
                     Impact("kill", (300, 200), 100)])
        self.assertFalse(drops.items)
        drops.spawn([Impact("kill", (300, 200), 100)] * 10)
        self.assertCountEqual([i.kind for i in drops.items], COLORS)
        drops.items.update(10)
        self.assertFalse(drops.items)

    def test_contact_applies_once_and_shield_stacks_with_weapon(self):
        from pickups import Drops, Pickup
        player = Player()
        player.take_damage(50)
        drops = Drops()
        for kind in ("TRIPLE", "SHIELD", "REPAIR"):
            drops.items.add(Pickup(kind, player.position))
        self.assertEqual(len(drops.collect(player, 0)), 3)
        self.assertEqual(player.hp, 80)
        self.assertEqual(player.shield, 6)
        self.assertIsInstance(player.weapon, TripleShot)
        self.assertFalse(drops.collect(player, 0))
