import datetime
import json
import os


SAVE_FILE = "savegame.json"
REQUIRED_KEYS = ("selected_mode", "stage_index", "lives", "score")


def save_game_state(state_dict, path=SAVE_FILE):
    payload = dict(state_dict)
    payload["saved_at"] = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return payload


def load_game_state(path=SAVE_FILE):
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return None
        for k in REQUIRED_KEYS:
            if k not in data:
                return None
        if data.get("selected_mode") not in ("CAMPAIGN", "INFINITE", "DAILY", "ARCADE"):
            return None
        return data
    except Exception:
        return None


def clear_save_game(path=SAVE_FILE):
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass
