"""Explicitly supported Minecraft target; never imply forward compatibility."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Target:
    version: str
    pack_format: int
    server_sha1: str


DEFAULT = Target("1.21.1", 48, "59353fb40c36d304f2035d51e7d6e6baa98dc05c")
TARGETS = {DEFAULT.version: DEFAULT}
