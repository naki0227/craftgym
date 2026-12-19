import unittest

from craftgym.arenas import arena
from craftgym.courses import COURSES, Course


def course(identifier: int) -> Course:
    return next(c for c in COURSES if c.id == identifier)


class TrainingQualityTest(unittest.TestCase):
    def test_hold_low_value_and_unreproducible_drills(self) -> None:
        ids = {c.id for c in COURSES}
        self.assertTrue({34, 35, 48, 61, 64, 65, 66, 67}.isdisjoint(ids))
        self.assertTrue({1, 4, 5, 6, 10, 11, 12, 44, 50, 53, 54, 58, 77} <= ids)

    def test_clutch_does_not_allow_reaching_wall_from_launch(self) -> None:
        for identifier in (4, 5, 6):
            c = course(identifier)
            a = arena(c)
            self.assertGreaterEqual(float(a.start.split()[1]), 121)
            self.assertGreaterEqual(float(a.start.split()[0]) - c.x, 6)
            self.assertIn("cg_airplaced", "\n".join(a.checks))
            self.assertIn("cg_prevfall matches", "\n".join(a.active))

    def test_bridge_labels_and_observable_form(self) -> None:
        for identifier, name in ((10, "全シフト"), (11, "半シフト"), (12, "ノーシフト")):
            c = course(identifier)
            self.assertIn(name, c.name)
            self.assertIn("cg_sneak", "\n".join(arena(c).active))

    def test_pearl_targets_vary_per_attempt(self) -> None:
        for identifier in (58, 76):
            a = arena(course(identifier))
            self.assertIn("random value", "\n".join(a.setup))
            self.assertGreaterEqual(sum("if score @s cg_variant" in cmd for cmd in a.checks), 5)

    def test_real_gap_is_outside_survival_reach(self) -> None:
        from craftgym.clutch_layout import layout

        for identifier in (4, 5, 6, 33):
            design = layout(course(identifier))
            self.assertGreater(design.gap - 0.3, 4.5)
        self.assertEqual([layout(course(i)).gap for i in (4, 5, 6)], [6, 7, 8])
        self.assertEqual([layout(course(i)).height for i in (4, 5, 6)], [20, 26, 34])

    def test_menu_is_compact_and_lists_every_active_course_once(self) -> None:
        from craftgym.courses import FAMILIES, menu_courses
        from craftgym.world_ui import HALLS, hall_button, lobby_button

        self.assertEqual(
            {c.id for family in FAMILIES for c in menu_courses(family)},
            {c.id for c in COURSES},
        )
        for i in range(len(FAMILIES)):
            x, z = lobby_button(i)
            self.assertLessEqual(abs(x), 5)
            self.assertLessEqual(abs(z), 3)
        for family in FAMILIES:
            cx, cz = HALLS[family]
            positions = [hall_button(family, i) for i in range(len(menu_courses(family)))]
            self.assertEqual(len(positions), len(set(positions)))
            self.assertTrue(all(abs(x - cx) <= 8 and abs(z - cz) <= 9 for x, z in positions))

    def test_pearl_targets_are_single_use_and_non_repeating(self) -> None:
        for identifier in (58, 76):
            a = arena(course(identifier))
            self.assertEqual(a.items, ["minecraft:ender_pearl"])
            self.assertIn("if score @s cg_variant = @s cg_choice", "\n".join(a.setup))
            self.assertIn("cg_checkpoint matches 5..", "\n".join(a.checks))
