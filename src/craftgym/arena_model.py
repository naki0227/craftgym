"""Per-technique geometry and state hooks, separate from the game state machine."""

from dataclasses import dataclass, field

from craftgym.geometry import plate_condition


@dataclass
class Arena:
    geometry: list[str]
    start: str
    items: list[str]
    checks: list[str]
    mode: str
    tip: str
    ready: str
    entities: list[str] = field(default_factory=list)
    active: list[str] = field(default_factory=list)
    clear_area: bool = True
    setup: list[str] = field(default_factory=list)


def ready_plate(x: int, z: int) -> str:
    return plate_condition(x, 101, z)
