"""
STEP 7 - Ask my notes
=====================
The model knows nothing about YOU. Here it answers from your own text files.

  1. Cut the notes into small pieces.
  2. Turn each piece into numbers that capture its meaning (an "embedding").
  3. Turn the question into numbers too, and find the closest pieces.
  4. Paste those pieces into the prompt and let the model answer.

This is called RAG (retrieval-augmented generation). It is an open-book exam.

Run:   python step7_ask_my_notes.py              (uses the notes/ folder)
       python step7_ask_my_notes.py my_folder    (your own .txt and .md files)
       python step7_ask_my_notes.py my_note.txt  (only one file)
"""
import pathlib
import sys

from llm import embed, read, say, similarity

BEST = 3        # how many pieces to give the model


def load(folder):
    """Split every .txt / .md file into paragraphs: [(filename, paragraph), ...]"""
    pieces = []
    place = pathlib.Path(folder)
    files = [place] if place.is_file() else sorted(place.rglob("*"))      # one file, or a whole folder
    for path in files:
        if path.suffix.lower() in (".txt", ".md"):
            for paragraph in path.read_text(encoding="utf-8", errors="replace").split("\n\n"):
                if len(paragraph.strip()) > 20:
                    pieces.append((path.name, paragraph.strip()[:1500]))
    return pieces


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "notes"
    pieces = load(folder)
    if not pieces:
        raise SystemExit(f"No .txt or .md notes found in {folder}")
    print(f"Reading {len(pieces)} pieces of notes...")
    vectors = []
    for start in range(0, len(pieces), 32):
        vectors += embed([text for _, text in pieces[start:start + 32]])

    print("Ask something about the notes. Type 'quit' to stop.")
    while True:
        question = read("\nYou: ")
        if question.lower() == "quit":
            break
        if not question:
            continue
        q = embed([question])[0]
        ranked = sorted(zip(vectors, pieces), key=lambda vp: -similarity(q, vp[0]))[:BEST]

        print("     Found:")
        for vector, (name, text) in ranked:
            print(f"     {similarity(q, vector):.2f}  {name}: {text[:60]!r}...")

        context = "\n\n".join(f"[{name}]\n{text}" for _, (name, text) in ranked)
        print("AI:  ", end="")
        say(f"Answer the question using ONLY these notes. If the answer is not in the notes, "
            f"say \"That's not in your notes.\"\n\nNOTES:\n{context}\n\nQUESTION: {question}",
            options={"temperature": 0, "num_predict": 300})


if __name__ == "__main__":
    main()
