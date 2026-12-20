"""Regressions for burning retries, protected blocks and opt-in guides."""

import tempfile
import unittest
from pathlib import Path

from craftgym.arenas import arena
from craftgym.build import build
from craftgym.courses import COURSES
from craftgym.practice_items import practice_item


class ProtectedTrainingTest(unittest.TestCase):
    def test_permissions_and_modes(self) -> None:
        for c in COURSES:
            if c.family in ("MLG", "CLUTCH", "BRIDGE"):
                self.assertEqual(arena(c).mode, "adventure", c.key)
        water = next(c for c in COURSES if c.id == 1)
        bridge = next(c for c in COURSES if c.id == 10)
        self.assertIn("minecraft:can_place_on", practice_item(water, "minecraft:water_bucket"))
        self.assertIn("minecraft:gold_block", practice_item(water, "minecraft:water_bucket"))
        self.assertNotIn("minecraft:smooth_quartz", practice_item(water, "minecraft:water_bucket"))
        self.assertIn(
            "minecraft:white_concrete", practice_item(bridge, "minecraft:white_concrete 64")
        )
        self.assertTrue(practice_item(bridge, "minecraft:white_concrete 64").endswith(" 64"))

    def test_generated_lifecycle_and_guides(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            build(Path(folder))
            root = Path(folder) / "data/craftgym/function"
            for c in COURSES:
                start = (root / c.key / "start.mcfunction").read_text()
                now = (root / c.key / "start_now.mcfunction").read_text()
                recover = (root / c.key / "recover.mcfunction").read_text()
                select = (root / c.key / "select.mcfunction").read_text()
                self.assertIn("run data get entity @s Fire", start)
                self.assertIn("if score @s cg_fire matches 1.. run function", start)
                self.assertIn("unless score @s cg_fire matches 1.. run function", recover)
                self.assertIn("effect clear @s", now)
                self.assertIn("hotbar.6 with minecraft:written_book", now)
                self.assertNotIn("tellraw", select)

    def test_raised_gold_keeps_the_nominal_fall_height(self) -> None:
        for c in COURSES:
            if c.family != "MLG" or c.technique in ("ladder", "vine", "honey", "elytra"):
                continue
            a = arena(c)
            self.assertEqual(float(a.start.split()[1]) - 102, c.value)
            self.assertIn(
                f"fill {c.x - 3} 101 {c.z - 3} {c.x + 3} 101 {c.z + 3} minecraft:gold_block",
                a.geometry,
            )
