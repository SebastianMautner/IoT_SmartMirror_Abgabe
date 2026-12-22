import ipaddress
import json
import socket
from pathlib import Path
from urllib.parse import urlparse

import requests
from icalendar import Calendar

LIST_FILE = (
    Path(__file__).resolve().parents[3]
    / "Config"
    / "calendars.json"
)

MAX_CALENDAR_SIZE = 2 * 1024 * 1024  # 2 MB

def register_calendar(name: str, url: str) -> str:
    name = name.strip().casefold()

    LIST_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Bestehende Kalender laden
    if LIST_FILE.exists():
        data = json.loads(LIST_FILE.read_text(encoding="utf-8"))
    else:
        data = {"calendars": {}}

    calendars = data.setdefault("calendars", {})

    # Neuen Kalender hinzufügen
    calendars[name] = {
        "name": name,
        "url": url
    }

    # Atomar speichern
    temp_file = LIST_FILE.with_suffix(".tmp")

    try:
        temp_file.write_text(
            json.dumps(data, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

        temp_file.replace(LIST_FILE)
        LIST_FILE.chmod(0o600)

    except Exception:
        if temp_file.exists():
            temp_file.unlink()
        raise

    return "Successfully added clendar"

def validate(name: str, url: str) -> tuple[bool, str]:
    name = name.strip()

    if not name or len(name) > 50 or not name.isalpha():
        return (False, "Name is not valid")

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("https", "webcal"):
            return (False, "URL must use HTTPS or Webcal")

        if (
            not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.port not in (None, 443)
        ):
            return (False, "URL is not a valid URL")

        if parsed.scheme == "webcal":
            url = parsed._replace(scheme="https").geturl()
            parsed = urlparse(url)

    except ValueError:
        return (False, "Something went wrong parsing the URL")

    try:
        if LIST_FILE.exists():
            data = json.loads(LIST_FILE.read_text(encoding="utf-8"))
            calendars = data.get("calendars", {})

            if not isinstance(calendars, dict):
                return (False, "Something went wrong reading the calendar list")

            for key, calendar in calendars.items():
                existing_name = calendar.get("name", key)

                if existing_name.casefold() == name.casefold():
                    return (False, "Name already exists")

    except (OSError, json.JSONDecodeError, AttributeError):
        return (False, "Something went wrong opening the list file")

    try:
        addresses = socket.getaddrinfo(
            parsed.hostname,
            parsed.port or 443,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return (False, "Couldn't get a valid address from entered URL")

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return (False, "URL must lead to a public address")

    except (socket.gaierror, ValueError, OSError):
        return (False, "Something went wrong resolving the URL")

    try:
        with requests.get(
            url,
            timeout=(3, 8),
            allow_redirects=False,
            stream=True
        ) as response:

            if response.status_code != 200:
                return (False, "Couldn't connect to the URL")

            content = bytearray()

            for chunk in response.iter_content(chunk_size=8192):
                content.extend(chunk)

                if len(content) > MAX_CALENDAR_SIZE:
                    return (False, "Calendar too big")

            calendar = Calendar.from_ical(bytes(content).decode())

            if calendar.name != "VCALENDAR":
                return (False, "URL does not contain a calendar")

            return (True, "Valid")

    except (requests.RequestException, ValueError, TypeError):
        return (False, "Something went wrong connecting to the URL")

def remove(name: str) -> bool:
    name = name.strip()

    if not name:
        return False

    try:
        if not LIST_FILE.exists():
            return False

        data = json.loads(LIST_FILE.read_text(encoding="utf-8"))
        calendars = data.get("calendars", {})

        if not isinstance(calendars, dict):
            return False

        # Kalender anhand des gespeicherten Namens suchen
        key_to_remove = None

        for key, calendar in calendars.items():
            existing_name = calendar.get("name", key)

            if existing_name.casefold() == name.casefold():
                key_to_remove = key
                break

        if key_to_remove is None:
            return False

        del calendars[key_to_remove]

        # Änderungen atomar speichern
        temp_file = LIST_FILE.with_suffix(".tmp")

        try:
            temp_file.write_text(
                json.dumps(data, indent=4, ensure_ascii=False),
                encoding="utf-8"
            )

            temp_file.replace(LIST_FILE)
            LIST_FILE.chmod(0o600)

        except Exception:
            if temp_file.exists():
                temp_file.unlink()
            raise

        return True

    except (OSError, json.JSONDecodeError, AttributeError):
        return False
