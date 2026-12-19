"""Physical lobby, drill halls and result platforms."""

from craftgym.courses import COLORS, FAMILIES, FAMILY_NAMES, Course, menu_courses
from craftgym.geometry import Point, button, fill, label, place

HALLS = {family: ((i % 3 - 1) * 64, -64 - (i // 3) * 64) for i, family in enumerate(FAMILIES)}


def hall_key(family: str) -> str:
    return f"ui/hall/{family.lower()}"


def shell(x: int, z: int, hx: int, hz: int, color: str) -> list[str]:
    return [
        fill(Point(x - hx, 98, z - hz), Point(x + hx, 99, z + hz), "deepslate_tiles"),
        fill(
            Point(x - hx + 1, 100, z - hz + 1), Point(x + hx - 1, 100, z + hz - 1), "smooth_quartz"
        ),
        fill(Point(x - hx, 100, z - hz), Point(x + hx, 100, z - hz), f"{color}_concrete"),
        fill(Point(x - hx, 100, z + hz), Point(x + hx, 100, z + hz), f"{color}_concrete"),
        fill(Point(x - hx, 100, z - hz), Point(x - hx, 100, z + hz), f"{color}_concrete"),
        fill(Point(x + hx, 100, z - hz), Point(x + hx, 100, z + hz), f"{color}_concrete"),
        *[
            fill(Point(px, 101, pz), Point(px, 105, pz), "polished_deepslate")
            for px, pz in ((x - hx, z - hz), (x + hx, z - hz), (x - hx, z + hz), (x + hx, z + hz))
        ],
    ]


LOBBY_SPAWN_Z = -6.5
HALL_SPAWN_OFFSET = -10.5


def lobby_button(index: int) -> tuple[int, int]:
    return (index % 3 - 1) * 5, -2 + (index // 3) * 5


def hall_button(family: str, index: int) -> tuple[int, int]:
    x, z = HALLS[family]
    columns = min(5, len(menu_courses(family)))
    return x - (columns - 1) * 2 + (index % columns) * 4, z - 6 + (index // columns) * 5


def lobby() -> list[str]:
    g = [
        *shell(0, 0, 8, 8, "cyan"),
        label(0.5, 105, -0.5, "CraftGym", "aqua", scale=2.2),
        label(0.5, 104, -4.5, "種目を選択", "white", scale=1.0),
    ]
    for i, family in enumerate(FAMILIES):
        x, z = lobby_button(i)
        g.extend(
            [
                fill(Point(x - 1, 100, z - 1), Point(x + 1, 100, z + 1), f"{COLORS[i]}_concrete"),
                *button(x, 102, z, FAMILY_NAMES[i], hall_key(family), label_scale=1.0),
            ]
        )
    return g


def halls() -> list[str]:
    commands: list[str] = []
    for i, family in enumerate(FAMILIES):
        x, z = HALLS[family]
        courses = menu_courses(family)
        columns = min(5, len(courses))
        rows = (len(courses) + columns - 1) // columns
        hx = (columns - 1) * 2 + 3
        hz = max(12, -6 + (rows - 1) * 5 + 3)
        commands.extend(shell(x, z, hx, hz, COLORS[i]))
        commands.extend(
            [
                label(x + 0.5, 105, z - 8.5, FAMILY_NAMES[i], "aqua", scale=1.6),
                *button(x - hx + 1, 102, z - 8, "ロビー", "game/lobby", label_scale=0.9),
            ]
        )
        for j, c in enumerate(courses):
            px, pz = hall_button(family, j)
            commands.extend(
                [
                    fill(
                        Point(px - 1, 100, pz - 1),
                        Point(px + 1, 100, pz + 1),
                        f"{COLORS[i]}_concrete",
                    ),
                    *button(px, 102, pz, c.title, f"{c.key}/select", label_scale=0.87),
                ]
            )
    return commands


def result_pad(c: Course, tip: str) -> list[str]:
    x, z = c.x, c.z
    g = [
        fill(Point(x + 12, 99, z - 8), Point(x + 23, 100, z + 8), "polished_deepslate"),
        fill(Point(x + 13, 100, z - 7), Point(x + 22, 100, z + 7), "smooth_quartz"),
        label(x + 17.5, 105, z - 4.5, c.title, "aqua", tag="cg_course_label"),
        label(x + 17.5, 103.7, z - 4.5, tip, scale=0.75, tag="cg_course_label"),
    ]
    for dx, title, function in (
        (13, "もう一回", "game/retry"),
        (16, "同じ種目一覧", hall_key(c.family)),
        (19, "成績 / STATS", "game/stats"),
        (22, "ロビー", "game/lobby"),
    ):
        g.extend(button(x + dx, 102, z + 5, title, function, tag="cg_course_label"))
    g.append(place(x + 17, 100, z - 3, "sea_lantern"))
    return g


def start_controls(c: Course, title: str, start: str) -> list[str]:
    if int(float(start.split()[1])) > 106:
        # High platforms have their own nearby exit control, not a wider launch pad.
        return []
    x, z = c.x, c.z
    return [
        *button(x + 5, 102, z - 22, "退出 / EXIT", "game/lobby", tag="cg_trial_label"),
        label(x + 0.5, 104, z - 22.5, title, "white", scale=0.75, tag="cg_trial_label"),
    ]
