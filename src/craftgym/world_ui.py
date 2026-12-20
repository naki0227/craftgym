"""Compact physical menus: all page controls face the player at its spawn."""

from dataclasses import dataclass

from craftgym.courses import COLORS, FAMILIES, FAMILY_NAMES, Course, menu_courses
from craftgym.geometry import Point, button, fill, label, place

HALLS = {family: ((i % 3 - 1) * 64, -64 - (i // 3) * 64) for i, family in enumerate(FAMILIES)}
PAGE_SIZE = 6
LOBBY_SPAWN_Z = 0.5
HALL_SPAWN_OFFSET = 0.5


@dataclass(frozen=True)
class Control:
    x: int
    z: int
    facing: str
    title: str
    function: str

    @property
    def target(self) -> tuple[int, int]:
        dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[self.facing]
        return self.x + dx, self.z + dz

    def commands(self) -> list[str]:
        return button(
            self.x,
            101,
            self.z,
            self.title,
            self.function,
            facing=self.facing,
            label_scale=0.82,
            floor_mount=True,
        )


def hall_key(family: str, page: int = 0) -> str:
    return f"ui/hall/{family.lower()}" + (f"/p{page + 1}" if page else "")


def pages(family: str) -> int:
    return (len(menu_courses(family)) + PAGE_SIZE - 1) // PAGE_SIZE


def hall_center(family: str, page: int) -> tuple[int, int]:
    x, z = HALLS[family]
    return x, z + 14 * page


def course_hall(c: Course) -> str:
    return hall_key(c.family, menu_courses(c.family).index(c) // PAGE_SIZE)


def shell(x: int, z: int, hx: int, hz: int, color: str) -> list[str]:
    """Open-air training pavilion. The interior and west entrance stay walkable."""
    g = [
        fill(Point(x - hx, 98, z - hz), Point(x + hx, 99, z + hz), "deepslate_tiles"),
        fill(Point(x - hx, 100, z - hz), Point(x + hx, 100, z + hz), f"{color}_concrete"),
        fill(
            Point(x - hx + 1, 100, z - hz + 1), Point(x + hx - 1, 100, z + hz - 1), "smooth_quartz"
        ),
        place(x, 100, z, "sea_lantern"),
    ]
    # Actual framing at the perimeter only, no additional geometry in the drill.
    for px in (x - hx, x + hx):
        for pz in (z - hz, z + hz):
            g += [
                fill(Point(px, 101, pz), Point(px, 106, pz), "polished_deepslate"),
                place(px, 104, pz, f"{color}_concrete"),
                place(px, 105, pz, "sea_lantern"),
            ]
    for px in (x - hx, x + hx):
        g.append(fill(Point(px, 106, z - hz), Point(px, 106, z + hz), "deepslate_tiles"))
    for pz in (z - hz, z + hz):
        g.append(fill(Point(x - hx, 106, pz), Point(x + hx, 106, pz), "deepslate_tiles"))
        # Narrow roof trim provides a visual frame and light without enclosing the room.
        g.append(
            fill(Point(x - hx + 1, 107, pz), Point(x + hx - 1, 107, pz), f"{color}_stained_glass")
        )
    return g


def slot(x: int, z: int, i: int, title: str, function: str) -> Control:
    return Control(
        x + (-3, 0, 3)[i % 3],
        z + (3 if i < 3 else -3),
        "north" if i < 3 else "south",
        title,
        function,
    )


def lobby_controls() -> list[Control]:
    return [slot(0, 0, i, FAMILY_NAMES[i], hall_key(f)) for i, f in enumerate(FAMILIES)]


def hall_controls(family: str, page: int) -> list[Control]:
    x, z = hall_center(family, page)
    courses = menu_courses(family)[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]
    controls = [slot(x, z, i, c.title, f"{c.key}/select") for i, c in enumerate(courses)]
    # Side navigation is facing inward and does not share a button block with a course.
    controls.append(Control(x - 4, z, "east", "ロビー", "game/lobby"))
    if pages(family) > 1:
        controls.append(
            Control(
                x + 4,
                z,
                "west",
                f"次のページ ({(page + 1) % pages(family) + 1}/{pages(family)})",
                hall_key(family, (page + 1) % pages(family)),
            )
        )
    return controls


def menu_controls() -> list[Control]:
    return [
        *lobby_controls(),
        *[
            control
            for family in FAMILIES
            for page in range(pages(family))
            for control in hall_controls(family, page)
        ],
    ]


def lobby() -> list[str]:
    return [
        *shell(0, 0, 5, 5, "cyan"),
        label(0.5, 105, 2.5, "CraftGym", "aqua", scale=1.5),
        *[command for control in lobby_controls() for command in control.commands()],
    ]


def halls() -> list[str]:
    commands: list[str] = []
    for i, family in enumerate(FAMILIES):
        for page in range(pages(family)):
            x, z = hall_center(family, page)
            commands.extend(shell(x, z, 5, 5, COLORS[i]))
            commands.append(
                label(
                    x + 0.5,
                    105,
                    z + 2.5,
                    f"{FAMILY_NAMES[i]}  {page + 1}/{pages(family)}",
                    "aqua",
                    scale=1.2,
                )
            )
            for control in hall_controls(family, page):
                commands.extend(control.commands())
    return commands


def result_pad(c: Course) -> list[str]:
    x, z = c.x + 17, c.z - 3
    g = [
        *shell(x, z, 5, 5, "cyan"),
        label(x + 0.5, 105, z + 2.5, c.title, "aqua", scale=1.0, tag="cg_course_label"),
    ]
    for dx, title, function in (
        (-3, "もう一回", "game/retry"),
        (0, "種目一覧", course_hall(c)),
        (3, "成績", "game/stats"),
    ):
        g.extend(
            button(
                x + dx,
                101,
                z + 3,
                title,
                function,
                tag="cg_course_label",
                label_scale=0.9,
                floor_mount=True,
            )
        )
    g.extend(
        button(
            x - 4,
            101,
            z,
            "ロビー",
            "game/lobby",
            facing="east",
            tag="cg_course_label",
            floor_mount=True,
        )
    )
    return g


def start_controls(c: Course, title: str, start: str) -> list[str]:
    if int(float(start.split()[1])) > 106:
        return []
    x, z = c.x, c.z
    return [
        *button(x + 4, 102, z - 23, "退出", "game/lobby", facing="west", tag="cg_trial_label"),
        label(x + 0.5, 104, z - 19.5, title, "white", scale=0.65, tag="cg_trial_label"),
    ]
