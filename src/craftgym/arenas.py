"""Original practice arena geometry and observed Minecraft success predicates."""

from dataclasses import dataclass

from craftgym.courses import COLORS, COURSES, Course
from craftgym.pack import Pack, component, encode


@dataclass(frozen=True)
class Point:
    x: int
    y: int
    z: int

    def __str__(self) -> str:
        return f"{self.x} {self.y} {self.z}"


def fill(a: Point, b: Point, block: str, mode: str = "") -> str:
    volume = (abs(a.x - b.x) + 1) * (abs(a.y - b.y) + 1) * (abs(a.z - b.z) + 1)
    if volume > 32768:
        raise ValueError(f"fill too large: {volume}")
    return f"fill {a} {b} minecraft:{block}{' ' + mode if mode else ''}"


def box(x: int, y: int, z: int, dx: int, dy: int, dz: int) -> str:
    return f"@s[x={x},y={y},z={z},dx={dx},dy={dy},dz={dz}]"


def label(x: float, y: float, z: float, text: str, color: str = "white") -> str:
    value = encode(encode(component(text, color, bold=True)))
    return (
        f"summon minecraft:text_display {x} {y} {z} "
        f'{{text:{value},billboard:"center",alignment:"center",shadow:1b,background:0,'
        'Tags:["cg_static"],transformation:{translation:[0f,0f,0f],'
        "left_rotation:[0f,0f,0f,1f],scale:[2f,2f,2f],right_rotation:[0f,0f,0f,1f]}}"
    )


def lobby() -> list[str]:
    commands = [
        fill(Point(-15, 98, -15), Point(15, 99, 15), "deepslate_tiles"),
        fill(Point(-14, 100, -14), Point(14, 100, 14), "smooth_quartz"),
        fill(Point(-2, 100, -14), Point(2, 100, 14), "polished_deepslate"),
        fill(Point(-14, 100, -2), Point(14, 100, 2), "polished_deepslate"),
        fill(Point(-2, 100, -2), Point(2, 100, 2), "sea_lantern"),
        label(0.5, 105, 0.5, "C R A F T G Y M", "aqua"),
        label(0.5, 103, 0.5, "練習する。記録する。上達する。", "white"),
        label(0.5, 102, -3.5, "チャットのメニュー / Open chat: T", "white"),
    ]
    for i, (x, z) in enumerate(((-9, -9), (9, -9), (-9, 9), (9, 9))):
        color = COLORS[i]
        commands.extend(
            [
                fill(Point(x - 4, 100, z - 4), Point(x + 4, 100, z + 4), f"{color}_concrete"),
                fill(Point(x - 2, 100, z - 2), Point(x + 2, 100, z + 2), "sea_lantern"),
                label(x + 0.5, 103, z + 0.5, COURSES[i * 3].family, "white"),
                label(x + 0.5, 102.1, z + 0.5, "初級 / EASY →", "white"),
            ]
        )
    for x in (-15, 15):
        commands.append(fill(Point(x, 101, -15), Point(x, 101, 15), "cyan_stained_glass"))
    for z in (-15, 15):
        commands.append(fill(Point(-15, 101, z), Point(15, 101, z), "cyan_stained_glass"))
    return commands


@dataclass
class Arena:
    geometry: list[str]
    reset: list[str]
    start: str
    item: str | None
    checks: list[str]
    mode: str
    tip: str


def landing_check(volume: str, condition: str = "") -> str:
    return (
        f"execute if entity {volume} {condition} if score @s cg_phase matches 1 "
        "run function craftgym:game/success"
    )


def failure_check(command: str) -> str:
    return f"execute if score @s cg_phase matches 1 {command} run function craftgym:game/fail"


def mlg(c: Course) -> Arena:
    x, z = c.x, c.z
    floor = fill(Point(x - 6, 100, z - 6), Point(x + 6, 100, z + 6), "smooth_quartz")
    edge = [
        fill(Point(x - 6, 101, z - 6), Point(x - 6, 101, z + 6), "light_blue_concrete"),
        fill(Point(x + 6, 101, z - 6), Point(x + 6, 101, z + 6), "light_blue_concrete"),
        fill(Point(x - 6, 101, z - 6), Point(x + 6, 101, z - 6), "light_blue_concrete"),
        fill(Point(x - 6, 101, z + 6), Point(x + 6, 101, z + 6), "light_blue_concrete"),
    ]
    reset = [
        fill(Point(x - 8, 76, z - 8), Point(x + 8, 165, z + 8), "air", "replace minecraft:water"),
        floor,
        *edge,
    ]
    target = box(x - 5, 101, z - 5, 10, 1, 10)
    return Arena(
        [floor, *edge],
        reset,
        f"{x + 0.5} {101 + c.value} {z + 0.5} 0 90",
        "minecraft:water_bucket",
        [
            landing_check(target, "if block ~ ~ ~ minecraft:water"),
            failure_check("if score @s cg_time matches 6.. if entity @s[nbt={OnGround:1b}]"),
            failure_check("unless entity " + box(x - 7, 80, z - 7, 14, 90, 14)),
        ],
        "survival",
        f"水を足元に置く / Place water beneath you. Drop: {c.value} blocks",
    )


def clutch(c: Course) -> Arena:
    x, z = c.x, c.z
    wall = fill(Point(x - 1, 83, z - 3), Point(x - 1, 118, z + 3), "deepslate_tiles")
    reset = [
        fill(
            Point(x - 8, 75, z - 8),
            Point(x + 8, 125, z + 8),
            "air",
            "replace minecraft:orange_concrete",
        ),
        wall,
    ]
    return Arena(
        [wall],
        reset,
        f"{x + 0.5 + c.value} 120 {z + 0.5} 90 45",
        "minecraft:orange_concrete 16",
        [
            landing_check(
                box(x - 7, 82, z - 7, 14, 38, 14),
                "if entity @s[nbt={OnGround:1b}] if block ~ ~-0.1 ~ minecraft:orange_concrete",
            ),
            failure_check("if score @s cg_time matches 6.. if entity @s[nbt={OnGround:1b}]"),
            failure_check("unless entity " + box(x - 7, 79, z - 7, 14, 50, 14)),
        ],
        "survival",
        "壁にブロックを付けて着地 / Attach a block to the wall, then land on it.",
    )


def parkour(c: Course) -> Arena:
    x, z = c.x, c.z
    commands = [fill(Point(x - 1, 100, z - 14), Point(x + 1, 100, z - 10), "lime_concrete")]
    last = z - 10
    for i in range(3):
        start = last + c.value + 1
        last = start + 2
        material = "emerald_block" if i == 2 else "smooth_quartz"
        commands.append(fill(Point(x - 1, 100, start), Point(x + 1, 100, last), material))
    return Arena(
        commands,
        [],
        f"{x + 0.5} 101 {z - 13.5} 0 0",
        None,
        [
            landing_check(box(x - 1, 101, last - 2, 2, 1, 2), "if entity @s[nbt={OnGround:1b}]"),
            failure_check("unless entity " + box(x - 8, 91, z - 18, 16, 30, 40)),
        ],
        "adventure",
        f"3連続ジャンプ / Three jumps. Gap: {c.value} empty blocks",
    )


def bridge(c: Course) -> Arena:
    x, z = c.x, c.z
    finish = z - 8 + c.value + 1
    platforms = [
        fill(Point(x - 2, 100, z - 12), Point(x + 2, 100, z - 8), "purple_concrete"),
        fill(Point(x - 2, 100, finish), Point(x + 2, 100, finish + 4), "emerald_block"),
    ]
    reset = [
        fill(
            Point(x - 9, 80, z - 17),
            Point(x + 9, 105, z + 20),
            "air",
            "replace minecraft:white_concrete",
        ),
        *platforms,
    ]
    return Arena(
        platforms,
        reset,
        f"{x + 0.5} 101 {z - 10.5} 0 0",
        "minecraft:white_concrete 64",
        [
            landing_check(box(x - 2, 101, finish, 4, 1, 4), "if entity @s[nbt={OnGround:1b}]"),
            failure_check("unless entity " + box(x - 9, 91, z - 17, 18, 30, 37)),
        ],
        "survival",
        f"橋を作りゴールへ / Bridge to the green platform. Gap: {c.value} blocks",
    )


def arena(c: Course) -> Arena:
    return {"MLG": mlg, "CLUTCH": clutch, "PARKOUR": parkour, "BRIDGE": bridge}[c.family](c)


def generate_arena(pack: Pack, c: Course) -> list[str]:
    a = arena(c)
    k = c.key
    pack.function(
        f"{k}/start",
        [
            "clear @s",
            f"gamemode {a.mode} @s",
            *a.reset,
            f"tp @s {a.start}",
            *([f"give @s {a.item}"] if a.item else []),
            "scoreboard players set @s cg_time 0",
            "scoreboard players set @s cg_phase 1",
        ],
    )
    pack.function(
        f"{k}/tick",
        [
            *a.checks,
            failure_check(f"if score @s cg_time matches {c.timeout}.."),
        ],
    )
    return [
        *a.geometry,
        fill(Point(c.x - 10, 74, c.z - 20), Point(c.x + 10, 74, c.z + 20), "gray_concrete"),
        label(c.x + 0.5, 105, c.z + 14.5, c.title),
    ]
