"""Concise, original practice instructions grounded in common Java mechanics."""

from dataclasses import dataclass

from craftgym.courses import Course


@dataclass(frozen=True)
class Guide:
    situation: str
    input: str
    source: str


# These are use cases, not claims of identical real-world layouts or certified skill.
GUIDES = {
    "water": Guide(
        "洞窟・高所からの落下", "真下の床が届く距離で水を置く。ネザーでは不可。", "fall"
    ),
    "powder": Guide("ネザーなど水を置けない環境", "床が届いたら粉雪を置き、中に入る。", "fall"),
    "boat": Guide(
        "水などがない高所からの落下", "床へ右クリックでボートを置き、すぐ船体へ右クリック。", "fall"
    ),
    "ladder": Guide("縦穴・壁沿いでの落下", "降下しながら壁の側面へハシゴを置き、掴む。", "fall"),
    "web": Guide("水なしで落下速度を抑える", "足元にクモの巣を置き、その中へ入る。", "fall"),
    "slime": Guide(
        "高所から安全に落下・反発して移動",
        "スライムに着地。反発させるときはShiftを押さない。",
        "fall",
    ),
    "hay": Guide(
        "村・建築現場での緊急着地", "干草を床に置いて着地。落下ダメージはゼロにならない。", "fall"
    ),
    "bed": Guide(
        "安全なディメンションでの緊急着地", "ベッドを置いて着地。完全無傷ではない。", "fall"
    ),
    "pearl": Guide("崖・空島での緊急転移", "地面や対岸に投げ、落下衝突より先に当てる。", "fall"),
    "wind": Guide("風チャージを使った緊急落下回避", "着地寸前に真下へ投げて落下を止める。", "wind"),
    "mace": Guide(
        "高所からのメイススマッシュ攻撃",
        "落下しながら標的を左クリック。成功すると落下がリセット。",
        "wind",
    ),
    "elytra": Guide(
        "高所からの緊急滑空・狭所飛行",
        "空中でジャンプを押して展開し、着地前に機首を上げる。",
        "flight",
    ),
    "block": Guide(
        "空島PvP・橋から落とされた時の復帰",
        "助走して壁に接近し、落下中に側面へブロックを置く。",
        "bridge",
    ),
    "mixed": Guide(
        "サバイバルの崖や競技アスレ", "縁まで助走し、次の足場へ。着地ごとに加速を調整。", "parkour"
    ),
    "four": Guide("最大級の水平ジャンプ", "ダッシュで縁まで寄ってからジャンプ。", "parkour"),
    "neo_single": Guide(
        "競技アスレで障害壁を迂回", "左右どちらでも、壁の側面を空中で回り込み着地。", "parkour"
    ),
    "neo_chest": Guide(
        "チェストの小さい当たり判定の練習",
        "左右どちらからでもチェストの側面を回り込む。",
        "parkour",
    ),
    "neo_bars": Guide(
        "細い鉄格子の当たり判定の練習",
        "左右どちらからでも独立した鉄格子の柱を回り込む。",
        "parkour",
    ),
    "neo_l": Guide("競技アスレで障害壁を迂回", "壁の左へ膨らみ、空中で右へ切り返す。", "parkour"),
    "neo_r": Guide("競技アスレで障害壁を迂回", "壁の右へ膨らみ、空中で左へ切り返す。", "parkour"),
    "neo_double": Guide(
        "競技アスレの長い障害壁", "助走し壁の側面ギリギリを回り、着地へ切り返す。", "parkour"
    ),
    "neo_triple": Guide(
        "競技アスレの高精度な長い障害壁", "縁で加速し、壁をこすらず最短の弧で回り込む。", "parkour"
    ),
    "neo_chain": Guide(
        "競技アスレの連続障害", "各着地で方向と助走を作り直し、次の壁を回る。", "parkour"
    ),
    "head": Guide(
        "低い天井下の高速移動・競技アスレ",
        "低い天井に入り、ダッシュしたまま縁で連続ジャンプ。",
        "head",
    ),
    "ice": Guide(
        "氷道や競技アスレでの精密着地", "加速しすぎないよう短く入力し、細い氷の足場へ。", "parkour"
    ),
    "full_shift": Guide(
        "サバイバルで安全に橋を架ける", "Shiftを押し続けて後退し、縁の側面に設置。", "bridge"
    ),
    "half_shift": Guide(
        "BedWars等で素早く橋を架ける", "縁でShift→置く→離すを1ブロックずつ繰り返す。", "bridge"
    ),
    "no_shift": Guide(
        "競技PvPでの高速な橋架け",
        "開始側に振り返り、足場の側面を狙う。Sで後退し、縁で右クリック。Shiftは押さない。",
        "bridge",
    ),
    "diagonal": Guide(
        "空島・崖の斜め方向へ最短で移動", "対岸に向けて横方向も交互に設置する。", "bridge"
    ),
    "up": Guide(
        "対戦で高所を取る・段差への橋架け",
        "後ろ向きに橋を伸ばし、ジャンプ中に足元へブロックを置いて段差を作る。道順は自由。",
        "bridge",
    ),
    "lava_boat": Guide(
        "ネザー溶岩湖の緊急横断（1.21.1）",
        "ボートを溶岩上に置き、燃える前に次の船体へ跳ぶ。",
        "boat",
    ),
    "lava_wind": Guide(
        "ネザー溶岩の裂け目を横断", "縁でダッシュジャンプし、地面の少し後ろへ風チャージ。", "wind"
    ),
    "wind_up": Guide(
        "建築・洞窟で段差を飛び越える", "足元へ風チャージを撃ち、空中で高い足場へ向かう。", "wind"
    ),
    "ice_boat": Guide(
        "ネザーの氷道で高速移動", "ボートに乗り、曲がる前に速度を落として向きを変える。", "boat"
    ),
    "riptide": Guide(
        "川・海・雨天での高速移動", "水に入り、激流トライデントを長押ししてから離す。", "riptide"
    ),
    "wind_burst": Guide(
        "複数のMobへのメイス連続スマッシュ",
        "落下攻撃→反発中に次の標的へ向き直す→落下攻撃。",
        "wind",
    ),
    "portal": Guide(
        "RTA序盤：黒曜石を掘らずネザーへ",
        "溶岩源を汲み、水流に接する枠の位置へ置いて固める。",
        "speedrun",
    ),
    "craft": Guide("RTA序盤：資材準備の操作短縮", "原木→板材・棒・作業台→鉄ツルハシ。", "speedrun"),
    "combat": Guide(
        "サバイバルやRTAで効率よくMobを倒す",
        "攻撃ゲージが戻ってから左クリック。斧と剣を比較。",
        "combat",
    ),
}

OVERRIDES = {
    ("CLUTCH", "ladder"): Guide(
        "空島・崖から落ちた時の壁面復帰",
        "ダッシュジャンプで接近し、落下中にハシゴを側面へ置く。",
        "fall",
    ),
    ("PARKOUR", "ladder"): Guide(
        "縦穴や競技アスレのハシゴへの飛び移り",
        "壁前のハシゴへジャンプして前進を続け、上まで登る。",
        "parkour",
    ),
    ("PARKOUR", "slime"): Guide(
        "高所から一段離れた上段へ移動", "スライムへ落下し、Shiftなしで跳ねて緑の足場へ。", "parkour"
    ),
    ("TRAVEL", "pearl"): Guide(
        "PvPや崖・空島での長距離転移",
        "毎回位置の異なる緑の足場へ1投。距離と高さで角度を変える。",
        "fall",
    ),
    ("TRAVEL", "elytra"): Guide(
        "山間・建築物の狭い隙間を滑空",
        "空中で展開し、2つの穴を順に通過後、緑の滑走路に着地。",
        "flight",
    ),
}

SOURCES = {
    "fall": "https://minecraft.wiki/w/Tutorial:Breaking_a_fall",
    "parkour": "https://minecraft.wiki/w/Tutorial:Parkour",
    "head": "https://parkour.gg/guides/jumps/head-hitter/",
    "wind": "https://feedback.minecraft.net/hc/en-us/articles/27547857163917-Minecraft-Java-Edition-1-21-Tricky-Trials",
    "bridge": "https://www.minecraft.net/en-us/article/how-speed-bridge-",
    "boat": "https://minecraft.wiki/w/Boat",
    "flight": "https://minecraft.wiki/w/Elytra",
    "riptide": "https://minecraft.wiki/w/Riptide",
    "speedrun": "https://minecraft.wiki/w/Tutorial:Speedrun",
    "combat": "https://minecraft.wiki/w/Melee_attack",
}


def guide(c: Course) -> Guide:
    override = OVERRIDES.get((c.family, c.technique))
    return override if override is not None else GUIDES[c.technique]
