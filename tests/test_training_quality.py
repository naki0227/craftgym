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
        from math import dist

        from craftgym.courses import FAMILIES, menu_courses
        from craftgym.world_ui import hall_center, hall_controls, lobby_controls, pages

        self.assertEqual(
            {c.id for family in FAMILIES for c in menu_courses(family)},
            {c.id for c in COURSES},
        )
        for x, z, controls in [(0, 0, lobby_controls())] + [
            (*hall_center(family, page), hall_controls(family, page))
            for family in FAMILIES
            for page in range(pages(family))
        ]:
            targets = [control.target for control in controls]
            supports = [(control.x, control.z) for control in controls]
            self.assertEqual(len(set(targets + supports)), len(controls) * 2)
            for control in controls:
                bx, bz = control.target
                # Eye at y=102.62, inward-facing button within survival reach.
                self.assertLess(dist((x, z), (bx, bz)), 4.0)
                self.assertLess(dist((x, z), (bx, bz)), dist((x, z), (control.x, control.z)))
        listed = [
            c.function
            for family in FAMILIES
            for page in range(pages(family))
            for c in hall_controls(family, page)
            if c.function.endswith("/select")
        ]
        self.assertCountEqual(listed, [f"{c.key}/select" for c in COURSES])

    def test_pearl_targets_are_single_use_and_non_repeating(self) -> None:
        for identifier in (58, 76):
            a = arena(course(identifier))
            self.assertEqual(a.items, ["minecraft:ender_pearl"])
            self.assertIn("if score @s cg_variant = @s cg_choice", "\n".join(a.setup))
            self.assertIn("cg_checkpoint matches 5..", "\n".join(a.checks))

    def test_all_courses_have_use_case_operation_and_reference(self) -> None:
        from craftgym.course_guides import SOURCES, guide

        for c in COURSES:
            with self.subTest(course=c.key):
                g = guide(c)
                self.assertTrue(g.situation)
                self.assertTrue(g.input)
                self.assertIn(g.source, SOURCES)
                self.assertTrue(arena(c).tip)

    def test_neo_is_symmetric_and_has_distinct_collision_materials(self) -> None:
        for identifier, material in ((39, "deepslate_tiles"), (78, "chest"), (79, "iron_bars")):
            c = course(identifier)
            g = arena(c).geometry
            obstacle = f"fill {c.x} 100 {c.z - 12} {c.x} 104 {c.z - 12} minecraft:{material}"
            self.assertTrue(any(line.startswith(obstacle) for line in g))
            for side in (-1, 1):
                self.assertFalse(
                    any(line.startswith(f"fill {c.x + side} 100 {c.z - 12}") for line in g)
                )
        self.assertNotIn(40, {c.id for c in COURSES})

    def test_bridge_routes_are_free_and_timed(self) -> None:
        for identifier in (68, 69):
            a = arena(course(identifier))
            self.assertNotIn("cg_checkpoint", "\n".join(a.checks + a.active))
            self.assertIn("cg_placed matches 1..", "\n".join(a.checks))
            self.assertIn("stone_pressure_plate[powered=true]", "\n".join(a.checks))

    def test_vehicle_and_wind_burst_require_actual_intermediate_actions(self) -> None:
        a = arena(course(59))
        self.assertEqual(a.active[0], "scoreboard players set #boat cg_const 0")
        self.assertIn("if score #boat cg_const matches 1", "\n".join(a.checks))
        a = arena(course(63))
        self.assertIn("cg_checkpoint matches 3", "\n".join(a.checks))
        self.assertIn("cg_checkpoint matches 2", "\n".join(a.active))

    def test_water_and_damage_mitigation_require_real_item_use(self) -> None:
        for identifier, use, hp in [
            (1, "cg_water", 195),
            (13, "cg_powder", 195),
            (17, "cg_web", 195),
            (18, "cg_slime", 195),
            (27, "cg_hay", 150),
            (28, "cg_bed", 140),
        ]:
            a = arena(course(identifier))
            self.assertIn(f"if score @s {use} matches 1..", "\n".join(a.checks))
            self.assertIn(f"cg_hp matches {hp}..", "\n".join(a.checks))
