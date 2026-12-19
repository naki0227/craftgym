"""Small data pack writer. Generated commands stay readable on disk."""

import json
from pathlib import Path
from typing import Any


def component(text: str, color: str = "white", **props: Any) -> dict[str, Any]:
    return {"text": text, "color": color, **props}


def score(objective: str) -> dict[str, Any]:
    return {"score": {"name": "@s", "objective": objective}}


def encode(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


class Pack:
    def __init__(self, root: Path):
        self.root = root

    def json(self, path: str, value: Any) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def function(self, name: str, commands: list[str]) -> None:
        target = self.root / f"data/craftgym/function/{name}.mcfunction"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(commands) + "\n", encoding="utf-8")


def tell(*parts: Any) -> str:
    return "tellraw @s " + encode(["", *parts])


def action(*parts: Any) -> str:
    return "title @s actionbar " + encode(["", *parts])
