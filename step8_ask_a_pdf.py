"""
STEP 8 - Ask a PDF
==================
Step 7 read text files. Most real documents are PDFs, and there are two kinds:

  - Normal PDF:   the text is stored inside, so we just take it out. Instant.
  - Scanned PDF:  every page is only a PHOTO. There is no text to take out, so the
                  model looks at the page (step 6) and types out what it sees.

After that it is the same open-book exam as step 7. Type "summary" to have it read the whole file.

Needs: pip install pymupdf
Run:   python step8_ask_a_pdf.py                        (a normal PDF)
       python step8_ask_a_pdf.py pdfs/letter_scan.pdf   (the same letter, scanned)
       python step8_ask_a_pdf.py my_file.pdf            (your own; a .jpg or .png of a page works too)
"""
import base64
import pathlib
import sys

from llm import ask, embed, read, say, similarity

# ---------- CHANGE THIS PART ----------
LENGTH = "a detailed paragraph"      # try "a detailed paragraph" or "five bullet points"
BEST = 6           # how many pieces to give the model. For longer answers, try 6
# --------------------------------------
PIECE = 300         # letters per piece. PDFs rarely keep blank lines, so we cut by length
PART = 6000         # letters the model reads at a time when it writes a summary
MAX_SCANS = 10      # reading a photo can take 15 seconds a page or more, so stop here


def open_pdf(path):
    try:
        import pymupdf
    except ImportError:
        raise SystemExit("This step needs one library: pip install pymupdf")
    if not pathlib.Path(path).is_file():
        raise SystemExit(f"Can't find the file: {path}")
    try:
        pdf = pymupdf.open(path)
    except Exception as error:
        raise SystemExit(f"Can't open {path}: {error}")
    if pdf.needs_pass:
        raise SystemExit("This PDF is locked with a password. Save an unlocked copy first.")
    return pdf


def look_at(page):
    """Turn the page into a picture and let the model type out what it sees."""
    dpi = int(72 * 1300 / max(page.rect.width, page.rect.height))      # about 1300 dots tall
    picture = page.get_pixmap(dpi=dpi).tobytes("png")
    reply = ask([{"role": "user",
                  "content": "Copy out all the text on this page, word for word. Output only the text.",
                  "images": [base64.b64encode(picture).decode()]}],
                options={"temperature": 0, "num_predict": 2000})
    return reply["message"]["content"]


def get_pages(pdf):
    """Return [(page number, text), ...], looking at the page only when it has no text."""
    pages, scans, skipped = [], 0, []
    for number, page in enumerate(pdf, 1):
        text = page.get_text()
        is_picture = page.get_images() or not pdf.is_pdf       # a scan, or a .jpg / .png file
        if len(text.strip()) < 30 and is_picture:
            if scans == MAX_SCANS:
                skipped.append(number)
                continue
            scans += 1
            print(f"  page {number}: scanned, so the model is looking at it...", flush=True)
            text = look_at(page)
        pages.append((number, text))
    if skipped:
        print(f"  NOT READ: {len(skipped)} scanned pages, from page {skipped[0]} on. "
              f"Raise MAX_SCANS to read more.")
    return pages


def cut(pages):
    """Cut every page into pieces, at the end of a sentence if possible: [(page number, piece), ...]"""
    pieces = []
    for number, text in pages:
        piece = ""
        for word in text.split():
            piece += word + " "
            if (len(piece) > PIECE and word[-1] in ".!?") or len(piece) > 2 * PIECE:
                pieces.append((number, piece))
                piece = ""
        if piece:
            pieces.append((number, piece))
    return pieces


def summarise(pieces):
    """Read the WHOLE document. A long one is read in parts, then the notes are joined."""
    parts = [""]
    for _, text in pieces:
        if len(parts[-1]) + len(text) > PART:
            parts.append("")
        parts[-1] += text
    if len(parts) > 1:
        notes = []
        for number, part in enumerate(parts, 1):
            print(f"     reading part {number} of {len(parts)}...", flush=True)
            reply = ask(f"DOCUMENT PART:\n{part}\n\nList the most important facts in this part as "
                        f"3 to 5 short bullet points. Use only what is written there.",
                        options={"temperature": 0, "num_predict": 300})
            notes.append(reply["message"]["content"])
        parts = ["\n".join(notes)]
    print("AI:  ", end="")
    say(f"DOCUMENT:\n{parts[0]}\n\nSummarise this document. Start with one sentence that says what it is, "
        f"then give 5 to 8 bullet points with the key facts, names, dates and amounts. "
        f"Do not add anything that is not in the document.",
        options={"temperature": 0, "num_predict": 800})


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "pdfs" / "letter.pdf"
    pdf = open_pdf(path)
    print(f"Reading {pathlib.Path(path).name} ({len(pdf)} pages)...")
    pieces = cut(get_pages(pdf))
    if not pieces:
        raise SystemExit("No text found in this file.")
    vectors = []
    for start in range(0, len(pieces), 32):
        vectors += embed([text for _, text in pieces[start:start + 32]])

    print("Ask something about it. Type 'summary' for a summary, or 'quit' to stop.")
    while True:
        question = read("\nYou: ")
        if question.lower() == "quit":
            break
        if not question:
            continue
        if question.lower() == "summary":
            summarise(pieces)
            continue
        q = embed([question])[0]
        ranked = sorted(zip(vectors, pieces), key=lambda vp: -similarity(q, vp[0]))[:BEST]

        print("     Found:")
        for vector, (number, text) in ranked:
            print(f"     {similarity(q, vector):.2f}  page {number}: {text[:60]!r}...")

        context = "\n\n".join(f"[page {number}]\n{text}" for _, (number, text) in ranked)
        print("AI:  ", end="")
        say(f"DOCUMENT:\n{context}\n\nSomeone asks: {question}\n\n"
            f"What does the document say about this? Answer in {LENGTH}. "
            f"Do not add anything that is not in the document.",
            options={"temperature": 0, "num_predict": 800})


if __name__ == "__main__":
    main()
