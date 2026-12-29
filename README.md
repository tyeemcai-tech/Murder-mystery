# Murder Mystery Engine

Boston, 1849 (inspired by the Parkman–Webster case). Question four people, spot the accounts that clash, find proof and name the killer.
It runs on your own computer with a free Ollama model. No API key is needed.

## You need
- Python 3.10 or newer
- [Ollama](https://ollama.com), installed and running

## First-time setup
Open a terminal in this folder.

    ollama pull llama3.2
    python -m venv .venv

Activate the environment:

    .venv\Scripts\activate          (Windows)
    source .venv/bin/activate       (macOS or Linux)

Then install the packages:

    pip install -r requirements.txt

## Play
With the environment activated:

    python -m uvicorn app.main:app --reload

Open http://127.0.0.1:8000. Do not double-click `static/index.html`. Press Ctrl+C to stop.

## How to play
Five rounds. In each: question your picked suspects, observe them, search, then open
the office board, tick the two clashing stories and press Next round.
Press "Save this story" after an answer to pin it to the board.
In round 5, accuse one of your two suspects with two clues.

## Using a different model
See what you have with `ollama list`, then set MODEL before starting.

    $env:MODEL="your-model"         (Windows PowerShell)
    export MODEL=your-model         (macOS or Linux)

## Problems
- **Ollama error:** check Ollama is running and `ollama list` shows your model.
- **Game server is not connected:** start uvicorn and use the address above.
- **Slow first reply:** the model is loading into memory.

## Test
    python -m tests.test_game

## Layout
    app/main.py            web routes
    app/game.py            rules
    app/llm.py             suspect prompt
    app/ollama_client.py   Ollama request
    app/config.py          settings
    app/state.py           saving and loading
    app/story.py           case facts (spoilers)
    static/                interface and images
    data/                  your save file
    tests/                 winning-route test
    docs/                  words to adopt
