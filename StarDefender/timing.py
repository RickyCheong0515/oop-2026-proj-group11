"""Convert integer Pygame milliseconds to fixed simulation ticks."""


class FixedStep:
    HZ = 120
    DT = 1 / HZ
    MAX_STEPS = 24

    def __init__(self):
        self.reset()

    def reset(self):
        self.remainder = 0

    def consume(self, elapsed_ms: int) -> int:
        # One tick costs 1000 units. Never round a single frame to whole ticks.
        units = self.remainder + max(0, elapsed_ms) * self.HZ
        steps, self.remainder = divmod(units, 1000)
        return min(steps, self.MAX_STEPS)
