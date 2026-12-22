import json
from pathlib import Path

from rapidfuzz import fuzz, process  # pyright: ignore[reportMissingImports]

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


COMMANDS = {
    "switch_calendar": [
        "wechsle kalender zu",
	"wechsele kalender zu",
	"wechsele den kalender zu",
        "wechsle den kalender zu",
        "wechselte den kalender zu",
        "wechselte kalender zu",
        "wechseln sie den kalender zu",
        "wechseln sie kalender zu",
        "wechseln kalender zu",
        "wechsle kalender",
        "wechsler kalender zu",
        "wechsle kalender zu",
        "wechsele kalender zu",
        "wechsel kalender zu",
        "wechsel den kalender zu",
        "wechsle den kalender zu",
        "wechsele den kalender zu",
        "wechselte kalender zu",
        "wechselte den kalender zu",
    ],
    "show_weather": [
        "zeige mir das wetter in",
        "zeige mir wetter in",
        "zeige das wetter in",
        "wetter in",
    ],
    "play_radio": [
        "spiele",
        "spiel",
        "spielen",
	"spiegel",
        "spiele radio",
        "spiel radio",
    ],
    "stop_radio": [
        "radio stoppen",
        "musik stoppen",
    ],
    "add_calendar": [
        "kalender hinzufügen",
        "kalender hinzuzufügen",
        "neuen kalender hinzufügen",
        "neuen kalender hinzuzufügen",
	"neuen kalender",
	"neu kalender",
	"über twitter",
	"evident wieder",
	"wir sind wieder da",
	"gewinnt weiter",
	"wir sind wieder",
	"ein für viele",
	"ein finden",
	"ein vervielfacht",
	"einfügen",
	"ein vervielfältigen",
    ],
}

LIST_FILE = (
    Path(__file__).resolve().parents[3]
    / "Config"
    / "calendars.json"
)


class CommandHandler:
    def __init__(
        self,
        cal_core,
        weather_core,
        radio_manager,
        registration_manager
    ):
        self.cal_core = cal_core
        self.weather_core = weather_core
        self.radio = radio_manager
        self.registration = registration_manager

    def handle(self, candidates: list[str]) -> tuple[bool, str]:
        result = self.resolve_candidates(candidates)

        if result is None:
            return (False, "Command not recognized")

        command, parameter = result

        if command == "switch_calendar":
            if not parameter or parameter is None or not isinstance(parameter, str):
                return False, "Please enter a calendar name."

            return self.cal_core(parameter)

        elif command == "show_weather":
            if not parameter or parameter is None:
                return False, "Please enter a location"
            return self.weather_core(parameter)

        elif command == "play_radio":
            if not parameter or parameter is None or not isinstance(parameter, str):
                return False, "Please enter a station."

            return self.radio.play(parameter)

        elif command == "add_calendar":
            return self.registration.start()

        elif command == "stop_radio":
            return self.radio.stop()

        return (False, f"HOW?; {command}")

    def match_command_prefix(self, text: str):
        words = text.lower().split()

        best_match = None
        best_score = 0

        for command, aliases in COMMANDS.items():
            for alias in aliases:
                alias_words = alias.split()
                alias_length = len(alias_words)

                # Kleine Abweichungen in der Wortanzahl erlauben
                for length in range(
                    max(1, alias_length - 1),
                    min(len(words), alias_length + 1) + 1
                ):
                    prefix = " ".join(words[:length])
                    score = fuzz.ratio(alias, prefix)

                    if score > best_score:
                        best_score = score
                        best_match = (
                            command,
                            " ".join(words[length:]),
                            score
                        )

        if best_score < 75:
            return None

        return best_match

    def match_parameter(
        self,
        parameter: str,
        available_values: dict,
        ambiguity_margin = 8
    ):
        parameter = parameter.casefold().strip()

        if not parameter.strip or not available_values:
            return None
        if parameter in available_values:
           return available_values[parameter], 100

        matches = process.extract(
            parameter,
            available_values.keys(),
            scorer=fuzz.WRatio,
            limit=5
        )

        if matches is None:
            return None

        alias, score, _ = matches[0]

        if score < 70:
            return None

        resolved_value = available_values[alias]

        for other_alias, other_score, _ in matches[1:]:
           if (
              available_values[other_alias] != resolved_value
              and score - other_score < ambiguity_margin
           ):
              return None
        return resolved_value, score

    def resolve_calendar(self, parameter: str):
        calendars = get_calendars()
        available = {}

        for key, calendar in calendars.items():
            available[key.lower()] = key

            display_name = calendar.get("name", "")
            if display_name:
                available[display_name.lower()] = key

        result = self.match_parameter(parameter, available)

        return result

    def resolve_station(self, parameter: str):
        return self.match_parameter(
            parameter,
            STATIONS,
        )

    def resolve_candidates(self, candidates: list[str]):
        best_result = None
        best_score = 0
        weather_candidates = []

        for candidate in candidates:
            candidate = candidate.casefold().strip()

            if not candidate:
                continue

            match = self.match_command_prefix(candidate)

            if match is None:
                continue

            command, parameter, command_score = match
            resolved_parameter = None
            parameter_score = 100

            if command == "switch_calendar":
                result = self.resolve_calendar(parameter)

                if result is None:
                    continue

                resolved_parameter, parameter_score = result

            elif command == "play_radio":
                result = self.resolve_station(parameter)

                if result is None:
                    continue

                resolved_parameter, parameter_score = result

            elif command == "show_weather":
                resolved_parameter = parameter.strip()

                if not resolved_parameter:
                    continue

                weather_candidates.append(resolved_parameter)

            combined_score = (
                command_score * 0.6 +
                parameter_score * 0.4
            )

            if combined_score > best_score:
                best_score = combined_score
                best_result = (command, resolved_parameter)

        if weather_candidates:
            return "show_weather", weather_candidates

        return best_result

def resolve_command(command: str) -> str | None:
    aliases = {
        alias: key
        for key, values in COMMANDS.items()
        for alias in values
        if key not in ("switch calendar to", "show me the weather in", "play")
    }

    result = process.extractOne(
        command,
        aliases.keys(),
        scorer=fuzz.ratio,
        score_cutoff=75
    )

    if result is None:
        return None

    return aliases[result[0]]


def resolve_command_with_parameter(
    command: str
) -> tuple[str | None, str | None]:
    command = command.casefold().strip()

    parameter_commands = (
        "switch calendar to",
        "show me the weather in",
        "play"
    )

    candidates = []

    for key in parameter_commands:
        for alias in COMMANDS[key]:
            if command.startswith(alias):
                parameter = command[len(alias):].strip()

                # Prefer the longest matching alias.
                candidates.append((len(alias), key, parameter))

    if not candidates:
        return None, None

    _, key, parameter = max(candidates, key=lambda item: item[0])

    return key, parameter

def get_calendars() -> dict:
    try:
        with open(LIST_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data.get("calendars", {})

    except (OSError, json.JSONDecodeError):
        return {}
