import unittest
from collections import deque

from craftgym.stats import Progress


class ProgressTest(unittest.TestCase):
    def test_empty_and_boundary(self) -> None:
        progress = Progress()
        self.assertEqual(progress.rate, 0)
        self.assertEqual(progress.pb, 0)
        with self.assertRaises(ValueError):
            progress.record(True, 0)

    def test_baseline_streak_and_pb(self) -> None:
        progress = Progress()
        for success, ticks in [(True, 20), (True, 15), (False, 10), (True, 30)]:
            progress.record(success, ticks)
        self.assertEqual((progress.attempts, progress.wins, progress.rate), (4, 3, 75))
        self.assertEqual((progress.streak, progress.best, progress.pb), (1, 2, 15))
        self.assertEqual(progress.baseline, 3)
        for _ in range(20):
            progress.record(True, 12)
        self.assertEqual(progress.baseline, 9)
        self.assertEqual(progress.rate, 100)
        self.assertEqual(progress.pb, 12)

    def test_rolling_window_matches_reference(self) -> None:
        progress = Progress()
        expected: deque[bool] = deque(maxlen=20)
        outcomes = [True] * 20 + [False] * 20 + [True, False, True] * 50
        for success in outcomes:
            progress.record(success, 20)
            expected.append(success)
            self.assertEqual(progress.recent, sum(expected))
            self.assertEqual(progress.rate, sum(expected) * 100 // len(expected))
