"""Parkour and bridge drills with physical start and finish lines."""

from craftgym.arena_model import Arena, ready_plate
from craftgym.courses import Course
from craftgym.geometry import Point, box, fail, fill, place, plate, plate_condition, success


def pad(
    x: int, z: int, half: int = 2, length: int = 3, y: int = 100, material: str = "smooth_quartz"
) -> str:
    return fill(Point(x - half, y, z), Point(x + half, y, z + length - 1), material)


def start_pad(c: Course) -> list[str]:
    return [pad(c.x, c.z - 24, 2, 7, material="cyan_concrete"), plate(c.x, 101, c.z - 20)]


def parkour(c: Course) -> Arena:
    x, z, k = c.x, c.z, c.technique
    g = start_pad(c)
    finish_x, finish_z, finish_y = x, z, 100
    tip = "感圧板から開始・緑の感圧板へ"
    if k.startswith("neo"):
        length = c.value
        count = 3 if k == "neo_chain" else 1
        cursor = z - 17
        g.append(pad(x, cursor, 0, 5))
        cursor += 5
        for i in range(count):
            g.append(
                fill(Point(x, 100, cursor), Point(x, 104, cursor + length - 1), "deepslate_tiles")
            )
            # Block the opposite side for explicit left/right variants, never the intended side.
            if k in ("neo_l", "neo_r"):
                blocked = x + (1 if k == "neo_l" else -1)
                g.append(
                    fill(
                        Point(blocked, 100, cursor),
                        Point(blocked, 104, cursor + length - 1),
                        "deepslate_tiles",
                    )
                )
            cursor += length
            g.append(pad(x, cursor, 0, 2 if i < count - 1 else 5))
            cursor += 2 if i < count - 1 else 5
        finish_z = cursor - 2
        tip = "壁の横を回り込む。壁の上や外周を踏まない"
    elif k == "head":
        # Match the first gap to the others, and enter the low ceiling before takeoff.
        # Otherwise the ceiling's front face blocks forward motion in the first jump.
        g.extend(
            [
                pad(x, z - 17, 2, 1, material="cyan_concrete"),
                fill(Point(x - 1, 103, z - 19), Point(x + 1, 103, z - 17), "deepslate_tiles"),
            ]
        )
        for dz in (-15, -11, -7, -3, 1, 5):
            g.append(pad(x, z + dz, 1, 3))
            g.append(
                fill(
                    Point(x - 1, 103, z + dz - 1), Point(x + 1, 103, z + dz + 2), "deepslate_tiles"
                )
            )
        finish_z = z + 8
        g.append(pad(x, finish_z, 1, 3, material="emerald_block"))
        finish_z += 1
        tip = "ダッシュし、足場の縁でジャンプ。1マスの空白を連続で渡る"
    elif k == "ladder":
        g.extend(
            [
                pad(x, z - 13, 1, 3),
                fill(Point(x - 1, 100, z - 6), Point(x + 1, 105, z - 6), "deepslate_tiles"),
                fill(Point(x - 1, 101, z - 7), Point(x + 1, 105, z - 7), "ladder[facing=north]"),
                pad(x, z - 5, 1, 4, y=105, material="emerald_block"),
            ]
        )
        finish_z, finish_y = z - 3, 105
        tip = "壁前のハシゴを掴み、上の足場へ登る"
    elif k in ("fence", "bars", "trapdoor", "chain"):
        block = {
            "fence": "oak_fence",
            "bars": "iron_bars",
            "trapdoor": "oak_trapdoor[half=top,open=false]",
            "chain": "chain[axis=y]",
        }[k]
        for dz in (-15, -12, -9, -6, -3, 0):
            g.append(place(x, 100, z + dz, block))
        g.append(pad(x, z + 3, 1, 4, material="emerald_block"))
        finish_z = z + 5
        tip = "細い足場を連続で渡る"
    elif k == "ice":
        for i, dz in enumerate((-15, -9, -3, 3, 9)):
            g.append(pad(x + (i % 2), z + dz, 1, 3, material="packed_ice"))
        finish_z = z + 13
        g.append(pad(x, finish_z, 2, 4, material="emerald_block"))
        finish_z += 2
        tip = "慣性を残し、着地点を先に調整する"
    elif k == "slime":
        g.extend(
            [
                *[pad(x, z - 18 + i, 1, 1, y=100 + i) for i in range(1, 6)],
                pad(x, z - 10, 1, 4, y=98, material="slime_block"),
                pad(x, z - 3, 2, 4, y=101, material="emerald_block"),
            ]
        )
        finish_z, finish_y = z - 1, 101
        tip = "スライムで反発し、緑の足場へ移動"
    elif k == "momentum":
        # Deliberately tiny run-up with a backwall on the final takeoff.
        g.extend(
            [
                pad(x, z - 14, 0, 1),
                place(x, 101, z - 15, "deepslate_tiles"),
                pad(x, z - 9, 1, 4, material="emerald_block"),
            ]
        )
        finish_z = z - 7
        tip = "短い助走で加速し、4マスの空白を越える"
    elif k == "four":
        for dz in (-13, -6, 1):
            g.append(pad(x, z + dz, 1, 3))
        g.append(pad(x, z + 8, 2, 5, material="emerald_block"))
        finish_z = z + 10
        tip = "4マスの空白を3回越える。着地後に助走を作り直す"
    else:
        # Real mixed route; easier levels have wide landings, not repeated identical squares.
        # Start ends at -18; subsequent gaps are 2–3, alternating alignment and surfaces.
        for i, (dx, dz, material) in enumerate(
            (
                (0, -15, "smooth_quartz"),
                (1, -9, "packed_ice"),
                (-1, -3, "smooth_quartz"),
                (1, 3, "smooth_quartz"),
                (0, 7, "emerald_block"),
            )
        ):
            if c.level == 2 and i in (1, 2):
                dx = 2 if i == 1 else -1
            half = 1 if c.level == 0 else 0 if i in (1, 3) else 1
            g.append(pad(x + dx, z + dz, half, 3, material=material))
        # Low ceiling on the penultimate pad forces controlled takeoff.
        g.append(fill(Point(x, 103, z + 3), Point(x + 2, 103, z + 5), "deepslate_tiles"))
        finish_z = z + 8
        tip = "幅の違う足場・氷・頭打ちを組み合わせた短い総合コース"
    g.append(plate(finish_x, finish_y + 1, finish_z))
    return Arena(
        g,
        f"{x + 0.5} 101 {z - 22.5} 0 0",
        [],
        [
            success(plate_condition(finish_x, finish_y + 1, finish_z)),
            fail("unless entity " + box(x - 11, 90, z - 27, 22, 35, 54)),
        ],
        "adventure",
        tip,
        ready_plate(x, z - 20),
        clear_area=False,
    )


def bridge(c: Course) -> Arena:
    x, z, k = c.x, c.z, c.technique
    g = start_pad(c)
    finish_z = z - 18 + c.value + 1
    finish_x = x + (6 if k == "diagonal" else 0)
    finish_y = 104 if k == "up" else 100
    g.append(pad(finish_x, finish_z, 2, 5, y=finish_y, material="emerald_block"))
    g.append(plate(finish_x, finish_y + 1, finish_z + 2))
    tip = "指定フォームで橋を作り、緑の感圧板へ。フォーム自体は自動判定しない"
    active: list[str] = []
    if k == "clutch":
        g.append(
            place(
                x - 4,
                102,
                z - 10,
                'dispenser[facing=east]{Items:[{Slot:0b,id:"minecraft:arrow",count:4}]}',
            )
        )
        active = [
            f"execute if score @s cg_flag matches 0 if entity {box(x - 2, 101, z - 12, 4, 2, 4)} run {place(x - 5, 102, z - 10, 'redstone_block')}",
            f"execute if block {x - 5} 102 {z - 10} minecraft:redstone_block run scoreboard players set @s cg_flag 1",
        ]
        tip = "橋の途中に矢のノックバックがある。落ちずに復帰してゴール"
    return Arena(
        g,
        f"{x + 0.5} 101 {z - 22.5} 0 0",
        ["minecraft:white_concrete 64"],
        [
            success(
                plate_condition(finish_x, finish_y + 1, finish_z + 2)
                + f" if score @s cg_placed matches {max(1, c.value - 4)}.."
            ),
            fail("unless entity " + box(x - 12, 90, z - 27, 24, 35, 54)),
        ],
        "survival",
        tip,
        ready_plate(x, z - 20),
        active=active,
    )
