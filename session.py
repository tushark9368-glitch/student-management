"""Tiny file-based session for the current logged-in user."""
import json
import os
from db_config import BASE_DIR

SESSION_PATH = os.path.join(BASE_DIR, ".session.json")


def save_session(user: dict):
    data = {
        "eid": user.get("eid"),
        "email": user.get("email"),
        "f_name": user.get("f_name"),
        "l_name": user.get("l_name"),
        "role": (user.get("role") or "student").lower(),
        "faculty_id": user.get("faculty_id") or "",
        "roll": str(user.get("roll") or ""),
    }
    with open(SESSION_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f)


def load_session():
    if not os.path.isfile(SESSION_PATH):
        return None
    try:
        with open(SESSION_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def clear_session():
    try:
        if os.path.isfile(SESSION_PATH):
            os.remove(SESSION_PATH)
    except Exception:
        pass
