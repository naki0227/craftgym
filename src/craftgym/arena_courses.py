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
        # One-block-wide, two-block-long landings at alternating lateral offsets.
        # Every gap is three blocks; players need to control ice momentum.
        g.append(pad(x, z - 17, 1, 6, material="packed_ice"))
        for dx, dz in ((0, -8), (1, -3), (0, 2)):
            g.append(pad(x + dx, z + dz, 0, 2, material="packed_ice"))
        finish_z = z + 7
        g.append(pad(x, finish_z, 0, 3, material="emerald_block"))
        finish_z += 1
        tip = "氷の慣性を調整。幅1マス・長さ2マスの足場と3マスの空白を連続で渡る。"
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
        route = {
            0: ((0, -15, 1), (1, -10, 1), (-1, -5, 1), (0, 0, 1), (0, 5, 1)),
            1: ((0, -14, 1), (1, -8, 0), (-1, -3, 0), (0, 3, 0), (0, 9, 1)),
            2: ((0, -13, 1), (0, -6, 1), (0, 1, 0), (0, 8, 0), (0, 15, 1)),
        }[c.level]
        for i, (dx, dz, half) in enumerate(route):
            material = "emerald_block" if i == len(route) - 1 else "smooth_quartz"
            g.append(pad(x + dx, z + dz, half, 3, material=material))
        finish_z = z + route[-1][1] + 1
        tip = ("2マスの基本ジャンプ", "2〜3マスと幅1マスの精密ジャンプ", "4マスの空白を連続で渡る")[
            c.level
        ]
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
