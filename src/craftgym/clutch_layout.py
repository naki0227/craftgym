"""A wall that is unreachable from the launch pad, with real descent before recovery."""

from dataclasses import dataclass

from craftgym.courses import Course
from craftgym.fall_layout import landing_floor
from craftgym.geometry import Point, button, fill


@dataclass(frozen=True)
class ClutchLayout:
    height: int
    gap: int
    wall_half: int
    minimum_fall: int

    @property
    def top(self) -> int:
        return 100 + self.height


def layout(c: Course) -> ClutchLayout:
    if c.id == 4:
        return ClutchLayout(c.value, 6, 4, 3)
    if c.id in (5, 33):
        return ClutchLayout(c.value, 7, 3, 4)
    if c.id == 6:
        return ClutchLayout(c.value, 8, 1, 5)
    raise ValueError(c.key)


def wall_clutch_geometry(c: Course, design: ClutchLayout) -> tuple[list[str], str]:
    x, z, top = c.x, c.z, design.top
    g = [
        *landing_floor(c),
        # No ledge on top of this wall can be reached from the launch jump.
        fill(
            Point(x - 1, 101, z - design.wall_half),
            Point(x - 1, top + 4, z + design.wall_half),
            "deepslate_tiles",
        ),
        fill(
            Point(x + design.gap, top, z - 1),
            Point(x + 10, top, z + 1),
            "cyan_concrete",
        ),
        *button(x + 10, top + 2, z + 2, "退出", "game/lobby", facing="north", tag="cg_trial_label"),
    ]
    start = f"{x + 10.5} {top + 1} {z + 0.5} 90 12"
    return g, start
