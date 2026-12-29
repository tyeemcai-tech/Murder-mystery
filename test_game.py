"""Plays the winning route. Run with: python -m tests.test_game"""
import pathlib, tempfile
from fastapi.testclient import TestClient
from app import state
from app.main import app

state.SAVE = pathlib.Path(tempfile.mkdtemp()) / "save.json"
client = TestClient(app)

def act(**body):
    r = client.post("/act", json=body)
    assert r.status_code == 200, r.text
    return r.json()

from app.story import SUSPECTS, ROUNDS
act(type="reset")
for n, r in enumerate(ROUNDS[:4], 1):
    for sid in SUSPECTS:
        for topic in (["alibi", "saw"] if n == 1 else [f"r{n}"]):
            act(type="topic", suspect=sid, value=topic)
    for place in r["places"]:
        act(type="search", value=place)
    picks = ["whitmore", "shaw"] if n == 4 else list(SUSPECTS)
    assert act(type="next", value="|".join(r["clash"]), picks=picks)["round"] == n + 1
assert "solved" in act(type="accuse", suspect="whitmore", picks=["false teeth", "bill of sale"])["say"]
for url in ("/", "/static/app.js", "/static/style.css"):
    assert client.get(url).status_code == 200, url
# Regressions
from app.story import SUSPECTS
act(type="reset")
assert act(type="observe", suspect="pike", value="hands")["say"]
act(type="pick", picks=["pike", "shaw"])
assert "not on your suspect list" in act(type="topic", suspect="clara", value="saw")["say"]
state.SAVE.write_text("{broken")
assert client.get("/state").status_code == 200
print("PASS")
