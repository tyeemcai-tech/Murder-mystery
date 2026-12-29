"""Builds a suspect's prompt. Only permitted facts go into it."""
from fastapi import HTTPException

from .config import MODEL
from .ollama_client import ollama
from .story import SUSPECTS

def llm(sid, s, text):
    card, me = SUSPECTS[sid], s["who"][sid]
    # Access control: only permitted facts are placed in the prompt.
    facts = [card["alibi"], card["saw"]] + [card[f"r{n}"] for n in range(2, min(s["round"], 4) + 1)]
    if me["unlocked"]:
        facts += [card["truth"], "You have now admitted this. Do not deny it."]
    system = (f"You are {card['name']}, a person questioned in Boston, 1849, about the disappearance of Mr. Parkham. {card['persona']} "
              f"Answer in at most two sentences, in character. Invent no new evidence. Facts: {' '.join(facts)}")
    messages = [{"role": "system", "content": system}, *me["history"][-30:], {"role": "user", "content": text}]
    try:
        reply = ollama("/api/chat", {"model": MODEL, "messages": messages, "stream": False})
    except RuntimeError as e:
        raise HTTPException(503, str(e)) from e
    try:
        return reply["message"]["content"].strip()
    except (KeyError, TypeError) as e:
        raise HTTPException(503, "Ollama sent an unexpected reply.") from e
