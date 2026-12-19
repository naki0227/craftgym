import json
import tempfile
import unittest
from pathlib import Path

from craftgym.build import build


class BuildTest(unittest.TestCase):
    def test_target_pack_format(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            build(output)
            metadata = json.loads((output / "pack.mcmeta").read_text())
            self.assertEqual(metadata["pack"]["pack_format"], 48)
