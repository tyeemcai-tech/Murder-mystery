"""Game state: creating, loading and saving."""
import json, pathlib
from .story import SUSPECTS

SAVE = pathlib.Path(__file__).parent.parent / "data" / "save.json"

def fresh():
    return {"round": 1, "clues": [], "notes": {}, "over": False, "picked": list(SUSPECTS),
            "who": {k: {"stress": 0, "unlocked": False, "history": []} for k in SUSPECTS}}

def load():
    if SAVE.exists():
        try:
            s = json.loads(SAVE.read_text())
        except ValueError:  # damaged save file
            return fresh()
        if set(s["who"]) == set(SUSPECTS) and "picked" in s:  # ignore saves from another story
            return s
    return fresh()


def save(s):
    SAVE.parent.mkdir(exist_ok=True)
    SAVE.write_text(json.dumps(s, indent=1))
