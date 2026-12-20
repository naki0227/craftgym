"""Generate isolated per-condition scoreboards and rolling-window calculations."""

from dataclasses import dataclass

from craftgym.courses import Course
from craftgym.pack import Pack, action, component, score, tell

METRICS = ("n", "wins", "hist", "recent", "streak", "best", "pb", "base")
WINDOW = 20
HISTORY_MOD = 1 << WINDOW
OUTGOING_BIT = 1 << (WINDOW - 1)


@dataclass
class Progress:
    """Executable reference model for scoreboard arithmetic."""

    attempts: int = 0
    wins: int = 0
    history: int = 0
    recent: int = 0
    streak: int = 0
    best: int = 0
    pb: int = 0
    baseline: int = 0

    def record(self, success: bool, ticks: int) -> None:
        if ticks < 1:
            raise ValueError("attempt duration must be positive")
        if self.history >= OUTGOING_BIT:
            self.recent -= 1
        self.history = (self.history * 2 + int(success)) % HISTORY_MOD
        self.attempts += 1
        if success:
            self.wins += 1
            self.recent += 1
            self.streak += 1
            self.best = max(self.best, self.streak)
            self.pb = min(self.pb or ticks, ticks)
            if self.attempts <= 10:
                self.baseline += 1
        else:
            self.streak = 0

    @property
    def rate(self) -> int:
        return self.recent * 100 // min(self.attempts, WINDOW) if self.attempts else 0


def objective(course: Course, metric: str) -> str:
    return f"cg_{course.key}_{metric}"


def init_commands(course: Course) -> list[str]:
    return [f"scoreboard objectives add {objective(course, m)} dummy" for m in METRICS]


def generate_stats(pack: Pack, course: Course) -> None:
    k = course.key

    def obj(metric: str) -> str:
        return objective(course, metric)

    def op(dst: str, operator: str, rhs: str) -> str:
        return f"scoreboard players operation @s {dst} {operator} @s {rhs}"

    n, wins, hist, recent, streak, best, pb, base = (obj(m) for m in METRICS)
    pack.function(f"{k}/ensure", [f"scoreboard players add @s {obj(m)} 0" for m in METRICS])
    pack.function(
        f"{k}/record",
        [
            f"function craftgym:{k}/ensure",
            f"execute if score @s {hist} matches {OUTGOING_BIT}.. run scoreboard players remove @s {recent} 1",
            f"scoreboard players operation @s {hist} *= #two cg_const",
            op(hist, "+=", "cg_result"),
            f"scoreboard players operation @s {hist} %= #history cg_const",
            f"scoreboard players add @s {n} 1",
            op(wins, "+=", "cg_result"),
            op(recent, "+=", "cg_result"),
            f"execute if score @s cg_result matches 0 run scoreboard players set @s {streak} 0",
            f"execute if score @s cg_result matches 1 run scoreboard players add @s {streak} 1",
            op(best, ">", streak),
            f"execute if score @s cg_result matches 1 if score @s {pb} matches 0 run {op(pb, '=', 'cg_time')}",
            f"execute if score @s cg_result matches 1 run {op(pb, '<', 'cg_time')}",
            f"execute if score @s {n} matches ..10 run {op(base, '+=', 'cg_result')}",
            "scoreboard players set @s cg_phase 2",
            "scoreboard players set @s cg_cd 24",
            f"function craftgym:{k}/calculate",
        ],
    )
    pack.function(
        f"{k}/calculate",
        [
            op("cg_window", "=", n),
            "scoreboard players operation @s cg_window < #window cg_const",
            op("cg_rate", "=", recent),
            "scoreboard players operation @s cg_rate *= #hundred cg_const",
            "execute if score @s cg_window matches 1.. run " + op("cg_rate", "/=", "cg_window"),
            op("cg_delta", "=", base),
            "scoreboard players operation @s cg_delta *= #ten cg_const",
            "scoreboard players operation @s cg_delta *= #minus cg_const",
            op("cg_delta", "+=", "cg_rate"),
        ],
    )
    # Only glanceable metrics in the persistent HUD. Detail remains available
    # from the physical stats button (and never needs to fill the actionbar).
    summary = [
        component("  "),
        score("cg_sec"),
        component("."),
        score("cg_dec"),
        component("秒", "gray"),
        component("  |  直近 ", "gray"),
        score(recent),
        component("/"),
        score("cg_window"),
    ]
    pack.function(
        f"{k}/feedback",
        [
            "execute if score @s cg_result matches 1 run "
            + action(component("成功", "green", bold=True), *summary),
            "execute if score @s cg_result matches 0 run "
            + action(component("失敗", "red", bold=True), *summary),
        ],
    )
    details = [
        "execute if score @s cg_phase matches 2 run "
        + tell(
            component("前回: "),
            score("cg_sec"),
            component("."),
            score("cg_dec"),
            component("秒  HP "),
            score("cg_health"),
            component("/20"),
        )
    ]
    if course.family == "CLUTCH":
        details.append(
            "execute if score @s cg_phase matches 2 run "
            + tell(component("落下中の設置: "), score("cg_airplaced"))
        )
    if course.technique in ("full_shift", "half_shift", "no_shift"):
        details.append(
            "execute if score @s cg_phase matches 2 run "
            + tell(
                component("Shift "),
                score("cg_shift_ticks"),
                component("t / 非Shift "),
                score("cg_free_ticks"),
                component("t / 切替 "),
                score("cg_shift_cycles"),
            )
        )
    rank_lines = [
        (0, 49, "Practice", "gray"),
        (50, 69, "Bronze", "gold"),
        (70, 84, "Silver", "white"),
        (85, 94, "Gold", "yellow"),
        (95, 100, "Master", "aqua"),
    ]
    stats = [
        f"function craftgym:{k}/ensure",
        f"function craftgym:{k}/calculate",
        tell(component(course.title, "aqua", bold=True)),
        tell(component("成功数: "), score(wins), component(" / "), score(n)),
        tell(
            component("直近20回: "),
            score("cg_rate"),
            component("% ("),
            score(recent),
            component("/"),
            score("cg_window"),
            component(")"),
        ),
        tell(component("連続: "), score(streak), component("  最高: "), score(best)),
        f"execute if score @s {pb} matches 1.. run "
        + tell(component("自己ベスト: "), score(pb), component(" ticks (20t = 1s)")),
        f"execute if score @s {n} matches 10.. run "
        + tell(component("最初の10回との成功率差: "), score("cg_delta"), component("pt")),
        f"execute if score @s {n} matches ..19 run "
        + tell(component("ランク測定には20回必要。", "gray")),
    ]
    for lo, hi, label, color in rank_lines:
        stats.append(
            f"execute if score @s {n} matches 20.. if score @s cg_rate matches {lo}..{hi} run "
            + tell(component("Rank: " + label, color, bold=True))
        )
    pack.function(f"{k}/stats", [*stats, *details])
