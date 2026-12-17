"""Compare full collision passes. From StarDefender: python benchmarks/measure.py."""
import csv
import math
from pathlib import Path
import random
import statistics
import sys
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame as pg
from bullet import Bullet, LaserPulse
from collision import native
from entities import Player, BasicEnemy, FastEnemy
from managers import CollisionManager, Impact
from scores import ScoreManager
from settings import HEIGHT


class Baseline:
    """Projectiles select targets; only this manager awards kills."""
    def resolve(self, player, bullets, enemies, score):
        events = []
        for bullet in list(bullets):
            for enemy in legacy_targets(bullet, enemies):
                enemy.take_damage(bullet.damage)
                if not enemy.alive_health:
                    events.append(Impact("kill", tuple(enemy.position), enemy.points))
                    score.add(enemy.points)
                    enemy.kill()
                else:
                    events.append(Impact("hit", enemy.rect.center))

        for enemy in list(enemies):
            if enemy.rect.top > HEIGHT:
                enemy.kill()
                if player.take_damage(10):
                    events.append(Impact("damage", player.rect.center))
            elif enemy.rect.colliderect(player.rect):
                if not enemy.persistent:
                    events.append(Impact("crash", tuple(enemy.position)))
                    enemy.kill()
                if player.take_damage(20):
                    events.append(Impact("damage", player.rect.center))
        return events


def legacy_targets(shot, enemies):
    # Freeze v1.8 projectile behavior independently of the new accept() method.
    if isinstance(shot, LaserPulse):
        hits = [e for e in pg.sprite.spritecollide(shot, enemies, False) if e not in shot.struck]
        shot.struck.update(hits)
        return hits
    hit = pg.sprite.spritecollideany(shot, enemies)
    if hit is None:
        return ()
    shot.kill()
    return (hit,)


def scene(ns, ne, seed):
    rng = random.Random(seed)
    def point():
        return rng.randrange(24, 936), rng.randrange(90, 610)
    shots = [LaserPulse(point()) if i % 10 == 9 else Bullet(point()) for i in range(ns)]
    targets = [rng.choice((BasicEnemy, FastEnemy))(point()) for _ in range(ne)]
    return shots, targets


def sample(manager, shots, targets):
    player, score = Player(), ScoreManager()
    for e in targets:
        e._hp = e.max_hp
        e.highlight = None
        e.flash = 0
    for s in shots:
        if isinstance(s, LaserPulse):
            s.struck.clear()
    sg, eg = pg.sprite.Group(shots), pg.sprite.Group(targets)
    start = perf_counter_ns()
    events = manager.resolve(player, sg, eg, score)
    elapsed = (perf_counter_ns()-start)/1e6
    state = events, score.score, player.hp, [e.hp for e in targets], [s in sg for s in shots]
    sg.empty()
    eg.empty()
    return elapsed, state


def main():
    modes = ["original", "scan", "rect", "grid"] + (["native"] if native else [])
    modes.append("auto")
    engines = {m: Baseline() if m == "original" else CollisionManager(m) for m in modes}
    sizes = [(6, 4), (16, 8), (16, 1), (50, 50), (125, 125), (250, 250),
             (500, 500), (2500, 2500)]
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results.csv")
    with out.open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["shots", "enemies", "engine", "runs", "median_ms", "p95_ms"])
        for ns, ne in sizes:
            times = {m: [] for m in modes}
            for i in range(-3, 31):
                pair = scene(ns, ne, i+2026)
                order = modes[i % len(modes):] + modes[:i % len(modes)]
                states = {}
                for m in order:
                    elapsed, states[m] = sample(engines[m], *pair)
                    if i >= 0:
                        times[m].append(elapsed)
                assert all(state == states["original"] for state in states.values())
            for m, values in times.items():
                median = statistics.median(values)
                p95 = sorted(values)[math.ceil(.95*len(values))-1]
                writer.writerow([ns, ne, m, len(values), f"{median:.6f}", f"{p95:.6f}"])
            print(ns, ne, {m: round(statistics.median(v), 5) for m, v in times.items()}, flush=True)


if __name__ == "__main__":
    main()
