"""Kill-driven drops use a separate shuffle bag to keep wave RNG independent."""
import random
import pygame as pg
from settings import HEIGHT, PLAY_TOP, WIDTH
from weapons import TripleShot, Laser


COLORS = {
    "TRIPLE": (255, 199, 78),
    "LASER": (255, 90, 161),
    "SHIELD": (70, 201, 255),
    "REPAIR": (91, 244, 153),
}


class Pickup(pg.sprite.Sprite):
    def __init__(self, kind, position):
        super().__init__()
        self.kind = kind
        self.image = pg.Surface((36, 36), pg.SRCALPHA)
        pg.draw.circle(self.image, (13, 25, 49), (18, 18), 17)
        pg.draw.circle(self.image, COLORS[kind], (18, 18), 16, 2)
        color = COLORS[kind]
        if kind == "TRIPLE":
            for dx in (-8, 0, 8):
                pg.draw.line(self.image, color, (18, 26), (18+dx, 10), 3)
        elif kind == "LASER":
            pg.draw.line(self.image, color, (11, 25), (25, 11), 6)
            pg.draw.line(self.image, "white", (11, 25), (25, 11), 2)
        elif kind == "SHIELD":
            pg.draw.polygon(self.image, color, [(10, 12), (18, 9), (26, 12),
                                                (25, 21), (18, 28), (11, 21)], 2)
        else:
            pg.draw.rect(self.image, color, (15, 9, 6, 18))
            pg.draw.rect(self.image, color, (9, 15, 18, 6))
        x, y = position
        self.y = max(PLAY_TOP + 18, y)
        self.rect = self.image.get_rect(center=(max(18, min(WIDTH-18, x)), self.y))

    def update(self, dt):
        self.y += 105 * dt
        self.rect.centery = round(self.y)
        if self.rect.top > HEIGHT:
            self.kill()

    def apply(self, player):
        if self.kind == "REPAIR":
            amount = player.repair()
            return f"+{amount} HP" if amount else "HULL FULL"
        if self.kind == "SHIELD":
            player.protect()
            return "SHIELD 6s"
        player.equip({"TRIPLE": TripleShot, "LASER": Laser}[self.kind]())
        return self.kind + " 12s"


class Drops:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.items = pg.sprite.Group()
        self.bag = []
        self.until_drop = 2

    def spawn(self, hits):
        for hit in hits:
            if hit.kind != "kill":
                continue
            self.until_drop -= 1
            if self.until_drop:
                continue
            self.until_drop = 3
            if not self.bag:
                self.bag = list(COLORS)
                self.rng.shuffle(self.bag)
            self.items.add(Pickup(self.bag.pop(), hit.position))

    def collect(self, player, dt):
        self.items.update(dt)
        return [item.apply(player) for item in pg.sprite.spritecollide(player, self.items, True)]
