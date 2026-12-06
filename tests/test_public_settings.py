"""Tests for clean public defaults and language/voice configuration."""
import json
import tempfile
import unittest
from pathlib import Path

from core.config_store import AppConfig
from config.constants import VOICE_PRESETS
from utils.i18n import set_language, speech_locale, tr


class PublicSettingsTests(unittest.TestCase):
    def test_first_run_creates_key_free_settings(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            settings_path = Path(temp_dir) / "user_settings.json"
            config = AppConfig(str(settings_path))

            self.assertTrue(settings_path.is_file())
            self.assertEqual(config.get_api_key(), "")
            self.assertEqual(json.loads(settings_path.read_text(encoding="utf-8"))["api_key"], "")
            self.assertEqual(config.data["language"], "uk")

    def test_language_load_selects_a_matching_default_voice(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            settings_path = Path(temp_dir) / "user_settings.json"
            settings_path.write_text('{"language":"en"}', encoding="utf-8")

            config = AppConfig(str(settings_path))

            self.assertEqual(config.data["voice"], "guy_friendly")
            self.assertTrue(VOICE_PRESETS[config.data["voice"]]["voice_id"].startswith("en-"))

    def test_interface_catalog_switches_languages(self):
        set_language("en")
        self.assertEqual(tr("Зберегти зміни"), "Save changes")
        set_language("uk")
        self.assertEqual(tr("Зберегти зміни"), "Зберегти зміни")

    def test_speech_recognition_locale_follows_interface_language(self):
        self.assertEqual(speech_locale("uk"), "uk-UA")
        self.assertEqual(speech_locale("en"), "en-US")


if __name__ == "__main__":
    unittest.main()
