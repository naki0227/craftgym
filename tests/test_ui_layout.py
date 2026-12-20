"""Guard compact HUD and physical controls against the v0.4.0 overflow."""

import json
import tempfile
import unicodedata
import unittest
from pathlib import Path

from craftgym.build import build
from craftgym.courses import COURSES
from craftgym.geometry import button
from craftgym.world_ui import Control, lobby, result_pad


def estimated_width(text: str) -> int:
    # Conservative UI units: Japanese/fullwidth glyphs up to 10, Latin up to 7.
    # This isn't a pixel-perfect Minecraft font measurement.
    return sum(10 if unicodedata.east_asian_width(char) in ("W", "F") else 7 for char in text)


class InterfaceTest(unittest.TestCase):
    def test_result_hud_stays_short_at_largest_visible_values(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            build(Path(folder))
            root = Path(folder) / "data/craftgym/function"
            for c in COURSES:
                for line in (root / c.key / "feedback.mcfunction").read_text().splitlines():
                    parts = json.loads(line.split("title @s actionbar ", 1)[1])
                    values = {
                        "cg_sec": "90",
                        "cg_dec": "9",
                        "cg_window": "20",
                        f"cg_{c.key}_recent": "20",
                    }
                    string = "".join(
                        p
                        if isinstance(p, str)
                        else p["text"]
                        if "text" in p
                        else values[p["score"]["objective"]]
                        for p in parts
                    )
                    self.assertLessEqual(estimated_width(string), 190, (c.key, string))
                    self.assertTrue(string.startswith(("成功", "失敗")))
                    self.assertNotIn("HP", string)
                    self.assertNotIn("Shift", string)

    def test_extra_metrics_are_still_available_in_stats(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            build(Path(folder))
            root = Path(folder) / "data/craftgym/function"
            self.assertIn("cg_airplaced", (root / "c33/stats.mcfunction").read_text())
            self.assertIn("cg_shift_cycles", (root / "c12/stats.mcfunction").read_text())
            self.assertIn("cg_health", (root / "c01/stats.mcfunction").read_text())

    def test_floor_station_embeds_command_under_support(self) -> None:
        commands = Control(3, 5, "north", "種目", "game/lobby").commands()
        self.assertIn("setblock 3 101 5 minecraft:polished_deepslate", commands)
        self.assertTrue(
            any(s.startswith("setblock 3 100 5 minecraft:command_block") for s in commands)
        )
        self.assertIn("setblock 3 101 4 minecraft:stone_button[face=wall,facing=north]", commands)

    def test_high_station_skin_does_not_add_collision(self) -> None:
        commands = button(3, 122, 5, "退出", "game/lobby", tag="cg_trial_label")
        self.assertEqual(sum(s.startswith("setblock ") for s in commands), 2)
        self.assertTrue(
            any(
                s.startswith("summon minecraft:block_display") and "cg_trial_label" in s
                for s in commands
            )
        )

    def test_architecture_frames_perimeter_without_blocking_center(self) -> None:
        commands = lobby()
        self.assertIn("fill -5 101 -5 -5 106 -5 minecraft:polished_deepslate", commands)
        self.assertIn("setblock 0 100 0 minecraft:sea_lantern", commands)
        self.assertTrue(any("minecraft:cyan_stained_glass" in s for s in commands))
        c = COURSES[0]
        self.assertFalse(any("line_width:100" in s and "クリア" in s for s in result_pad(c)))
