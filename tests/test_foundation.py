"""Cek keselarasan ZIP 01 (config) dengan ZIP 02 (data_contract)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "data_contract"))
from ar_data_contract import Registry, SKILLS  # noqa: E402


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class Foundation(unittest.TestCase):
    def test_settings_match_contract(self):
        settings = read("config/settings.json")
        common = read("data_contract/schemas/common.schema.json")["$defs"]
        example = read("data_contract/examples/long/project_config.json")
        self.assertEqual(settings["niches"], common["niche"]["enum"])
        self.assertEqual(settings["project_name"], example["project_name"])
        self.assertEqual(settings["primary_language"], example["locale"])
        self.assertEqual(settings["formats"]["shorts"]["target_duration_seconds"], 60)
        self.assertEqual(len(SKILLS), 13)

    def test_every_niche_and_short_limit(self):
        config = read("data_contract/examples/short/project_config.json")
        self.assertIn("documentary", config["niches"])
        self.assertEqual(Registry().errors("project_config", config), [])
        config["formats"]["short"]["max_duration_seconds"] = 61
        self.assertTrue(Registry().errors("project_config", config))


if __name__ == "__main__":
    unittest.main()
