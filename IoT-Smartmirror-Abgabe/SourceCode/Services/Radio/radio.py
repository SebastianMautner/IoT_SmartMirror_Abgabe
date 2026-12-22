import subprocess
import threading


class RadioManager:

    station_list: dict[str, str] = {  # noqa: RUF012
        "bayern3": "https://streams.br.de/bayern3_2.m3u",
        "br24": "https://streams.br.de/br24_2.m3u",
        "deutschlandfunk": "https://st01.sslstream.dlf.de/dlf/01/128/mp3/stream.mp3",
        "dlf": "https://st01.sslstream.dlf.de/dlf/01/128/mp3/stream.mp3",
        "radiogong": "http://frontend.streamonkey.net/gong-live/mp3-stream.m3u"
    }

    def __init__(self):
        self.player = None
        self.current_station = None
        self.lock = threading.Lock()

    def play(self, name: str) -> tuple[bool, str]:
        station = self.station_list.get(name.lower())

        if station is None:
            return (False, "Station not found")

        with self.lock:
            self._stop_player()

            try:
                self.player = subprocess.Popen(
                    [
                        "mpv",
                        "--no-video",
			            "--really-quiet",
                        station
                    ]
                )

                self.current_station = name.lower()

                return (True, f"Now playing {name}")

            except OSError:
                self.player = None
                self.current_station = None
                return (False, "Could not start radio")

    def stop(self) -> tuple[bool, str]:
        with self.lock:
            self._stop_player()

        return (True, "Radio stopped")

    def _stop_player(self):
        if self.player is None:
            return

        if self.player.poll() is None:
            self.player.terminate()

            try:
                self.player.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.player.kill()
                self.player.wait()

        self.player = None
        self.current_station = None

    def get_status(self) -> str:
        with self.lock:
            if self.player is None:
                return "Radio is stopped"

            if self.player.poll() is not None:
                self.player = None
                self.current_station = None
                return "Radio is stopped"

            return f"Playing {self.current_station}"
