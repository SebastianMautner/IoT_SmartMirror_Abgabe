
import socket
import subprocess
import sys
import threading
from pathlib import Path

from ...updater import show_alert

SOURCE_ROOT = Path(__file__).resolve().parents[3]

WEBAPP_PORT = 8765
WEBAPP_LIFETIME = 600       # 10 Minuten
ALERT_DURATION = 30000     # 30 Sekunden
#LOG_FILE = Path.home() / "calendar_registration.log"

class CalendarRegistrationManager:

    def __init__(self):
        self.process: subprocess.Popen | None = None
        self.timer: threading.Timer | None = None
        self.lock = threading.Lock()
        #self.log_file = open(LOG_FILE, "a")
        self.show_alert = show_alert

        hostname = socket.gethostname().removesuffix(".local")
        self.url = f"http://{hostname}.local:{WEBAPP_PORT}"

    def start(self) -> tuple[bool, str]:
        with self.lock:

            # Läuft bereits eine Instanz?
            if self.process is not None and self.process.poll() is None:
                return (True, self.url)

            # Alten Timer entfernen
            if self.timer is not None:
                self.timer.cancel()
                self.timer = None

            # WebApp als separaten Prozess starten
            self.process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "Services.Calendar.Registration.webapp.app"
                ],
                cwd=SOURCE_ROOT,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            # Automatisches Beenden nach 10 Minuten
            self.timer = threading.Timer(
                WEBAPP_LIFETIME,
                self.stop
            )
            self.timer.daemon = True
            self.timer.start()

            url = self.url

        # Alert außerhalb des Locks auslösen
        try:
            self.show_alert(
                f"Kalenderregistrierung: {url}",
                ALERT_DURATION
            )
        except Exception:  # noqa: BLE001
            self.stop()
            return (False, "Something went wrong")

        return (True, url)

    def stop(self) -> None:
        with self.lock:

            # Timer beenden
            if self.timer is not None:
                self.timer.cancel()
                self.timer = None

            #if self.log_file:
                #self.log_file.close()
                #self.log_file = None

            # WebApp-Prozess beenden
            if self.process is not None:

                if self.process.poll() is None:
                    self.process.terminate()

                    try:
                        self.process.wait(timeout=5)

                    except subprocess.TimeoutExpired:
                        self.process.kill()
                        self.process.wait()

                self.process = None

    def is_running(self) -> bool:
        with self.lock:
            return (
                self.process is not None
                and self.process.poll() is None
            )
