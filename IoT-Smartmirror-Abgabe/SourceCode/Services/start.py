from Services.Voice.VoiceService import VoiceService


def main():
    voice_service = VoiceService()

    try:
        voice_service.start()

        print("Sprachsteuerung aktiv. STRG+C zum Beenden.")

        while True:
            import time
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nBeende Sprachsteuerung...")

    finally:
        voice_service.shutdown()


if __name__ == "__main__":
    main()
