import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import frolow


class OnboardingTests(unittest.TestCase):
    def test_new_install_needs_setup(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(frolow, "CONFIG", Path(directory) / "config.json"):
            self.assertFalse(frolow.load_config()["setup_complete"])

    def test_existing_install_does_not_repeat_setup_after_upgrade(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"steam_key": "stored-key", "currency": "KZT",
                                        "key_intro_seen": True}), encoding="utf-8")
            with patch.object(frolow, "CONFIG", path):
                config = frolow.load_config()
            self.assertTrue(config["setup_complete"])
            self.assertEqual(config["currency"], "KZT")

    def test_unfinished_new_setup_remains_pending(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"setup_complete": False, "currency": "KZT"}), encoding="utf-8")
            with patch.object(frolow, "CONFIG", path):
                self.assertFalse(frolow.load_config()["setup_complete"])


if __name__ == "__main__":
    unittest.main()
