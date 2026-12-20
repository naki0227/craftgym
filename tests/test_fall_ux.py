"""Regression: an attempt result must not move a safe falling-drill player."""

import tempfile
import unittest
from pathlib import Path

from craftgym.arenas import arena
from craftgym.build import build
from craftgym.courses import COURSES


class FallUXTest(unittest.TestCase):
    def test_fall_results_stay_in_place(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            functions = root / "data/craftgym/function"
            for course in COURSES:
                if course.family not in ("MLG", "CLUTCH"):
                    continue
                with self.subTest(course=course.key):
                    finish = (functions / course.key / "finish.mcfunction").read_text()
                    self.assertNotIn("tp @s", finish)
                    self.assertIn("clear @s", finish)
                    self.assertIn("gamemode adventure @s", finish)
                    self.assertIn("minecraft:resistance", finish)
                    start = (functions / course.key / "start_now.mcfunction").read_text()
                    self.assertIn("effect clear @s", start)
                    geometry = (functions / course.key / "build.mcfunction").read_text()
                    self.assertIn(
                        f"fill {course.x + 10} 100 {course.z - 7} {course.x + 12} 100 {course.z + 7}",
                        geometry,
                    )
                    self.assertIn(
                        f"setblock {course.x + 7} 102 {course.z + 2} minecraft:stone_button",
                        geometry,
                    )

    def test_standard_clutch_requires_wall_side_and_falling(self) -> None:
        starters = [c for c in COURSES if c.family == "CLUTCH" and c.technique == "block"]
        self.assertEqual(len(starters), 3)
        designs = [arena(c) for c in starters]
        self.assertEqual(len({float(a.start.split()[1]) for a in designs}), 3)
        for a in designs:
            self.assertGreaterEqual(float(a.start.split()[1]), 121)
            check = "\n".join(a.checks)
            self.assertIn("if block ~-1 ~-0.1 ~ minecraft:deepslate_tiles", check)
            self.assertIn("if score @s cg_airplaced matches 1..", check)
            self.assertIn("cg_prevfall matches", "\n".join(a.active))

    def test_non_wall_mlg_does_not_require_a_wall(self) -> None:
        for c in COURSES:
            if c.family == "MLG" and c.technique in ("water", "powder", "web", "scaffold"):
                check = "\n".join(arena(c).checks)
                self.assertNotIn("if block ~-1", check, c.key)

    def test_mlg_failure_waits_for_ground_contact(self) -> None:
        for c in COURSES:
            if c.family != "MLG":
                continue
            a = arena(c)
            self.assertIn("if score @s cg_checkpoint matches 5..", "\n".join(a.checks))
            self.assertIn("add @s cg_checkpoint 1", "\n".join(a.active))
            self.assertIn("set @s cg_checkpoint 0", "\n".join(a.active))

    def test_boat_mlg_requires_vehicle_landing(self) -> None:
        boats = [c for c in COURSES if c.family == "MLG" and c.technique == "boat"]
        self.assertEqual({c.value for c in boats}, {8, 30})
        for boat in boats:
            active = "\n".join(arena(boat).active)
            self.assertIn("execute on vehicle at @s if entity @s[type=minecraft:boat]", active)
            self.assertIn("if entity @s[nbt={OnGround:1b}]", active)
            self.assertIn("Motion[1] 1000", active)
            self.assertIn("if score #boat_speed cg_const matches -20..20", active)
            self.assertIn("if block ~ ~-0.5 ~ minecraft:gold_block", active)
            self.assertIn("if score @s cg_hp matches 195..", active)
            self.assertIn("craftgym:game/success", active)
