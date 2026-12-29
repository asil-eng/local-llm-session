"""
STEP 2 - Be the LLM
===================
An LLM does ONE thing: given some text, guess what comes next. Then it adds that
guess to the text and guesses again. That loop is the whole trick.

Here you play against it: type your guess for the next word, then see the model's
real top 5 with percentages.

Run:   python step2_next_word.py
"""
import json
import random

from llm import MODEL, post, read

TEMPERATURE = 0.8    # TRY: 0 = always the top guess, 0.8 = varied, 3 = chaos
ROUNDS = 6            # how many pieces to guess before the model finishes on its own

STARTERS = [
    "Once upon a time, there was a",
    "The best thing about Mondays is",
    "The capital of France is",
    "My phone battery died, so I",
]


def next_pieces(text):
    """Ask the model for its most likely next pieces: [(piece, probability), ...]"""
    data = {"model": MODEL, "prompt": text, "raw": True, "stream": False,
            "logprobs": True, "top_logprobs": 20, "options": {"num_predict": 1}}
    with post("/api/generate", data) as response:
        result = json.load(response)
    if not result.get("logprobs"):
        return []                                     # the model wants to stop here
    top = result["logprobs"][0]["top_logprobs"]
    # Skip special markers like <think>, which chat apps hide from you.
    return [(t["token"], 2.718281828 ** t["logprob"]) for t in top if "<" not in t["token"]]


def pick(pieces):
    """Roll the dice. This function IS the `temperature` setting."""
    if TEMPERATURE == 0:
        return pieces[0][0]
    weights = [p ** (1 / TEMPERATURE) for _, p in pieces]
    return random.choices([piece for piece, _ in pieces], weights)[0]


def main():
    print("Pick a sentence to continue:")
    for number, starter in enumerate(STARTERS, 1):
        print(f"  {number}. {starter} ...")
    print("  5. Write my own sentence")
    choice = read("> ")
    if choice == "5":
        choice = read("Type the start of a sentence, and stop in the middle: ")
    text = STARTERS[int(choice) - 1] if choice in ("1", "2", "3", "4") else choice or STARTERS[0]

    score = 0
    for _ in range(ROUNDS):
        pieces = next_pieces(text)
        if not pieces:
            break
        print(f"\n{text} ___")
        guess = read("Your guess for the next word: ").lower()

        for piece, probability in pieces[:5]:
            bar = "#" * round(probability * 40)
            print(f"   {piece!r:>14} {probability:6.1%} {bar}")

        top5 = [piece.strip().lower() for piece, _ in pieces[:5]]
        # The model works in pieces of words ("tokens"), so a matching start counts.
        if guess and any(guess == t or (len(t) > 2 and guess.startswith(t)) for t in top5):
            score += 1
            print("   You think like the machine! +1")
        chosen = pick(pieces)
        print(f"   The model rolled the dice and picked: {chosen!r}")
        text += chosen

    print(f"\nYou matched the model {score} time(s).\nNow it runs without you:\n\n{text}", end="", flush=True)
    for _ in range(40):
        pieces = next_pieces(text)
        if not pieces:
            break
        chosen = pick(pieces)
        text += chosen
        print(chosen, end="", flush=True)
    print("\n\nNow change TEMPERATURE at the top of this file and run it again.")


if __name__ == "__main__":
    main()
