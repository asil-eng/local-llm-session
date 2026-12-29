"""
BONUS - Hot and cold
====================
Guess the secret word. The score says how close your word is in MEANING, not
spelling. It's the same "embedding" trick that step 7 uses to search notes.

Run:   python bonus/hot_and_cold.py
"""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from llm import embed, read, similarity                            # noqa: E402

WORDS = ["ocean", "guitar", "hospital", "volcano", "bicycle", "pizza", "winter",
         "teacher", "spider", "airport", "diamond", "football", "library", "dragon"]

secret = random.choice(WORDS)
target = embed([secret])[0]
guesses = {}
print("Guess the secret word. Type 'give up' to see it.")
while True:
    word = read("\nGuess: ").lower()
    if word == "give up":
        print(f"It was: {secret}")
        break
    if not word:
        continue
    if word == secret:
        print(f"YES! You got it in {len(guesses) + 1} guesses.")
        break
    closeness = similarity(embed([word])[0], target)          # single words rarely score below 0.55
    guesses[word] = max(0, round((closeness - 0.5) * 200))    # stretch 0.5-1.0 into 0-100
    for past, score in sorted(guesses.items(), key=lambda item: -item[1])[:8]:
        print(f"   {score:3}  {'#' * (score // 3)} {past}{'  <- new' if past == word else ''}")
