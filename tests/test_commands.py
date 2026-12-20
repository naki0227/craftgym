import re
import tempfile
import unittest
from pathlib import Path

from craftgym.arenas import arena
from craftgym.build import build
from craftgym.courses import COURSES, FAMILIES
from craftgym.stats import METRICS, objective


class CommandTest(unittest.TestCase):
    def test_catalogue_and_objective_limits(self) -> None:
        self.assertGreaterEqual(len(COURSES), 40)
        self.assertEqual({c.family for c in COURSES}, set(FAMILIES))
        self.assertEqual(len({(c.x, c.z) for c in COURSES}), len(COURSES))
        names = [objective(c, m) for c in COURSES for m in METRICS]
        self.assertEqual(len(set(names)), len(names))
        self.assertTrue(all(len(name) <= 16 for name in names))
        for course in COURSES:
            self.assertTrue(arena(course).checks)

    def test_all_function_references_resolve(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            functions = root / "data/craftgym/function"
            for path in functions.rglob("*.mcfunction"):
                for name in re.findall(r"\bfunction craftgym:([a-z0-9_/]+)", path.read_text()):
                    self.assertTrue((functions / (name + ".mcfunction")).is_file(), (path, name))

    def test_every_course_retries_and_has_independent_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            build(output)
            root = output / "data/craftgym/function"
            for course in COURSES:
                target = root / course.key
                start = (target / "start_now.mcfunction").read_text()
                self.assertIn("scoreboard players set @s cg_time 0", start)
                self.assertIn("scoreboard players set @s cg_phase 4", start)
                record = (target / "record.mcfunction").read_text()
                self.assertIn(objective(course, "recent"), record)
                self.assertIn("scoreboard players set @s cg_phase 2", record)
                for other in COURSES:
                    if other != course:
                        self.assertNotIn(objective(other, "n"), record)

    def test_physical_navigation_and_attempt_policies(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            build(output)
            root = output / "data/craftgym/function"
            install = (root / "build/install.mcfunction").read_text()
            for course in COURSES:
                target = root / course.key
                self.assertIn(f"function craftgym:{course.key}/select", install)
                geometry = (target / "build.mcfunction").read_text()
                self.assertIn("minecraft:stone_button[face=wall,facing=north]", geometry)
                self.assertIn("function craftgym:game/retry", geometry)
                finish = (target / "finish.mcfunction").read_text()
                if course.family == "PARKOUR":
                    self.assertIn(
                        f"cg_result matches 0 run function craftgym:{course.key}/start", finish
                    )
                    self.assertIn(
                        "minecraft:stone_pressure_plate[powered=true]",
                        (target / "ready.mcfunction").read_text(),
                    )
                    self.assertIn(
                        "minecraft:stone_pressure_plate[powered=true]",
                        (target / "tick.mcfunction").read_text(),
                    )
                else:
                    self.assertNotIn(f"function craftgym:{course.key}/start", finish)
                if course.family in ("MLG", "CLUTCH"):
                    self.assertIn("minecraft:cyan_concrete", geometry)
                    self.assertFalse(arena(course).ready.startswith("if block"))

    def test_generated_checks_have_no_extra_separator_before_run(self) -> None:
        for course in COURSES:
            for command in arena(course).checks:
                self.assertNotIn("  run function", command, (course.key, command))
