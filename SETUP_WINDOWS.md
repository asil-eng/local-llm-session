# Setup for Windows

Do this **at home, before the session**. The downloads are about 5 GB, plus Ollama itself, whose installer is about 2 GB.

On a Mac? Use [SETUP_MAC.md](SETUP_MAC.md) instead.

**You need**

- Windows 10 (22H2) or Windows 11
- 8 GB of memory or more, and 20 GB of free disk space
- Python 3.9 or newer (step 2 checks this)

A graphics card makes it faster, but you don't need one.

This guide was written on a Mac and hasn't been tried on Windows yet. If something looks different, tell the host.

---

## Step 1: Get the session folder

Your host will send you a ZIP, or invite you to the GitHub page.

- **ZIP:** right-click it and choose **Extract All**. Don't run the files from inside the ZIP.
- **GitHub:** click the green **Code** button, then **Download ZIP**, and extract it.

Open the extracted folder until you can see `llm.py`. Click the address bar at the top, type `powershell` and press Enter. A blue or black window opens in the right folder. Check:

```powershell
dir
```

You should see `llm.py` and `step2_next_word.py`.

## Step 2: Check Python

```powershell
python --version
```

You need 3.9 or higher. If it's missing, or the Microsoft Store opens:

1. Download Python from **https://www.python.org/downloads/**.
2. Run the installer. If you see **Add python.exe to PATH**, tick it before you click Install.
3. Close PowerShell and open it again as in step 1.

## Step 3: Install Ollama

Ollama is the free program that runs AI models on your laptop.

1. Download it from **https://ollama.com/download** and run the installer.
2. Open it once. It then runs in the background, with an icon near the clock.
3. Close PowerShell, open it again, and check:

```powershell
ollama --version
```

**Already have it?** Update it. Old versions can't run the models we use.

## Step 4: Download the models

```powershell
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

```powershell
python step2_next_word.py
```

If it asks you to pick a sentence and then shows percentages, **you're ready**.

## Step 6 (optional): Webcam and PDFs

Step 6 of the session can use your webcam, and step 8 reads PDFs. In the session folder, run:

```powershell
python -m venv venv
venv\Scripts\activate
pip install opencv-python pymupdf
```

Every time you open a new PowerShell window, run `venv\Scripts\activate` again first.

Without these, you can use any photo for step 6 and share with a neighbour for step 8.

**The Draw button** in `chat_in_browser.py` only works on Macs with an M1 chip or newer. Everything else on that page works on Windows.

---

## Weak laptop?

**Less than 8 GB of memory, or very slow?** Use the small model for everything:

```powershell
$env:LLM_MODEL="qwen3.5:0.8b"
```

**Can't run a model at all?** Share with a neighbour, or use the host's laptop over the Wi-Fi. The host gives you the address:

```powershell
$env:LLM_SERVER="http://ADDRESS:11434"
```

These settings last until you close that window.

**Using Command Prompt instead of PowerShell?** Write them like this, without quotes: `set LLM_MODEL=qwen3.5:0.8b`

---

## Fixing errors

### Ollama

| What you see | Fix |
|---|---|
| `ollama is not recognized` | Close every PowerShell window and open a new one. Still there? Restart the laptop. |
| `could not connect` or `Can't reach Ollama` | Open Ollama from the Start menu and look for its icon near the clock. |
| `Only one usage of each socket address` | Ollama is already running, so you don't need `ollama serve`. Close that window and carry on. |
| `pull model manifest`, or it asks for a newer version | Update Ollama, then pull again. |
| `This model isn't on your laptop yet` | Run the `ollama pull` line it shows. |
| The download stops halfway | Run the same `ollama pull` again. It normally carries on from where it stopped. |
| Not enough space on drive C | Free up some space, or store the models on another drive (see below). |
| `model requires more system memory` | Close other apps, or use the small model (see "Weak laptop?"). |
| Crashes or graphics errors | Update your graphics driver. NVIDIA cards need version 551.61 or newer. |
| Strange squares while downloading | Harmless. The old Windows 10 terminal font can't draw some symbols. |

### Python

| What you see | Fix |
|---|---|
| `Python was not found`, or the Microsoft Store opens | Install Python as in step 2. If it still happens, search the Start menu for **App execution aliases** and switch off the two `python` entries. |
| `python is not recognized` | Try `py` instead of `python`. If that works, use `py` everywhere. If not, install Python again and tick **Add python.exe to PATH**. |
| `can't open file ... No such file or directory` | You're in the wrong folder. Open PowerShell from the session folder, as in step 1. |
| `No module named 'llm'` | Same problem. Run the files from inside the session folder, and don't move them out of it. |
| `running scripts is disabled on this system` | See "Scripts are disabled" below. |
| `No module named 'cv2'` or `'pymupdf'` | Run `venv\Scripts\activate`, then the `pip install` line. |
| `pip install` fails while "building" | This picks a version that fits your Python: `pip install --only-binary :all: opencv-python pymupdf` |
| `pip` can't find any version at all | You may have the 32-bit Python. Install the 64-bit one from python.org. |
| `UnicodeEncodeError` | Run `$env:PYTHONUTF8="1"` and try again. |

### Webcam and the chat page

| What you see | Fix |
|---|---|
| `Could not open the webcam` | Open Settings → Privacy & security → Camera, and allow **desktop apps** to use it. On Windows 10 it's under Settings → Privacy → Camera. |
| `The webcam opened but gave no picture` | Another app is using it. Close Zoom, Teams or the browser tab. |
| The webcam takes a minute to open | Run `$env:OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS="0"` first. If it's still slow, use a photo. |
| The chat page doesn't open by itself | Open the address it prints, usually `http://localhost:8000`. |
| The chat page has no models in the menu | Start Ollama, then reload the page. |
| Draw says it needs a Mac | That's expected. Chat, pictures and PDFs still work. |

### Speed

| What you see | Fix |
|---|---|
| The first answer takes ages | Normal. The model is loading. The next answers are faster. |
| Everything is slow | Plug in the charger, and close the browser and other big apps. Then try the small model. |

### Scripts are disabled

This allows scripts for your own account, and you only do it once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Type `Y`, then run `venv\Scripts\activate` again. On a school or work laptop this may be blocked. In that case, skip `activate` and use the full path each time:

```powershell
venv\Scripts\python -m pip install opencv-python pymupdf
venv\Scripts\python step8_ask_a_pdf.py
```

### Store the models on another drive

1. Search the Start menu for **environment variables** and open **Edit environment variables for your account**.
2. Click **New**. The name is `OLLAMA_MODELS` and the value is a folder, such as `D:\ollama`.
3. Quit Ollama from its icon near the clock, open it again, and open a new PowerShell window.
4. Pull the models again.

### Step 9: "speak" gives an error

The `speak` tool in `step9_give_it_hands.py` uses the Mac's voice. Replace that function with this one:

```python
def speak(text):
    command = ("Add-Type -AssemblyName System.Speech; "
               "(New-Object System.Speech.Synthesis.SpeechSynthesizer)"
               ".Speak([Console]::In.ReadToEnd())")
    subprocess.run(["powershell", "-NoProfile", "-Command", command],
                   input=text, text=True)
    return "Said it out loud"
```

**Still stuck?** Look at the last lines of Ollama's log and send them to the host:

```powershell
Get-Content $env:LOCALAPPDATA\Ollama\server.log -Tail 20
```

---

## Getting your disk space back afterwards

```powershell
ollama list
ollama rm qwen3.5:0.8b
```

The first line shows what you have. The second deletes one model.
