import unittest

from craftgym.arena_courses import parkour
from craftgym.courses import COURSES


class ParkourLayoutTest(unittest.TestCase):
    def test_head_hitter_has_consistent_gaps_and_continuous_low_ceiling(self) -> None:
        course = next(c for c in COURSES if c.technique == "head")
        geometry = parkour(course).geometry
        layers: dict[int, set[int]] = {100: set(), 103: set()}
        for command in geometry:
            parts = command.split()
            if parts[0] != "fill":
                continue
            x1, y1, z1, x2, y2, z2 = map(int, parts[1:7])
            if x1 <= course.x <= x2 and y1 == y2 and y1 in layers:
                layers[y1].update(range(z1, z2 + 1))

        z = course.z
        self.assertEqual(
            set(range(z - 24, z + 11)) - layers[100],
            {z - 16, z - 12, z - 8, z - 4, z, z + 4},
        )
        self.assertEqual(layers[103], set(range(z - 19, z + 8)))
