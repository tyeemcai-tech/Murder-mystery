"""Game rules: five rounds, the office board, observing and the accusation."""
from fastapi import HTTPException
from .llm import llm
from .story import SUSPECTS, ROUNDS

KILLER = "whitmore"
PROOF = {"false teeth", "bill of sale"}
INTRO = ("Boston, 1849. Mr. Parkham, a moneylender, walked into the medical college "
         "on Friday to collect a debt. He was never seen leaving.")


def intro():
    cast = "\n".join(f"{c['name']}: {c['persona']}" for c in SUSPECTS.values())
    return f"{INTRO}\n\n{cast}\n\nTo the investigation room. Get everyone's story."

def topics(s):
    return {1: ["alibi", "saw"], 5: []}.get(s["round"], [f"r{s['round']}"])

def todo(s):
    if s["round"] == 5:
        return "Accuse one of your two suspects with two clues."
    left = [f"question {SUSPECTS[i]['name']}" for i in s["picked"]
            if any(f"{i}.{t}" not in s["notes"] for t in topics(s))]
    left += [f"search the {p}" for p, c in ROUNDS[s["round"] - 1]["places"].items() if c not in s["clues"]]
    return "To do: " + ", ".join(left) if left else "Open your board, tick the two stories that clash, then press Next round."

def play(a, s):
    if a.type == "intro":
        return intro()
    if s["over"]:
        return "The case is closed. Start over to play again."
    now, card, me = ROUNDS[s["round"] - 1], SUSPECTS[a.suspect], s["who"][a.suspect]
    if a.type == "pick":
        if len(set(a.picks)) < 2 or not set(a.picks) <= SUSPECTS.keys():
            return "Pick at least two suspects."
        if s["round"] == 5 and set(a.picks) != set(s["picked"]):
            return "Your two final suspects are locked in."
        s["picked"] = list(dict.fromkeys(a.picks))
        return "Your suspects are updated."
    if a.type == "next":
        notes, picked = a.value.split("|"), list(dict.fromkeys(a.picks))
        if s["round"] == 5:
            return "This is the final round."
        if todo(s).startswith("To do"):
            return todo(s)
        if set(notes) != now["clash"]:
            return "Tick exactly two stories that cannot both be true."
        need = 2
        if not set(picked) <= SUSPECTS.keys() or len(picked) < need or (s["round"] == 4 and len(picked) != need):
            return ("Pick exactly two suspects for the accusation." if s["round"] == 4 else "Pick at least two suspects.")
        s["round"], s["picked"] = s["round"] + 1, picked
        return f"Round {ROUNDS[s['round'] - 1]['title']}. {todo(s)}"
    if a.type == "search" and a.value in now["places"]:
        clue = now["places"][a.value]
        if clue not in s["clues"]:
            s["clues"].append(clue)
        return f"In the {a.value} you find: {clue}."
    if a.type == "accuse":
        if s["round"] < 5 or a.suspect not in s["picked"]:
            return "Accuse one of your two final suspects."
        if len(set(a.picks)) != 2 or not set(a.picks) <= set(s["clues"]):
            return "Choose two clues."
        s["over"] = True
        if a.suspect != KILLER:
            return "Wrong suspect. The killer walks."
        if set(a.picks) != PROOF:
            return "Right name, weak proof. Show who died and why. The jury lets him walk."
        return  ("Professor Whitmore breaks. You solved it.\n\n"
                "His confession: 'Parkham called me a swindler and threatened to ruin me. "
                "I struck him with a stick of firewood. He did not get up. "
                "I hid what I had done in the furnace.'")
    if a.suspect not in s["picked"]:
        return "They are not on your suspect list this round. Change it on your board."
    stress, record = 1, False
    if a.type == "topic" and a.value in topics(s):
        asked = {"alibi": "Where were you on Friday?", "saw": "What did you see?"}.get(a.value, "Tell me more.")
        line, record = card[a.value], True
        # A confession sticks: don't repeat the old alibi as if it never happened.
        if a.value == "alibi" and me["unlocked"] and f"{a.suspect}.alibi" in s["notes"]:
            line, record = card["truth"], False
    elif a.type == "observe" and a.value in card["look"]:
        _, asked, line = card["look"][a.value]
        stress = 2
    elif a.type == "present" and a.value in s["clues"]:
        asked, stress = f"Explain this: {a.value}.", 3
        hit = a.value == card["clue"]
        line = card["truth"] if hit else "That has nothing to do with me."
        me["unlocked"] = me["unlocked"] or hit
    elif a.type == "chat":
        asked = a.value[:300]
        line = llm(a.suspect, s, asked)
        stress = 2 if any(t in asked.lower() for t in card["triggers"]) else 1
    else:
        raise HTTPException(400, "You can't do that now.")
    if record:
        s["notes"].setdefault(f"{a.suspect}.{a.value}", f"{card['name']}: {line}")
    me["stress"] += stress
    me["history"] += [{"role": "user", "content": asked}, {"role": "assistant", "content": line}]
    return line
