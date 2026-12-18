"""Game objects: inheritance, encapsulation and polymorphic updates."""
from abc import ABC, abstractmethod
import math
from weapons import Standard, Weapon
from settings import basic_speed, scout_speed
import pygame as pg
from settings import WIDTH, HEIGHT, PLAY_TOP, CYAN, WHITE, ORANGE, RED


class Entity(pg.sprite.Sprite, ABC):
    """Abstract common interface. Position uses floats, rect handles collisions."""

    def __init__(self, position, size, hp):
        super().__init__()
        self.position = pg.Vector2(position)
        self.image = pg.Surface(size, pg.SRCALPHA)
        self.rect = self.image.get_rect(center=position)
        self._hp = hp
        self.max_hp = hp

    @property
    def hp(self):
        return self._hp

    @property
    def alive_health(self):
        return self._hp > 0

    def take_damage(self, amount):
        self._hp = max(0, self._hp - max(0, amount))

    def sync_rect(self):
        self.rect.center = (round(self.position.x), round(self.position.y))

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    @abstractmethod
    def update(self, dt, *args):
        """Update position and behaviour in seconds."""


class Player(Entity):
    def __init__(self):
        super().__init__((WIDTH / 2, HEIGHT - 75), (48, 54), 100)
        self.speed = 330
        self.weapon: Weapon = Standard()
        self.weapon_time = 0
        self.cooldown = 0
        self.invulnerable = 0
        self.shield = 0
        pg.draw.polygon(self.image, (38, 112, 156), [(24, 2), (46, 45), (24, 37), (2, 45)])
        pg.draw.polygon(self.image, CYAN, [(24, 2), (46, 45), (24, 37), (2, 45)], 2)
        pg.draw.polygon(self.image, WHITE, [(24, 7), (32, 29), (24, 25), (16, 29)])
        pg.draw.polygon(self.image, ORANGE, [(18, 41), (30, 41), (24, 53)])

    def update(self, dt, keys):
        direction = pg.Vector2(
            int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(keys[pg.K_a] or keys[pg.K_LEFT]),
            int(keys[pg.K_s] or keys[pg.K_DOWN]) - int(keys[pg.K_w] or keys[pg.K_UP]),
        )
        if direction.length_squared():
            self.position += direction.normalize() * self.speed * dt
        self.position.x = max(25, min(WIDTH - 25, self.position.x))
        self.position.y = max(PLAY_TOP + 28, min(HEIGHT - 28, self.position.y))
        self.sync_rect()
        self.cooldown = max(0, self.cooldown - dt)
        if self.weapon_time:
            self.weapon_time = max(0, self.weapon_time - dt)
            if self.weapon_time < 1e-9:
                self.weapon_time = 0
                self.weapon = Standard()
        self.invulnerable = max(0, self.invulnerable - dt)
        self.shield = max(0, self.shield - dt)
        if self.shield < 1e-9:
            self.shield = 0

    def protect(self):
        self.shield = 6.0

    def repair(self):
        before = self.hp
        if self.alive_health:
            self._hp = min(self.max_hp, self.hp + 30)
        return self.hp - before

    def take_damage(self, amount):
        if self.shield <= 0 and self.invulnerable <= 0:
            super().take_damage(amount)
            self.invulnerable = 0.8
            return True
        return False

    def equip(self, weapon: Weapon):
        self.weapon = weapon
        self.weapon_time = 12.0

    def shoot(self):
        if self.cooldown > 0:
            return ()
        self.cooldown = self.weapon.cooldown
        return self.weapon.fire(self.rect.midtop)

    def draw(self, screen):
        if self.invulnerable <= 0 or int(self.invulnerable * 16) % 2 == 0:
            super().draw(screen)


class Enemy(Entity, ABC):
    def __init__(self, position, size, hp, speed, points):
        super().__init__(position, size, hp)
        self.speed = speed
        self.motion_rate = 1.0
        self.points = points
        self.age = 0
        self.flash = 0
        self.highlight = None

    def take_damage(self, amount):
        super().take_damage(amount)
        if amount > 0 and self.alive_health:
            self.flash = .075
            if self.highlight is None:
                self.highlight = self.image.copy()
                self.highlight.fill((190, 190, 190), special_flags=pg.BLEND_RGB_ADD)

    persistent = False

    def attack(self, field, target):
        """Unarmed enemies only deal contact damage."""

    def move(self, dx, dy):
        self.position += pg.Vector2(dx, dy)
        self.position.x = max(self.rect.width / 2, min(WIDTH - self.rect.width / 2, self.position.x))
        self.sync_rect()

    def draw(self, screen):
        screen.blit(self.highlight if self.flash else self.image, self.rect)
        if self.max_hp > 1:
            pg.draw.rect(screen, (54, 45, 70), (self.rect.left, self.rect.top - 6, self.rect.width, 3))
            pg.draw.rect(screen, RED, (self.rect.left, self.rect.top - 6, round(self.rect.width * self.hp / self.max_hp), 3))


class BasicEnemy(Enemy):
    """Slow armoured ship moving straight down."""
    def __init__(self, position, wave=1):
        super().__init__(position, (46, 38), 2, basic_speed(wave), 100)
        pg.draw.polygon(self.image, (143, 45, 83), [(2, 3), (44, 3), (37, 22), (23, 36), (9, 22)])
        pg.draw.polygon(self.image, RED, [(2, 3), (44, 3), (37, 22), (23, 36), (9, 22)], 2)
        pg.draw.circle(self.image, ORANGE, (23, 17), 6)

    def update(self, dt, *args):
        self.flash = max(0, self.flash - dt)
        dt *= self.motion_rate
        self.age += dt
        self.move(0, self.speed * dt)


class FastEnemy(Enemy):
    """Light scout with a sinusoidal flight path."""
    def __init__(self, position, wave=1):
        super().__init__(position, (34, 42), 1, scout_speed(wave), 150)
        pg.draw.polygon(self.image, (105, 65, 148), [(17, 40), (2, 7), (17, 15), (32, 7)])
        pg.draw.polygon(self.image, ORANGE, [(17, 40), (2, 7), (17, 15), (32, 7)], 2)
        pg.draw.circle(self.image, WHITE, (17, 22), 4)

    def update(self, dt, *args):
        self.flash = max(0, self.flash - dt)
        dt *= self.motion_rate
        self.age += dt
        self.move(math.sin(self.age * 4) * 124 * dt, self.speed * dt)
