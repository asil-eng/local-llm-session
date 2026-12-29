"""
STEP 3 - The blind model race
=============================
The same question goes to models of different sizes, with the names hidden.
Guess which answer came from the biggest one, then see names, sizes and speeds.

This is the same trade-off as Haiku / Sonnet / Opus / Fable, or GPT Luna / Terra /
Sol / Astra: one company, several models, trading ability against speed and price.

Run:   python step3_model_race.py
"""
import json
import random
import urllib.request

from llm import MODEL, SERVER, TINY, ask, read

RACERS = [TINY, "qwen3.5:0.8b", MODEL]      # add "qwen3.5:4b" if your laptop has it

QUESTIONS = [
    "I have 3 apples. I eat one, then buy twice as many as I have left. How many apples do I have now?",
    "The car wash is 50 metres from my house and my car is dirty. Should I walk or drive there? Answer in two sentences.",
    "Write a two-line poem about a sleepy robot. The lines must rhyme.",
    "Name three animals whose names start with the letter P and that can fly. One line.",
]


def installed():
    """Models on this laptop, with their file size."""
    with urllib.request.urlopen(SERVER + "/api/tags", timeout=10) as response:
        return {m["name"]: m for m in json.load(response)["models"]}


def main():
    ask("hi", model=TINY, options={"num_predict": 1})        # friendly error if Ollama is off
    have = installed()
    racers = [name for name in dict.fromkeys(RACERS) if name in have]
    if len(racers) < 2:
        raise SystemExit("You need at least two models. Run: ollama pull qwen3.5:0.8b")

    print("Pick a question, or type your own:")
    for number, question in enumerate(QUESTIONS, 1):
        print(f"  {number}. {question}")
    choice = read("> ")
    question = QUESTIONS[int(choice) - 1] if choice in ("1", "2", "3", "4") else choice or QUESTIONS[0]

    random.shuffle(racers)
    letters = "ABCDEFG"
    results = []
    for letter, name in zip(letters, racers):
        print(f"\n--- Model {letter} is thinking...")
        result = ask(question, model=name, options={"num_predict": 300})
        print(result["message"]["content"].strip())
        results.append(result)

    guess = read("\nWhich one is the BIGGEST model? ").upper()

    print(f"\n   {'':3}{'model':16}{'download':>10}{'speed':>17}")
    for letter, name, result in zip(letters, racers, results):
        speed = result["eval_count"] / (result["eval_duration"] / 1e9)
        print(f"   {letter}  {name:16}{have[name]['size'] / 1e9:>7.1f} GB{speed:>8.0f} tokens/s")

    biggest = max(racers, key=lambda name: have[name]["size"])
    right = letters[racers.index(biggest)]
    print("\nCorrect!" if guess == right else f"\nIt was {right}.",
          "Was the biggest also the best? Was it worth the wait?")


if __name__ == "__main__":
    main()
