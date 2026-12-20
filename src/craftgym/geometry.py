"""Coordinate-safe Minecraft command helpers."""

from dataclasses import dataclass

from craftgym.pack import component, encode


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


def place(x: int, y: int, z: int, block: str) -> str:
    return f"setblock {x} {y} {z} minecraft:{block}"


def box(x: int, y: int, z: int, dx: int, dy: int, dz: int) -> str:
    return f"@s[x={x},y={y},z={z},dx={dx},dy={dy},dz={dz}]"


def label(
    x: float,
    y: float,
    z: float,
    text: str,
    color: str = "white",
    scale: float = 1.5,
    tag: str = "cg_static",
) -> str:
    value = encode(encode(component(text, color, bold=True)))
    return (
        f"summon minecraft:text_display {x} {y} {z} "
        f'{{text:{value},billboard:"center",alignment:"center",shadow:1b,background:0,'
        f'Tags:["{tag}"],view_range:2f,transformation:{{translation:[0f,0f,0f],'
        f"left_rotation:[0f,0f,0f,1f],scale:[{scale}f,{scale}f,{scale}f],"
        "right_rotation:[0f,0f,0f,1f]}}"
    )


def button(
    x: int,
    y: int,
    z: int,
    title: str,
    function: str,
    *,
    tag: str = "cg_static",
    label_scale: float = 1.25,
    facing: str = "north",
) -> list[str]:
    command = encode(f"execute as @p[distance=..6] at @s run function craftgym:{function}")
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
    return [
        place(x, y, z, f"command_block[facing=north]{{Command:{command},auto:0b,TrackOutput:0b}}"),
        place(x + dx, y, z + dz, f"stone_button[face=wall,facing={facing}]"),
        label(
            x + 0.5 + dx * 0.65, y + 1.25, z + 0.5 + dz * 0.65, title, scale=label_scale, tag=tag
        ),
    ]


def success(condition: str) -> str:
    return f"execute if score @s cg_phase matches 1 {condition.strip()} run function craftgym:game/success"


def fail(condition: str) -> str:
    return f"execute if score @s cg_phase matches 1 {condition.strip()} run function craftgym:game/fail"


def grounded(volume: str, condition: str = "") -> str:
    return success(f"if entity {volume} if entity @s[nbt={{OnGround:1b}}] {condition}")


def plate(x: int, y: int, z: int) -> str:
    return place(x, y, z, "stone_pressure_plate")


def plate_condition(x: int, y: int, z: int) -> str:
    return f"if entity {box(x, y, z, 0, 1, 0)} if block {x} {y} {z} minecraft:stone_pressure_plate[powered=true]"


def clear_volume(
    x: int, z: int, low: int, high: int, radius: int = 12, depth: int = 25
) -> list[str]:
    # The fill command has a 32768-block limit; slice by height.
    return [
        fill(
            Point(x - radius, y, z - depth), Point(x + radius, min(y + 15, high), z + depth), "air"
        )
        for y in range(low, high + 1, 16)
    ]
