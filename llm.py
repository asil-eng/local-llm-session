"""
Helper used by every step: talks to the AI model running on THIS laptop.
========================================================================
There is no API key and no website in here. Ollama runs a small server on your
own machine, and `localhost` means "this computer".

You don't need to type this file. Open it to see how little there is to it.
No libraries to install: it only uses what comes with Python.

Use a different model for every step:
    Mac:      LLM_MODEL=qwen3.5:4b python3 step3_model_race.py
    Windows:  $env:LLM_MODEL="qwen3.5:4b"; python step3_model_race.py
"""
import json
import os
import urllib.error
import urllib.request

SERVER = os.environ.get("LLM_SERVER", "http://localhost:11434")     # see the setup guide, "Weak laptop?"
MODEL = os.environ.get("LLM_MODEL", "qwen3.5:2b")     # the main model for the session
TINY = "gemma3:270m"                                  # a very small one, for comparison
EMBEDDER = "embeddinggemma"                           # turns text into numbers (steps 7 and 8)


def post(path, data):
    """Send JSON to the local server and return the open response."""
    request = urllib.request.Request(
        SERVER + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(request, timeout=300)
    except urllib.error.HTTPError as error:
        message = error.read().decode(errors="replace")
        if error.code == 404:
            raise SystemExit(f"\nThis model isn't on your laptop yet. Run:\n"
                             f"    ollama pull {data.get('model')}\n")
        raise SystemExit(f"\nOllama returned an error: {message}\n")
    except urllib.error.URLError:
        raise SystemExit("\nCan't reach Ollama. Open the Ollama app (or run "
                         "`ollama serve` in another terminal) and try again.\n")


def ask(messages, model=MODEL, **extra):
    """Send a conversation, wait for the whole reply, return the full result."""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    data = {"model": model, "messages": messages, "stream": False, "think": False, **extra}
    with post("/api/chat", data) as response:
        return json.load(response)


def say(messages, model=MODEL, **extra):
    """Same as ask(), but print the words as they are generated. Returns the text."""
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    data = {"model": model, "messages": messages, "stream": True, "think": False, **extra}
    text = ""
    with post("/api/chat", data) as response:
        for line in response:
            piece = json.loads(line).get("message", {}).get("content", "")
            print(piece, end="", flush=True)
            text += piece
    print()
    return text


def embed(texts):
    """Turn a list of texts into a list of vectors (lists of numbers)."""
    with post("/api/embed", {"model": EMBEDDER, "input": texts}) as response:
        return json.load(response)["embeddings"]


def similarity(a, b):
    """How close two vectors are: higher = closer in meaning, 1 = identical."""
    return sum(x * y for x, y in zip(a, b))           # Ollama's vectors have length 1


def read(prompt=""):
    """input() that quits politely on Ctrl+C / Ctrl+D."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        raise SystemExit("\nBye!")
