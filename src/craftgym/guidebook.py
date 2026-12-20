"""Opt-in Japanese instructions; a book replaces the repeated selection chat."""

from typing import Any

from craftgym.course_guides import guide
from craftgym.courses import Course
from craftgym.pack import encode


def content(c: Course, tip: str) -> dict[str, Any]:
    entry = guide(c)
    pages = [
        f"{c.title}\n\n使う場面\n{entry.situation}",
        f"操作\n\n{entry.input}",
        f"クリア条件\n\n{tip}",
        "結果後\n\n8番で再挑戦。9番でロビー。\nアスレは落下で自動再挑戦。",
    ]
    if c.family == "BRIDGE":
        pages.append(
            "橋の架け方\n\n青い足場の端まで進む。開始側に振り返り、足元の側面を狙う。Sで後退しながら右クリック。半シフトは縁だけShift。\n\nゴールの感圧板で計測終了。"
        )
    return {
        "title": {"raw": "練習ガイド"},
        "author": "CraftGym",
        "pages": [{"raw": encode({"text": page})} for page in pages],
    }


def book(c: Course, tip: str) -> str:
    return "minecraft:written_book[minecraft:written_book_content=" + encode(content(c, tip)) + "]"


def lectern(c: Course, tip: str) -> str:
    stack = {
        "id": "minecraft:written_book",
        "count": 1,
        "components": {"minecraft:written_book_content": content(c, tip)},
    }
    return (
        f"setblock {c.x + 17} 101 {c.z - 6} minecraft:lectern[facing=south,has_book=true]"
        + encode({"Book": stack, "Page": 0})
    )
