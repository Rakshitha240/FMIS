"""Tests for environment-based configuration selection."""

import unittest
from unittest.mock import patch

from config import get_config


class ConfigSelectionTests(unittest.TestCase):
    def test_default_is_development(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(get_config().__name__, "DevelopmentConfig")

    def test_known_environment(self):
        with patch.dict("os.environ", {"FLASK_CONFIG": "testing"}, clear=True):
            self.assertEqual(get_config().__name__, "TestingConfig")

    def test_unknown_environment_raises_error(self):
        with patch.dict("os.environ", {"FLASK_CONFIG": "unknown"}, clear=True):
            with self.assertRaises(RuntimeError):
                get_config()


if __name__ == "__main__":
    unittest.main()
