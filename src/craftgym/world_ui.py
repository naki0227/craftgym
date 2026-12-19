"""Physical lobby, drill halls and result platforms."""

from craftgym.courses import COLORS, COURSES, FAMILIES, FAMILY_NAMES, Course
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


def lobby() -> list[str]:
    g = [
        *shell(0, 0, 22, 22, "cyan"),
        fill(Point(-2, 100, -21), Point(2, 100, 21), "polished_deepslate"),
        label(0.5, 106, 0.5, "C R A F T G Y M", "aqua", scale=3.0),
        label(0.5, 104, 0.5, "練習する。記録する。上達する。", "white", scale=1.6),
        label(0.5, 103, -13.5, "種目のボタンを押す / Choose a training room", "white"),
    ]
    for i, family in enumerate(FAMILIES):
        x, z = (i % 3 - 1) * 13, -6 + (i // 3) * 13
        g.extend(
            [
                fill(Point(x - 4, 100, z - 3), Point(x + 4, 100, z + 3), f"{COLORS[i]}_concrete"),
                fill(Point(x - 3, 101, z), Point(x + 3, 103, z), "polished_deepslate"),
                *button(x, 102, z - 1, f"{FAMILY_NAMES[i]} / {family}", hall_key(family)),
            ]
        )
    return g


def halls() -> list[str]:
    commands: list[str] = []
    for i, family in enumerate(FAMILIES):
        x, z = HALLS[family]
        commands.extend(shell(x, z, 23, 27, COLORS[i]))
        commands.extend(
            [
                label(x + 0.5, 106, z - 21.5, f"{FAMILY_NAMES[i]}  /  {family}", "aqua", scale=2.5),
                label(x + 0.5, 104, z - 21.5, "ボタンで種目と難易度を選択"),
                *button(x - 19, 102, z - 23, "ロビー / LOBBY", "game/lobby"),
            ]
        )
        courses = [c for c in COURSES if c.family == family]
        for j, c in enumerate(courses):
            px = x - 16 + (j % 5) * 8
            pz = z - 13 + (j // 5) * 8
            commands.extend(
                [
                    fill(
                        Point(px - 2, 100, pz - 2),
                        Point(px + 2, 100, pz + 2),
                        f"{COLORS[i]}_concrete",
                    ),
                    *button(px, 102, pz, c.title, f"{c.key}/select"),
                ]
            )
    return commands


def result_pad(c: Course, tip: str) -> list[str]:
    x, z = c.x, c.z
    g = [
        fill(Point(x + 12, 99, z - 8), Point(x + 23, 100, z + 8), "polished_deepslate"),
        fill(Point(x + 13, 100, z - 7), Point(x + 22, 100, z + 7), "smooth_quartz"),
        label(x + 17.5, 105, z - 4.5, c.title, "aqua", tag="cg_course_label"),
        label(x + 17.5, 103.7, z - 4.5, tip, scale=0.9, tag="cg_course_label"),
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
        label(x + 0.5, 104, z - 22.5, title, "white", scale=1.1, tag="cg_trial_label"),
    ]
