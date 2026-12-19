"""Fall drills share a walkable ground level, independent of the launch height."""

from craftgym.courses import Course
from craftgym.geometry import Point, button, fill, place

READY = "unless block ~ ~-0.1 ~ minecraft:cyan_concrete"


def landing_floor(c: Course) -> list[str]:
    x, z = c.x, c.z
    return [
        fill(Point(x - 9, 100, z - 12), Point(x + 9, 100, z + 12), "smooth_quartz"),
        fill(Point(x - 6, 100, z - 6), Point(x + 6, 100, z + 6), "light_gray_concrete"),
        # Connect the playing floor to the persistent result/menu area.
        fill(Point(x + 10, 100, z - 7), Point(x + 12, 100, z + 7), "smooth_quartz"),
        fill(Point(x + 6, 100, z - 3), Point(x + 12, 100, z - 1), "cyan_concrete"),
        place(x + 5, 101, z + 6, "polished_deepslate"),
        *button(x + 5, 102, z + 6, "もう一回 / RETRY", "game/retry", tag="cg_trial_label"),
    ]


def fall_base(
    c: Course, height: int, *, wall: bool = False, offset: int = 0
) -> tuple[list[str], str, str]:
    x, z, top = c.x, c.z, 100 + height
    geometry = [
        *landing_floor(c),
        place(x + offset, top, z, "cyan_concrete"),
        *button(x + offset + 3, top + 2, z, "退出 / EXIT", "game/lobby", tag="cg_trial_label"),
    ]
    if wall:
        geometry.append(
            fill(Point(x - 1, 101, z - 5), Point(x - 1, top - 2, z + 6), "deepslate_tiles")
        )
    return geometry, f"{x + offset + 0.5} {top + 1} {z + 0.5} 0 65", READY


def wall_clutch_base(c: Course) -> tuple[list[str], str, str, str]:
    """Practice the exposed east face of a real wall, not a floating block beside it.

    Easy: back off the ledge already facing the wall.
    Normal: walk off facing forward and turn around.
    Hard: jump toward a wall from a separated launch pad.
    """
    x, z, top = c.x, c.z, 112
    hard_gap = c.technique == "block" and c.level == 2
    backstep = c.technique == "block" and c.level == 0

    g = [
        *landing_floor(c),
        fill(
            Point(x - 1, 101, z - 5),
            Point(x - 1, top + (2 if hard_gap else 0), z + 5),
            "deepslate_tiles",
        ),
    ]
    if hard_gap:
        g.extend(
            [
                fill(Point(x + 3, top, z - 1), Point(x + 5, top, z + 1), "cyan_concrete"),
                *button(x + 5, top + 2, z + 1, "退出 / EXIT", "game/lobby", tag="cg_trial_label"),
            ]
        )
        return (
            g,
            f"{x + 3.5} {top + 1} {z + 0.5} 90 15",
            READY,
            "ジャンプで壁に近づき、壁の側面にブロックを置いて着地",
        )

    g.extend(
        [
            fill(Point(x - 3, top, z - 1), Point(x - 1, top, z + 1), "cyan_concrete"),
            *button(x - 3, top + 2, z + 1, "退出 / EXIT", "game/lobby", tag="cg_trial_label"),
        ]
    )
    yaw, pitch = (90, 35) if backstep else (-90, 10)
    tip = (
        "壁を向いたまま後退して降り、側面にブロックを置いて着地"
        if backstep
        else "壁の縁から降りて振り向き、側面にブロックを置いて着地"
    )
    return g, f"{x - 0.5} {top + 1} {z + 0.5} {yaw} {pitch}", READY, tip
