import unittest
from timing import FixedStep


def intervals(fps):
    return [(i+1)*1000//fps - i*1000//fps for i in range(fps)]


class TimingTests(unittest.TestCase):
    def test_one_second(self):
        for fps in (10, 15, 30, 60, 120, 144, 240):
            clock = FixedStep()
            self.assertEqual(sum(map(clock.consume, intervals(fps))), 120)
            self.assertEqual(clock.remainder, 0)

    def test_stalls_do_not_leave_a_backlog(self):
        clock = FixedStep()
        self.assertEqual(clock.consume(5000), 24)
        self.assertEqual(clock.consume(0), 0)
        self.assertEqual(clock.consume(-1), 0)

    def test_reset_discards_fraction(self):
        clock = FixedStep()
        self.assertEqual(clock.consume(8), 0)
        clock.reset()
        self.assertEqual(clock.consume(1), 0)
