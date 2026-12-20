"""Stable course IDs and independent training conditions."""

from dataclasses import dataclass, replace

DIFFICULTIES = ("初級", "中級", "上級")
FAMILIES = ("MLG", "CLUTCH", "PARKOUR", "TRAVEL", "BRIDGE", "RTA")
COLORS = ("light_blue", "orange", "lime", "cyan", "purple", "red")
FAMILY_NAMES = ("落下回避", "クラッチ", "アスレチック", "特殊移動", "ブリッジ", "RTA")


@dataclass(frozen=True)
class Course:
    id: int
    family: str
    technique: str
    name: str
    level: int
    value: int

    @property
    def key(self) -> str:
        return f"c{self.id:02d}"

    @property
    def x(self) -> int:
        return 192 + ((self.id - 1) % 8) * 64

    @property
    def z(self) -> int:
        return 64 + ((self.id - 1) // 8) * 64

    @property
    def title(self) -> str:
        return f"{self.name} · {DIFFICULTIES[self.level]}"

    @property
    def timeout(self) -> int:
        return (
            1800
            if self.family == "RTA"
            else 900
            if self.family in ("PARKOUR", "BRIDGE", "TRAVEL")
            else 600
        )

    @property
    def stay_on_result(self) -> bool:
        return self.family in ("MLG", "CLUTCH")

    @property
    def auto_retry(self) -> bool:
        return self.family == "PARKOUR"


# Preserve existing IDs. v0.2 uses a fresh world because the arena geometry and timing
# baseline change; no old score is silently presented as an equivalent condition.
BASE = (
    ("MLG", "water", "水バケツ", 0, 12),
    ("MLG", "water", "水バケツ", 1, 30),
    ("MLG", "water", "水バケツ", 2, 55),
    ("CLUTCH", "block", "ブロッククラッチ", 0, 0),
    ("CLUTCH", "block", "ブロッククラッチ", 1, 1),
    ("CLUTCH", "block", "ブロッククラッチ", 2, 2),
    ("PARKOUR", "mixed", "総合アスレ", 0, 2),
    ("PARKOUR", "mixed", "総合アスレ", 1, 3),
    ("PARKOUR", "mixed", "総合アスレ", 2, 4),
    ("BRIDGE", "speed", "スピードブリッジ", 0, 8),
    ("BRIDGE", "speed", "スピードブリッジ", 1, 12),
    ("BRIDGE", "speed", "スピードブリッジ", 2, 16),
)

# Each named technique is a separate record. Technique form cannot be certified
# from vanilla input telemetry; bridge names label the exercise and instructions.
EXTRA = (
    ("MLG", "powder", "粉雪バケツ", 1, 30),
    ("MLG", "boat", "ボート着地", 1, 30),
    ("MLG", "minecart", "トロッコ着地", 2, 30),
    ("MLG", "ladder", "ハシゴ着地", 1, 30),
    ("MLG", "web", "クモの巣着地", 1, 30),
    ("MLG", "slime", "スライム着地", 1, 30),
    ("MLG", "scaffold", "足場ブロック着地", 1, 30),
    ("MLG", "vine", "ツタ着地", 2, 30),
    ("MLG", "honey", "ハチミツ減速", 2, 20),
    ("MLG", "pearl", "エンダーパール着地", 1, 30),
    ("MLG", "wind", "ウィンドチャージ着地", 2, 30),
    ("MLG", "mace", "メイス着地", 2, 25),
    ("MLG", "elytra", "エリトラ展開", 1, 40),
    ("MLG", "horse", "騎乗着地", 2, 30),
    ("MLG", "hay", "干草の俵", 0, 20),
    ("MLG", "bed", "ベッド着地", 1, 12),
    ("CLUTCH", "chain", "連続ブロック", 2, 1),
    ("CLUTCH", "wall", "壁クラッチ", 1, 1),
    ("CLUTCH", "knockback", "ノックバック", 2, 0),
    ("CLUTCH", "combo", "連続ノックバック", 2, 1),
    ("CLUTCH", "ladder", "ハシゴクラッチ", 1, 1),
    ("CLUTCH", "trapdoor", "トラップドア", 2, 1),
    ("CLUTCH", "water_wall", "水バケツ壁復帰", 2, 1),
    ("CLUTCH", "pearl", "パール場外復帰", 1, 2),
    ("CLUTCH", "wind", "風チャージ場外復帰", 2, 0),
    ("PARKOUR", "four", "4マスジャンプ", 1, 4),
    ("PARKOUR", "neo_l", "シングルネオ 左", 1, 1),
    ("PARKOUR", "neo_r", "シングルネオ 右", 1, 1),
    ("PARKOUR", "neo_double", "ダブルネオ", 2, 2),
    ("PARKOUR", "neo_triple", "トリプルネオ", 2, 3),
    ("PARKOUR", "neo_chain", "連続ネオ", 2, 1),
    ("PARKOUR", "head", "頭打ちジャンプ", 1, 1),
    ("PARKOUR", "ladder", "ハシゴジャンプ", 1, 2),
    ("PARKOUR", "fence", "フェンスジャンプ", 1, 2),
    ("PARKOUR", "bars", "鉄格子ジャンプ", 2, 2),
    ("PARKOUR", "trapdoor", "トラップドアジャンプ", 1, 2),
    ("PARKOUR", "chain", "チェーンジャンプ", 2, 2),
    ("PARKOUR", "ice", "氷上ジャンプ", 2, 3),
    ("PARKOUR", "slime", "スライム反発", 1, 1),
    ("PARKOUR", "momentum", "短い助走・後方モメンタム", 2, 4),
    ("TRAVEL", "lava_boat", "溶岩ボート渡り", 2, 12),
    ("TRAVEL", "lava_wind", "ウィンドチャージ溶岩渡り", 2, 7),
    ("TRAVEL", "wind_up", "ウィンドチャージ高所", 1, 4),
    ("TRAVEL", "lily", "スイレンの葉渡り", 1, 12),
    ("TRAVEL", "strider", "ストライダー溶岩移動", 2, 12),
    ("TRAVEL", "pearl", "パール対岸移動", 1, 18),
    ("TRAVEL", "ice_boat", "氷上ボートドリフト", 1, 1),
    ("TRAVEL", "riptide", "激流トライデント", 1, 14),
    ("TRAVEL", "water_climb", "水バケツ壁登り", 2, 7),
    ("TRAVEL", "elytra", "エリトラ狭所通過", 2, 1),
    ("TRAVEL", "wind_burst", "メイス Wind Burst", 2, 1),
    ("BRIDGE", "god", "ゴッドブリッジ練習", 2, 16),
    ("BRIDGE", "telly", "テリーブリッジ練習", 2, 18),
    ("BRIDGE", "breezily", "ブリージリー練習", 2, 14),
    ("BRIDGE", "moonwalk", "ムーンウォーク練習", 2, 16),
    ("BRIDGE", "diagonal", "斜めブリッジ", 1, 12),
    ("BRIDGE", "up", "上昇ブリッジ", 2, 12),
    ("BRIDGE", "jump", "ジャンプブリッジ", 2, 16),
    ("BRIDGE", "clutch", "ブリッジ中クラッチ", 2, 12),
    ("RTA", "portal", "溶岩ネザーゲート", 2, 1),
    ("RTA", "craft", "高速クラフト", 0, 1),
    ("RTA", "combat", "剣・斧戦闘", 1, 1),
    ("RTA", "barter", "ピグリン交易", 1, 1),
    ("RTA", "pearl", "パール投擲精度", 1, 15),
    # Preserve existing IDs; a nonlethal-height boat drill lets players isolate the two clicks.
    ("MLG", "boat", "ボート着地・低高度", 0, 8),
    ("PARKOUR", "neo_chest", "チェストネオ", 0, 1),
    ("PARKOUR", "neo_bars", "鉄格子ネオ", 0, 1),
)

# v0.3: keep IDs stable but do not advertise redundant or speculative exercises.
# Retired designs can be revisited after there is a meaningful mechanic and a play test.
RETIRED_IDS = frozenset(
    {
        15,
        19,
        20,
        21,
        26,
        29,
        30,
        31,
        32,
        34,
        35,
        36,
        37,
        40,
        46,
        47,
        48,
        49,
        52,
        56,
        57,
        61,
        64,
        65,
        66,
        67,
        70,
        71,
        75,
    }
)
REVISED: dict[int, dict[str, str | int]] = {
    1: {"name": "水バケツ 12マス"},
    2: {"name": "水バケツ 30マス"},
    3: {"name": "水バケツ 55マス"},
    4: {"name": "壁クラッチ 6マス離れ", "value": 20},
    5: {"name": "壁クラッチ 7マス離れ", "value": 26},
    6: {"name": "壁クラッチ 8マス離れ", "value": 34},
    7: {"name": "総合 基礎"},
    8: {"name": "総合 精密"},
    9: {"name": "総合 4マス連続"},
    10: {"technique": "full_shift", "name": "全シフト 12マス", "value": 12},
    11: {"technique": "half_shift", "name": "半シフト 12マス", "value": 12},
    12: {"technique": "no_shift", "name": "ノーシフト 12マス", "value": 12},
    13: {"name": "粉雪バケツ", "level": 1},
    14: {"name": "ボート着地 30マス", "level": 2},
    17: {"level": 0},
    18: {"level": 0},
    25: {"name": "エリトラ緊急展開", "level": 1, "value": 24},
    27: {"name": "干草で軽減"},
    28: {"name": "ベッドで軽減", "level": 0},
    33: {"name": "ハシゴクラッチ", "value": 26, "level": 2},
    38: {"name": "4マス単発", "level": 1},
    39: {"level": 1, "technique": "neo_single", "name": "シングルネオ"},
    40: {"level": 1},
    44: {"name": "連続頭打ち", "level": 1},
    45: {"level": 2},
    50: {"name": "氷の精密ジャンプ", "level": 0},
    51: {"name": "スライム反発上昇", "level": 1},
    53: {"name": "溶岩ボート"},
    54: {"name": "風チャージ 溶岩"},
    55: {"name": "風チャージ 高所", "level": 1},
    58: {"name": "可変パール 3×3"},
    63: {"name": "メイス 風バースト"},
    68: {"name": "斜めブリッジ"},
    69: {"name": "階段ブリッジ"},
    73: {"name": "原木から鉄ピッケル"},
    74: {"name": "斧・剣のクールダウン", "level": 0},
    76: {"family": "TRAVEL", "technique": "pearl", "name": "可変パール 1×1", "level": 2},
    77: {"name": "ボート着地 8マス"},
}


def catalogue() -> tuple[Course, ...]:
    active = []
    for i, spec in enumerate(BASE + EXTRA, 1):
        if i in RETIRED_IDS:
            continue
        original = Course(i, *spec)
        changes = REVISED.get(i, {})
        # Explicit conversion keeps the source definition typed and IDs stable.
        active.append(
            replace(
                original,
                family=str(changes.get("family", original.family)),
                technique=str(changes.get("technique", original.technique)),
                name=str(changes.get("name", original.name)),
                level=int(changes.get("level", original.level)),
                value=int(changes.get("value", original.value)),
            )
        )
    return tuple(active)


COURSES = catalogue()


def menu_courses(family: str) -> tuple[Course, ...]:
    # Related heights/target sizes belong beside each other in the menu.
    return tuple(
        sorted(
            (c for c in COURSES if c.family == family),
            key=lambda c: (
                14 if c.id == 77 else 58 if c.id == 76 else c.id,
                c.level,
            ),
        )
    )
