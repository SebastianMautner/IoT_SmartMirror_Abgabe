import json
import subprocess
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)

MM_REMOTE_URL = "http://127.0.0.1:8080/"
MM_API_KEY =  os .getenv("MM_API_KEY")

header = {
    "Authorization": f"apiKey {MM_API_KEY}"
}

def update_display() -> bool:
    try:
        response = requests.get(
            f"{MM_REMOTE_URL}/api/restart",
	    headers=header,
            timeout=5
        )

        response.raise_for_status()
        return True

    except requests.RequestException:
        return False

def show_alert(alert:str, dur: int):
    if not isinstance(alert, str) or not alert.strip():
        return False

    if not isinstance(dur, int) or isinstance(dur, bool) or dur <= 0:
        return False

    payload = {
        "type": "notification",
        "title": "Smart Mirror",
        "message": alert,
        "timer": dur
    }

    params = {
        "action": "NOTIFICATION",
        "notification": "SHOW_ALERT",
        "payload": json.dumps(payload)
    }

    try:
        response = requests.get(
            MM_REMOTE_URL + "/remote",
            params=params,
	    headers=header,
            timeout=3
        )

        response.raise_for_status()
        return True

    except requests.RequestException:
        return False
