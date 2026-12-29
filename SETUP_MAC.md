# Setup for Mac

Do this **at home, before the session**. The downloads are about 5 GB.

On Windows? Use [SETUP_WINDOWS.md](SETUP_WINDOWS.md) instead.

**You need**

- macOS 14 (Sonoma) or newer. An M1 chip or newer is best. Intel Macs work, but slowly
- 8 GB of memory or more, and 15 GB of free disk space
- Python 3.9 or newer (step 2 checks this)

---

## Step 1: Get the session folder

Your host will send you a ZIP, or invite you to the GitHub page.

- **ZIP:** double-click it to unpack it.
- **GitHub:** click the green **Code** button, then **Download ZIP**.

Open **Terminal** (press ⌘ + Space, type `Terminal`). Type `cd` and a space, drag the session folder into the window, and press Enter.
Check that you're in the right place:

```bash
ls
```

You should see `llm.py` and `step2_next_word.py`.

## Step 2: Check Python

```bash
python3 --version
```

You need 3.9 or higher. If it's missing or too old, install it from **https://www.python.org/downloads/**, then open a new Terminal window.

## Step 3: Install Ollama

Ollama is the free program that runs AI models on your laptop.

1. Download it from **https://ollama.com/download**.
2. Drag it into **Applications** and open it once.
3. Check that it works:

```bash
ollama --version
```

**Already have it?** Update it. Old versions can't run the models we use.

## Step 4: Download the models

```bash
ollama pull qwen3.5:2b
ollama pull qwen3.5:0.8b
ollama pull gemma3:270m
ollama pull embeddinggemma
```

| Model | Download | What we use it for |
|---|---|---|
| `qwen3.5:2b` | about 3 GB | The main model: chat, pictures, tools |
| `qwen3.5:0.8b` | about 1.3 GB | A smaller one to race against |
| `gemma3:270m` | 0.3 GB | A tiny one to race against |
| `embeddinggemma` | 0.6 GB | Searching your notes |

**16 GB of memory or more?** Also run `ollama pull qwen3.5:4b` (up to 4 GB). It is noticeably smarter.

## Step 5: Test it

```bash
python3 step2_next_word.py
```

If it asks you to pick a sentence and then shows percentages, **you're ready**.

## Step 6 (optional): Webcam and PDFs

Step 6 of the session can use your webcam, and step 8 reads PDFs. In the session folder, run:

```bash
python3 -m venv venv
source venv/bin/activate
pip install opencv-python pymupdf
```

Every time you open a new Terminal window, run `source venv/bin/activate` again first.

Without these, you can use any photo for step 6 and share with a neighbour for step 8.

## Step 7 (optional): Drawing pictures

Only for the **Draw** button in `chat_in_browser.py`. It needs an M1 Mac or newer and another 4.6 GB. The host shows this part, so most people can skip it.

Install `uv`, then open a new Terminal window:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Download the picture model by drawing one picture:

```bash
uvx --python 3.12 --from mflux==0.25.0 mflux-generate-flux2 \
  --model mflux-community/flux2-klein-4b-mflux-q4 --base-model flux2-klein-4b \
  --prompt "a red bicycle" --output first.png
```

---

## Weak laptop?

**Less than 8 GB of memory, or very slow?** Use the small model for everything:

```bash
export LLM_MODEL=qwen3.5:0.8b
```

**Can't run a model at all?** Share with a neighbour, or use the host's laptop over the Wi-Fi. The host gives you the address:

```bash
export LLM_SERVER=http://ADDRESS:11434
```

These settings last until you close that Terminal window.

---

## Fixing errors

### Ollama

| What you see | Fix |
|---|---|
| `command not found: ollama` | Open the Ollama app once and allow it to install the command. Then open a new Terminal window. |
| `could not connect` or `Can't reach Ollama` | Ollama isn't running. Open the app, or run `ollama serve` in a second Terminal window and leave it open. |
| `address already in use` | Ollama is already running, so you don't need `ollama serve`. Close that window and carry on. |
| `pull model manifest`, or it asks for a newer version | Update Ollama, then pull again. |
| `This model isn't on your laptop yet` | Run the `ollama pull` line it shows. |
| The download stops halfway | Run the same `ollama pull` again. It normally carries on from where it stopped. |
| `no space left on device` | Free up some space. `ollama list` shows your models and `ollama rm NAME` deletes one. |
| `model requires more system memory` | Close other apps, or use the small model (see "Weak laptop?"). |
| The app won't open on an old Mac | Ollama needs macOS 14 or newer. Update macOS, or use the host's laptop. |

### Python

| What you see | Fix |
|---|---|
| `command not found: python` | On a Mac, type `python3`. |
| A window asks to install "command line developer tools" | Click **Install**, wait for it to finish, and try again. |
| `can't open file ... No such file or directory` | You're in the wrong folder. Do the `cd` part of step 1 again. |
| `No module named 'llm'` | Same problem. Run the files from inside the session folder, and don't move them out of it. |
| `externally-managed-environment` | You skipped the `venv` lines in step 6. Run all three lines in order. |
| `No module named 'cv2'` or `'pymupdf'` | Run `source venv/bin/activate`, then the `pip install` line. |
| `pip install` runs for ages, or fails while "building" | Your macOS is too old for the newest version. This picks one that fits: `pip install --only-binary :all: opencv-python pymupdf` |

### Webcam, sound and the chat page

| What you see | Fix |
|---|---|
| `Could not open the webcam` | Open System Settings → Privacy & Security → Camera and switch on Terminal (or VS Code). Quit that app fully and open it again. |
| The wrong camera opens | It may be using your iPhone. Turn off Continuity Camera on the phone, or use a photo. |
| `The webcam opened but gave no picture` | Another app is using it. Close Zoom, Teams, FaceTime or the browser tab. |
| The chat page doesn't open by itself | Open the address it prints, usually `http://localhost:8000`. |
| The chat page has no models in the menu | Start Ollama, then reload the page. |
| The page ignores a change you made | Press Ctrl+C in Terminal, run `python3 chat_in_browser.py` again, and reload the page. |

### Speed

| What you see | Fix |
|---|---|
| The first answer takes ages | Normal. The model is loading. The next answers are faster. |
| Everything is slow | Plug in the charger, and close the browser and other big apps. Then try the small model. |
| It freezes in the middle of an answer | The Mac went to sleep. Keep the lid open, and run `caffeinate -di` in a spare Terminal window. |

**Still stuck?** Look at the last lines of Ollama's log and send them to the host:

```bash
tail -20 ~/.ollama/logs/server.log
```

---

## Getting your disk space back afterwards

```bash
ollama list
ollama rm qwen3.5:0.8b
```

The first line shows what you have. The second deletes one model.
