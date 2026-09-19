from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class ManifestTests(unittest.TestCase):
    def test_operator_manifest_contract(self) -> None:
        manifest = json.loads(
            (ROOT / "reference/original_nca/operator_manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["graph"]["parameter_count_executable"], 1916)
        self.assertEqual(manifest["graph"]["parameter_count_paper"], 1854)
        self.assertEqual(manifest["schedule"]["executed_step_values"], list(range(50, 60)))
        self.assertEqual(manifest["state"]["shape"], [None, 32, 32, 6])
        self.assertEqual(manifest["readout"]["tie_break"], "lowest action index")

    def test_hanoi_is_absent_from_reference_manifest(self) -> None:
        text = (ROOT / "reference/original_nca/operator_manifest.json").read_text().lower()
        self.assertNotIn("hanoi", text)


if __name__ == "__main__":
    unittest.main()

