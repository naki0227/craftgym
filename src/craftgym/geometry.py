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
    line_width: int = 100,
) -> str:
    value = encode(encode(component(text, color, bold=True)))
    return (
        f"summon minecraft:text_display {x} {y} {z} "
        f'{{text:{value},billboard:"center",alignment:"center",shadow:1b,background:0,'
        f'Tags:["{tag}"],view_range:0.15f,line_width:{line_width},transformation:{{translation:[0f,0f,0f],'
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
    label_scale: float = 0.9,
    facing: str = "north",
    floor_mount: bool = False,
) -> list[str]:
    command = encode(f"execute as @p[distance=..6] at @s run function craftgym:{function}")
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[facing]
    block = f"command_block[facing=north]{{Command:{command},auto:0b,TrackOutput:0b}}"
    # A strongly powered full support block activates its command block below.
    # Keep a real wall button; the command block is embedded in the floor.
    if floor_mount:
        structure = [
            place(x, y, z, "polished_deepslate"),
            place(x, y - 1, z, block),
        ]
        decoration: list[str] = []
    else:
        structure = [place(x, y, z, block)]
        # High/isolated start controls retain their exact original collision.
        # A matching block display skins only the existing command cube.
        decoration = [
            f"summon minecraft:block_display {x} {y} {z} "
            f'{{block_state:{{Name:"minecraft:polished_deepslate"}},Tags:["{tag}"],'
            "view_range:0.15f,transformation:{translation:[-0.002f,-0.002f,-0.002f],"
            "scale:[1.004f,1.004f,1.004f],left_rotation:[0f,0f,0f,1f],"
            "right_rotation:[0f,0f,0f,1f]}}"
        ]
    return [
        *structure,
        place(x + dx, y, z + dz, f"stone_button[face=wall,facing={facing}]"),
        label(
            x + 0.5 + dx * 0.65,
            y + 1.12,
            z + 0.5 + dz * 0.65,
            title,
            scale=label_scale,
            tag=tag,
        ),
        *decoration,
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
