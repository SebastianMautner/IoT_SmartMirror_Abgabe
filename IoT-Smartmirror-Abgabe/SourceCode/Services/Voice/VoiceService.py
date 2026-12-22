# noqa: N999
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


from Services.Calendar.manager import cal_core
from Services.Calendar.Registration.registration_manager import (
    CalendarRegistrationManager,
)
from Services.Radio.radio import RadioManager
from Services.updater import show_alert
from Services.Weather.manager import weather_core

from .Command_Handler import CommandHandler
from .recognition import VoskVoiceService

MODEL_PATH = Path.home() / "vosk" / "model"
LOG_PATH = Path.home() / "mirror.log"


class VoiceService:
    def __init__(self):
        self.logger = setup_logger()
        self.radio_manager = RadioManager()

        self.registration_manager = CalendarRegistrationManager()

        self.command_handler = CommandHandler(
            cal_core=cal_core,
            weather_core=weather_core,
            radio_manager=self.radio_manager,
            registration_manager=self.registration_manager
        )

        self.voice_engine = VoskVoiceService(
            model_path=str(MODEL_PATH),
            on_command=self.process_command,
            logger=self.logger
        )

        self.started = False
        self.logger.info("VoiceService initialisiert.")

    def process_command(self, candidates: list[str]):
        self.logger.info("Erkannte Vosk-Kandidaten:")
        for candidate in candidates:
            self.logger.info("  - %s", candidate)

        try:
            result = self.command_handler.handle(candidates)
            if not isinstance(result, tuple) or len(result) != 2 or not isinstance(result[0], bool) or not isinstance(result[1], str):
                self.logger.error("Ungültige Rückgabe des CommandHandlers: %r", result)
                self._show_error("Something went wrong processing that command")
                return

            success, message = result

            if not success:
                self.logger.warning("Befehl fehlgeschlagen: %s", message)
                self._show_error(message)
            else:
                self.logger.info("Befehl erfolgreich: %s", message)

        except Exception:
            self.logger.exception(
                "Unerwarteter Fehler bei der Befehlsverarbeitung."
            )
            self._show_error("Command processing failed")

    def start(self):
        if self.started:
            return

        try:
            self.voice_engine.start()

            self.started = True
            self.logger.info("Voice Service Gestartet")

        except Exception:
            self.logger.error("Voice Service start failed")
            try:
               self.shutdown()
            except Exception:
               self.logger.exception("Shutdown after failure failed.")
            raise

    def shutdown(self):
        self.started = False
        first_error = None

        components = [
            ("Voice Engine", self.voice_engine.stop),
            ("Calendar Registration", self.registration_manager.stop),
            ("Radio Manager", self.radio_manager.stop),
        ]

        for name, shutdown_method in components:
            try:
                shutdown_method()
                self.logger.info(f"{name} gestoppt.")

            except Exception as error:  # noqa: BLE001
                self.logger.error(f"Fehler beim Stoppen von {name}: {error}")

                if first_error is None:
                    first_error = error

        if first_error is not None:
            raise first_error

    @staticmethod
    def _show_error(message: str):
        try:
            show_alert(message, 5000)
        except Exception as error:  # noqa: BLE001
            print(f"Fehler beim Anzeigen des Alerts: {error}")

def setup_logger() -> logging.Logger:
    log_dir = Path(__file__).resolve().parents[4] / "Logs"

    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("iot_smartmirror")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    if not logger.handlers:
        handler = RotatingFileHandler(
            log_dir / "voice-service.log",
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8"
        )

        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
