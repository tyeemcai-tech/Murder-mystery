"""Web routes. Run with: python -m uvicorn app.main:app"""
import pathlib
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from .game import play, intro, todo, topics
from .state import fresh, load, save
from .story import SUSPECTS, ROUNDS

STATIC = pathlib.Path(__file__).parent.parent / "static"

class Act(BaseModel):
    type: str
    suspect: str = "whitmore"
    value: str = ""
    picks: list[str] = []

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC), name="static")

def view(s, say=""):
    # The browser never receives locked secrets.
    r = ROUNDS[s["round"] - 1]
    return {"say": say, "round": s["round"], "title": r["title"], "todo": todo(s),
            "clues": s["clues"], "notes": s["notes"], "over": s["over"], "picked": s["picked"],
            "places": list(r["places"]), "topics": topics(s),
            "look": {k: {spot: v[:2] for spot, v in c["look"].items()} for k, c in SUSPECTS.items()},
            "suspects": {k: v["name"] for k, v in SUSPECTS.items()}}

@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")

@app.get("/img/{name}")
def img(name: str):
    if name == "room" or name in SUSPECTS:
        for path in sorted((STATIC / "images").glob("*")):
            if path.stem.lower() == name and path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
                return FileResponse(path)
    raise HTTPException(404)

@app.get("/state")
def state():
    return view(load())

@app.post("/act")
def act(a: Act):
    s = load()
    if a.type == "reset":
        s, say = fresh(), intro()
    elif a.suspect not in SUSPECTS:
        raise HTTPException(400, "Unknown suspect.")
    else:
        say = play(a, s)
    save(s)
    return view(s, say)

@app.get("/debug")
def debug():
    s = load()
    return {card["name"]: {
        "round": s["round"],
        "selected": sid in s["picked"],
        "statements_heard": [k.split(".")[1] for k in s["notes"] if k.startswith(sid + ".")],
        "exchanges": len(s["who"][sid]["history"]) // 2,
        "secret_unlocked": s["who"][sid]["unlocked"],
        "stress": s["who"][sid]["stress"],
    } for sid, card in SUSPECTS.items()}