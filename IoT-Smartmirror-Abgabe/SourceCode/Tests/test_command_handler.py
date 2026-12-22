from Services.Voice.Command_Handler import CommandHandler
from rapidfuzz import process, fuzz
STATIONS = {
    "bayern": "bayern3",
    "bayern drei": "bayern3",
    "bayern 3": "bayern3",
    "bayern3": "bayern3",

    "br": "br24",
    "br vierundzwanzig": "br24",
    "br 24": "br24",
    "b r vierundzwanzig": "br24",
    "br24": "br24",
    "vierundzwanzig": "br24",
    "b am vierundzwanzig": "br24",
    "wie er vierundzwanzig": "br24",
    "wie der vierundzwanzig": "br24",
    "wie r vierundzwanzig": "br24",
    "a b e r vielen von": "br24",
    "vielen von": "br24",
    "beer vierundzwanzig": "br24",
    "die er vielen von": "br24",
    "b am vielen": "br24",
    "b am": "br24",
    "wie er vielen": "br24",
    "wie r vielen": "br24",
    "b aufhebung von": "br24",
    "b aufhebung zwanzig": "br24",
    "b auf hier um zwanzig": "br24",
    "b aufhebung zahlen": "br24",
    "der b e r p a komplett": "br24",
    "der b e r p a kommt": "br24",
    "wird elea vier von fünf": "br24",
    "wird belehrt vier von fünf": "br24",
    "wird will er vier von fünf": "br24",

    "deutschlandfunk": "deutschlandfunk",
    "deutschland funk": "deutschlandfunk",
    "dlf": "deutschlandfunk",

    "radio gong": "radiogong",
    "gong": "radiogong",
    "radio":"radiogong",
    "radiogong": "radiogong"
}

def main():
    handler = CommandHandler(None, None, None, None)

    test_cases = [
        {
            "input": [
                "wechselte den kalender zuse bastian",
                "wechselte den kalender zu sebastian",
            ],
            "expected": ("switch_calendar", "sebastian")
        },
        {
            "input": [
                "spiele bayern erweisen",
                "spiele bayern"
            ],
            "expected": ("play_radio", "bayern3")
        },
        {
            "input": [
                "spiele br vierundzwanzig",
                "spiele wie er vierundzwanzig"
            ],
            "expected": ("play_radio", "br24")
        },
        {
            "input": [
                "radio shop",
                "radio stoppen"
            ],
            "expected": ("stop_radio", None)
        },
        {
            "input": [
                "Neuen kalender",
                "kalender",
                "kalender hinzufügen"
            ],
            "expected": ("add_calendar", None)
        }
    ]

    for test in test_cases:
        result = handler.resolve_candidates(test["input"])
        print(f"Input:    {test['input']}")
        print(f"Expected: {test['expected']}")
        print(f"Actual:   {result}")
        print(f"Passed:   {result == test['expected']}")
        print("-" * 50)

    candidates = [
       "spiele br vierundzwanzig",
       "spiele wie er vierundzwanzig"
    ]

    for candidate in candidates:
       print(f"\nInput: {candidate}")

       command_match = handler.match_command_prefix(candidate)
       print(f"Command match: {command_match}")

       if command_match:
          command, parameter, score = command_match
          print(f"Parameter: {parameter}")

          if command == "play_radio":
             print(f"Station match: {handler.resolve_station(parameter)}")

    print(f"Final result: {handler.resolve_candidates([candidate])}")

    print("Alias vorhanden:", "wie er vierundzwanzig" in STATIONS)

    print(
       "Direkter Match:",
        process.extractOne(
           "wie er vierundzwanzig",
           STATIONS.keys(),
           scorer=fuzz.WRatio
        )
    )

    print(
       "Klassen-Methode:",
       handler.resolve_station("wie er vierundzwanzig")
    )
if __name__ == "__main__":
    main()
