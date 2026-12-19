"""Data-driven course catalogue for a single-player training world."""

from dataclasses import dataclass

DIFFICULTIES = ("EASY / 初級", "NORMAL / 中級", "HARD / 上級")
FAMILIES = ("MLG", "CLUTCH", "PARKOUR", "BRIDGE")
COLORS = ("light_blue", "orange", "lime", "purple")


@dataclass(frozen=True)
class Course:
    id: int
    family: str
    level: int
    x: int
    z: int

    @property
    def key(self) -> str:
        return f"c{self.id:02d}"

    @property
    def title(self) -> str:
        return f"{self.family} · {DIFFICULTIES[self.level]}"

    @property
    def value(self) -> int:
        values = {
            "MLG": (12, 30, 55),
            "CLUTCH": (0, 1, 2),
            "PARKOUR": (1, 2, 3),
            "BRIDGE": (8, 12, 16),
        }
        return values[self.family][self.level]

    @property
    def timeout(self) -> int:
        return 900 if self.family in ("PARKOUR", "BRIDGE") else 400


COURSES = tuple(
    Course(1 + row * 3 + level, family, level, (level - 1) * 48, (row + 1) * 48)
    for row, family in enumerate(FAMILIES)
    for level in range(3)
)
