import os
import pprint

from Services.Voice.recognition import VoskVoiceService
from Services.Voice.Command_Handler import CommandHandler


MODEL_PATH = os.path.expanduser("~/vosk-model-small-de-0.15")
SAMPLE_RATE = 48000


def main():
    # CommandHandler initialisieren
    handler = CommandHandler(None, None, None, None)

    def process_candidates(candidates: list[str]):
        print("\n" + "=" * 50)
        print("Vosk-Ergebnisse:")
        pprint.pprint(candidates)

        # Erkannte Alternativen auflösen
        result = handler.resolve_candidates(candidates)

        print("\nAufgelöster Befehl:")
        pprint.pprint(result)
        print("=" * 50)

    # Voice Service initialisieren
    voice_service = VoskVoiceService(
        on_command=process_candidates,
        model_path=MODEL_PATH,
        sample_rate=SAMPLE_RATE
    )

    print("Spracherkennung gestartet.")
    print("Sprich einen Befehl oder drücke Enter zum Beenden.\n")

    try:
        voice_service.start()
        input()
    except KeyboardInterrupt:
        print("\nTest wird beendet.")
    finally:
        voice_service.stop()
        print("Spracherkennung gestoppt.")


if __name__ == "__main__":
    main()
