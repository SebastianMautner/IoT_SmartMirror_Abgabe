import json
from pathlib import Path

from Services.updater import update_display

LIST_FILE = (
    Path(__file__).resolve().parents[3]
    / "Config"
    / "calendars.json"
)

ACTIVE_FILE = (
    Path(__file__).resolve().parents[3]
    / "Config"
    / "calendar.json"
)

def get_cal(name: str) -> dict:
    file =  LIST_FILE.open("r", encoding="utf-8")
    data = json.load(file)

    calendars = data.get("calendars")

    if not isinstance(calendars, dict):
            raise TypeError("calendars.json does not contain a json-dict... somehow; Maybe it's just empty... wouldnt that just be an empty dict though?")

    calendar = calendars.get(name)

    if not isinstance(calendar, dict):
        raise ValueError()  # noqa: TRY004


    cal_name = calendar.get("name")
    url = calendar.get("url")

    return {
        "name": cal_name,
        "url": url
    }


def save_cal(name: str, url: str):
    calendar_data = {
        "name": name,
        "url": url
    }

    ACTIVE_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = ACTIVE_FILE.with_suffix(".tmp")

    try:
        temp_file.write_text(
            json.dumps(calendar_data, indent=4),
            encoding="utf-8"
        )

        temp_file.replace(ACTIVE_FILE)
        ACTIVE_FILE.chmod(0o600)

    except Exception:
        if temp_file.exists():
            temp_file.unlink()
        raise

def cal_core(name: str) -> tuple[bool, str]:
    calendar = {}
    try:
        calendar = get_cal(name)
    except OSError:
        return (False, "Could not access calendar-list")
    except TypeError:
        return (False, "calendars.json does not contain a json-dict... somehow.")
    except ValueError:
        return (False, "Could not find a calendar with that name")

    if not calendar:
        return (False, "Calendar could not be loaded")

    cal_name = calendar["name"]
    url = calendar["url"]

    if not isinstance(cal_name, str) or not cal_name.strip():
        return (False, "Invalid Calendar Name")

    if not isinstance(url, str) or not url.strip():
        return (False, "Invalid Calendar URL")

    try:
        save_cal(cal_name, url)
    except OSError:
        return (False, "Could not access calendar.json")

    if not update_display():
        return (False, "Display could not be updated")

    return (True, "Calendar update successful")
