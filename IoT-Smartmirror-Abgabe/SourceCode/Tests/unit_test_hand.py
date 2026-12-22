
import unittest
from unittest.mock import Mock

from Services.Voice.Command_Handler import CommandHandler


class TestCommandHandlerInvalidParameters(unittest.TestCase):

    def setUp(self):
        self.cal_core = Mock()
        self.weather_core = Mock()
        self.radio_manager = Mock()
        self.registration_manager = Mock()

        self.handler = CommandHandler(
            self.cal_core,
            self.weather_core,
            self.radio_manager,
            self.registration_manager
        )

    # -------------------------
    # Fehlende Parameter
    # -------------------------

    def test_switch_calendar_without_parameter(self):
        success, message = self.handler.handle(
            "wechsele kalender zu"
        )

        self.assertFalse(success)
        self.assertTrue(message)
        self.cal_core.assert_not_called()

    def test_weather_without_city(self):
        success, message = self.handler.handle(
            "zeige mir das wetter in"
        )

        self.assertFalse(success)
        self.assertTrue(message)
        self.weather_core.assert_not_called()

    def test_play_without_station(self):
        success, message = self.handler.handle(
            "spiele"
        )

        self.assertFalse(success)
        self.assertTrue(message)
        self.radio_manager.play.assert_not_called()

    # -------------------------
    # Ungültige Parameter
    # -------------------------

    def test_play_with_unknown_station(self):
        success, message = self.handler.handle(
            "spiele irgendeinen unbekannten sender"
        )

        self.assertFalse(success)
        self.assertTrue(message)
        self.radio_manager.play.assert_not_called()

    def test_switch_to_unknown_calendar(self):
        self.cal_core.return_value = (
            False,
            "Kalender nicht gefunden."
        )

        success, message = self.handler.handle(
            "wechsele kalender zu unbekannt"
        )

        self.assertFalse(success)
        self.assertEqual(message, "Kalender nicht gefunden.")
        self.cal_core.assert_called_once()

    def test_weather_with_invalid_city(self):
        self.weather_core.return_value = (
            False,
            "Ort konnte nicht gefunden werden."
        )

        success, message = self.handler.handle(
            "zeige mir das wetter in xyzabc"
        )

        self.assertFalse(success)
        self.assertEqual(
            message,
            "Ort konnte nicht gefunden werden."
        )
        self.weather_core.assert_called_once()

    # -------------------------
    # Leere und unsinnige Eingaben
    # -------------------------

    def test_empty_command(self):
        success, message = self.handler.handle("")

        self.assertFalse(success)
        self.assertTrue(message)

    def test_whitespace_command(self):
        success, message = self.handler.handle("   ")

        self.assertFalse(success)
        self.assertTrue(message)

    def test_unknown_command(self):
        success, message = self.handler.handle(
            "öffne die garage"
        )

        self.assertFalse(success)
        self.assertTrue(message)


if __name__ == "__main__":
    unittest.main()
