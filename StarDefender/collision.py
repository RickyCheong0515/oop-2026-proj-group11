"""Batch AABB overlap indices. Use positive-size, half-open Pygame rectangles."""
CELL = 64


def cells(rect):
    if rect.width <= 0 or rect.height <= 0:
        return
    for y in range(rect.top // CELL, (rect.bottom - 1) // CELL + 1):
        for x in range(rect.left // CELL, (rect.right - 1) // CELL + 1):
            yield x, y


def grid(shots, targets):
    buckets = {}
    for index, rect in enumerate(targets):
        for key in cells(rect):
            buckets.setdefault(key, []).append(index)
    rows = []
    for shot in shots:
        candidates = set()
        for key in cells(shot):
            candidates.update(buckets.get(key, ()))
        # Group insertion order determines who takes a non-piercing hit.
        rows.append([i for i in sorted(candidates) if shot.colliderect(targets[i])])
    return rows


def accelerated_grid():
    import sys
    if sys.platform != "emscripten":
        try:
            from _sd_collision import grid as native_grid
            return native_grid
        except (ImportError, OSError):
            pass
    return None


native = accelerated_grid()


def select_backend(shots, enemies):
    """Dispatch by potential pairs, avoiding grid setup for sparse frames."""
    pairs = shots * enemies
    if min(shots, enemies) <= 2 or pairs < 64:
        return "original"
    if native is not None and pairs >= 10000:
        return "native"
    if pairs >= 62500:
        return "grid"
    return "rect"


def resolve_targets(bullets, enemies, mode):
    if not bullets or not enemies:
        return
    if mode == "auto":
        mode = select_backend(len(bullets), len(enemies))
    shots = bullets.sprites()
    if mode == "original":
        for shot in shots:
            yield shot, shot.targets(enemies)
        return
    targets = enemies.sprites()
    if mode == "rect":
        rects = [e.rect for e in targets]
        for shot in shots:
            indices = shot.rect.collidelistall(rects)
            if indices:
                yield shot, shot.accept(targets[i] for i in indices if targets[i].alive_health)
        return
    if mode == "scan":
        for shot in shots:
            overlaps = (e for e in targets if e.alive_health and shot.rect.colliderect(e.rect))
            yield shot, shot.accept(overlaps)
        return
    search = grid if mode == "grid" else native
    if search is None or mode not in ("grid", "native"):
        raise ValueError(f"Unavailable collision backend: {mode}")
    rows = search([s.rect for s in shots], [e.rect for e in targets])
    for shot, row in zip(shots, rows):
        # Previous volleys may have removed enemies since this snapshot.
        if row:
            yield shot, shot.accept(targets[i] for i in row if targets[i].alive_health)
