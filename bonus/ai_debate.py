"""
BONUS - Two AIs argue
=====================
Two characters debate your topic. Every message is free, so let them run all night.

Run:   python bonus/ai_debate.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from llm import read, say                                          # noqa: E402

ROUNDS = 3
RULES = ("This is a silly comedy show. Stay in character. Answer the other person's last point with a funny "
         "argument in 2 short sentences. Don't write your own name.")

topic = read("Topic (Enter = pineapple on pizza): ") or "pineapple belongs on pizza"
speakers = [
    ("PROFESSOR", f"You are a pompous professor who loves this idea and defends it: {topic}. {RULES}"),
    ("TEENAGER", f"You are a sarcastic teenager who hates this idea and mocks it: {topic}. {RULES}"),
]
transcript = []
for turn in range(ROUNDS * 2):
    name, system = speakers[turn % 2]
    # Each side sees its own lines as "assistant" and the other side's as "user".
    messages = [{"role": "system", "content": system}, {"role": "user", "content": f"Tonight's topic: {topic}. Begin."}]
    messages += [{"role": "assistant" if who == name else "user", "content": line} for who, line in transcript]
    print(f"\n{name}: ", end="")
    transcript.append((name, say(messages, options={"num_predict": 120})))
