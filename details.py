"""Reads your API keys and contacts from my_details.py, which stays on this computer."""

import shutil
from pathlib import Path

FOLDER = Path(__file__).parent
if not (FOLDER / "my_details.py").exists():
    shutil.copy(FOLDER / "my_details.example.py", FOLDER / "my_details.py")

import my_details


def filled_in(value):
    return None if not value or value.upper().startswith("ENTER ") else value


def api_key(name):
    return filled_in(my_details.API_KEYS.get(name))


def mobile_number(name):
    return filled_in(my_details.CONTACTS.get(name.lower()))


def user_name():
    return filled_in(getattr(my_details, "YOUR_NAME", None)) or "You"
