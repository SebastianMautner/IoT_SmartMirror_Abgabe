from pathlib import Path

from Services.Voice.recognition import VoskVoiceService

MODEL_PATH = Path.home() / "vosk-model-small-de-0.15"

def print_command(command: str):
    print(f"\nRecognized command: {command}")

def main():
    voice_service = VoskVoiceService(
        model_path=str(MODEL_PATH),
        on_command=print_command
    )

    print("Vosk Voice Recognition started.")
    print("Speak a command. Press CTRL+C to stop.")

    try:
        voice_service.start()

        while True:
            import threading
            threading.Event().wait(1)

    except KeyboardInterrupt:
        print("\nStopping voice recognition...")

    finally:
        voice_service.stop()
        print("Voice recognition stopped.")
        print(f"Audio errors:{voice_service.audio_errors}")
        print(f"Dropped Chuncks: {voice_service.dropped_chunks}")

if __name__ == "__main__":
    main()
