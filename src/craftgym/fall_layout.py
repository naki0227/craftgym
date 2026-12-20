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
        *button(
            x + 7, 102, z + 3, "もう一回", "game/retry", tag="cg_trial_label", floor_mount=True
        ),
        *button(
            x + 7,
            102,
            z - 3,
            "ロビー",
            "game/lobby",
            facing="south",
            tag="cg_trial_label",
            floor_mount=True,
        ),
    ]


def fall_base(
    c: Course, height: int, *, wall: bool = False, offset: int = 0, launch_z: int = 0
) -> tuple[list[str], str, str]:
    x, z, top = c.x, c.z, 100 + height
    raised = c.family == "MLG" and not wall and c.technique != "elytra"
    if raised:
        top += 1
    geometry = [
        *landing_floor(c),
        *(
            [fill(Point(x - 3, 101, z - 3), Point(x + 3, 101, z + 3), "gold_block")]
            if raised
            else []
        ),
        place(x + offset, top, z + launch_z, "cyan_concrete"),
        *button(
            x + offset + 3,
            top + 2,
            z + launch_z,
            "退出",
            "game/lobby",
            facing="west",
            tag="cg_trial_label",
        ),
    ]
    if wall:
        geometry.append(
            fill(Point(x - 1, 101, z - 5), Point(x - 1, top - 2, z + 6), "deepslate_tiles")
        )
    return geometry, f"{x + offset + 0.5} {top + 1} {z + launch_z + 0.5} 0 65", READY
