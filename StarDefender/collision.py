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
