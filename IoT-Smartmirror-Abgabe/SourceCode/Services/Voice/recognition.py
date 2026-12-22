import json
import logging
import queue
import threading

import numpy as np
import sounddevice as sd  # pyright: ignore[reportMissingImports]
from scipy.signal import resample_poly  # pyright: ignore[reportMissingImports]
from vosk import KaldiRecognizer, Model  # pyright: ignore[reportMissingImports]


class VoskVoiceService:
    def __init__(
        self,
        on_command,
        model_path: str,
        logger: logging.Logger,
        sample_rate: int = 48000
    ):
        self.sample_rate = sample_rate
        self.model_sample_rate = 16000
        self.logger = logger

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, self.model_sample_rate)
        self.recognizer.SetMaxAlternatives(5)
        self.on_command = on_command

        self.audio_queue = queue.Queue(maxsize=100)
        self.stop_event = threading.Event()
        self.command_queue = queue.Queue(maxsize=10)
        self.audio_errors = 0
        self.dropped_chunks = 0

        self.stream = None
        self.worker = None
        self.command_worker = None

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            self.audio_errors += 1
        try:
            self.audio_queue.put_nowait(bytes(indata))
        except queue.Full:
            self.dropped_chunks += 1

    def _recognition_loop(self):
        while not self.stop_event.is_set():
            try:
                data = self.audio_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            audio = np.frombuffer(data, dtype=np.int16)

            # 48 kHz -> 16 kHz
            audio = resample_poly(audio, up=1, down=3)

            audio = audio.astype(np.int16)

            if self.recognizer.AcceptWaveform(audio.tobytes()):
                result = json.loads(self.recognizer.Result())

                alternatives = result.get("alternatives", [])

                if alternatives:
                    candidates = [
                        alternative["text"]
                        for alternative in alternatives
                        if alternative.get("text", "").strip()
                    ]
                else:
                    text = result.get("text", "").strip()
                    candidates = [text] if text else []

                if candidates:
                    self.command_queue.put(candidates)

    def _command_loop(self):
        while not self.stop_event.is_set():
            try:
                command = self.command_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            try:
                self.on_command(command)
            except Exception as error:  # noqa: BLE001
                raise RuntimeError(f"Command processing error: {error}")
            finally:
                self.command_queue.task_done()

    def start(self):
        if self.worker and self.worker.is_alive():
            return

        self.stop_event.clear()

        self.stream = sd.RawInputStream(
            device=1,
            samplerate=self.sample_rate,
            blocksize=0,
            dtype="int16",
            channels=1,
            latency="high",
            callback=self._audio_callback
        )

        self.stream.start()

        self.worker = threading.Thread(
            target=self._recognition_loop,
            daemon=True
        )
        self.worker.start()

        self.command_worker = threading.Thread(
            target=self._command_loop,
            daemon=True
        )
        self.command_worker.start()

    def stop(self):
        self.stop_event.set()

        if self.stream:
            stream = self.stream
            self.stream = None

            try:
                stream.stop()
            finally:
                stream.close()

        for attribute in ("worker", "command_worker"):
            thread = getattr(self, attribute, None)

            if thread is None:
                continue

            if thread.is_alive():
                thread.join(timeout=3)

            if thread.is_alive():
                raise RuntimeError(
                    f"{attribute} did not stop within 3 seconds"
                )

            setattr(self, attribute, None)
