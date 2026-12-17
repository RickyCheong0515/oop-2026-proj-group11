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
