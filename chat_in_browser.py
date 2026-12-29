"""
CHAT IN YOUR BROWSER
====================
The same local models, in a web page instead of the terminal. Good for Malayalam, Hindi,
Tamil and Arabic, which many terminals can't draw properly.

Paste or drag in a picture, a PDF or a text file, or use the "Add file" button.
(PDFs need: pip install pymupdf)

To MAKE a picture, describe it and press Draw. Attach pictures first to use them as references,
and call them "image 1" and "image 2". (Drawing needs an M1 Mac or newer, and the FLUX.2 model.)

It looks like a website, but it runs on THIS laptop only. It works with the Wi-Fi off.

Run:   python chat_in_browser.py        (Ctrl+C to stop)
"""
import base64
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.request
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from llm import MODEL, SERVER, post

MAX_LETTERS = 12000     # how much of a file the model gets. More is slower, and small models get lost
MAX_PHOTOS = 3          # how many scanned PDF pages to look at

PAINTER = "mflux-community/flux2-klein-4b-mflux-q4"     # the model that draws
PICTURES = Path(__file__).resolve().parent / "pictures"  # every drawing is saved here
drawing = threading.Lock()                               # one drawing at a time

PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>My local AI</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1c2230;--soft:#626b7d;--line:#d9dee7;--me:#2456c7;--me-ink:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#14171d;--card:#1e232c;--ink:#e8ebf1;--soft:#9aa4b6;--line:#333b48;--me:#3b6fe0}}
*{box-sizing:border-box}
body{margin:0;height:100dvh;display:flex;flex-direction:column;background:var(--bg);color:var(--ink);
 font:17px/1.6 system-ui,"Noto Sans Malayalam","Malayalam Sangam MN","Nirmala UI",sans-serif}
header,footer{background:var(--card);border-bottom:1px solid var(--line);padding:10px 16px}
footer{border:0;border-top:1px solid var(--line)}
.row{max-width:820px;margin:auto;display:flex;gap:10px;align-items:center}
h1{font-size:18px;margin:0;flex:1}
select,button,textarea{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:7px 12px}
button{cursor:pointer}#send{background:var(--me);color:var(--me-ink);border-color:var(--me);min-width:78px}
textarea{flex:1;resize:none;width:100%}
:focus-visible{outline:2px solid var(--me);outline-offset:2px}
details{max-width:820px;margin:8px auto 0;font-size:15px;color:var(--soft)}details textarea{margin-top:6px;color:var(--ink)}
main{flex:1;overflow-y:auto;padding:18px 16px}#chat{max-width:820px;margin:auto;display:flex;flex-direction:column;gap:12px}
.m{padding:10px 15px;border-radius:14px;max-width:85%;white-space:pre-wrap;overflow-wrap:anywhere}
.user{align-self:flex-end;background:var(--me);color:var(--me-ink)}
.assistant{align-self:flex-start;background:var(--card);border:1px solid var(--line)}
.note{align-self:center;color:var(--soft);font-size:15px;text-align:center}
.m img{display:block;max-width:260px;max-height:260px;border-radius:8px;margin-bottom:6px}
.m img.drawn{max-width:min(512px,100%);max-height:none}.m small{display:block;color:var(--soft);margin-bottom:6px}
button:disabled{opacity:.45;cursor:default}
#tray{max-width:820px;margin:0 auto;display:flex;flex-wrap:wrap;gap:8px}#tray:not(:empty){margin-bottom:8px}
.file{display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:8px;padding:4px 6px 4px 8px;font-size:14px}
.file img{height:44px;border-radius:4px}.file button{padding:0 8px;border:0}
body.drop main{outline:3px dashed var(--me);outline-offset:-10px}
</style>
<header><div class="row"><h1>My local AI</h1>
<select id="model" aria-label="Model"></select><button id="clear">New chat</button></div>
<details><summary>Character (system prompt)</summary>
<textarea id="system" rows="4" placeholder="You are a grumpy pirate. Answer in 2 short sentences."></textarea></details></header>
<main><div id="chat"></div></main>
<footer><div id="tray"></div><div class="row"><button id="add">Add file</button><input id="pick" type="file" multiple hidden><textarea id="box" rows="2" placeholder="Type a message and press Enter, or describe a picture and press Draw" aria-label="Message" autofocus></textarea>
<button id="draw">Draw</button><button id="send">Send</button></div></footer>
<script>
const $ = id => document.getElementById(id);
let history = [], stop = null, files = [], canSee = [], loading = Promise.resolve();

function show(role, text) {
  const div = document.createElement("div");
  div.className = role === "note" ? "note" : "m " + role;
  div.textContent = text;
  $("chat").append(div);
  div.scrollIntoView({block: "end"});
  return div;
}
function newChat() {
  if (stop) stop.abort();
  history = [];
  files = [];
  tray();
  $("chat").replaceChildren();
  show("note", "Everything you type stays on this laptop.");
  $("box").focus();
}
function tray() {                                        // the files waiting to be sent
  $("tray").replaceChildren(...files.map(file => {
    const div = document.createElement("div"), x = document.createElement("button");
    div.className = "file";
    if (file.images.length) div.append(picture(file.images[0]));
    div.append(file.name);
    x.textContent = "✕";
    x.setAttribute("aria-label", "Remove " + file.name);
    x.onclick = () => { files = files.filter(f => f !== file); tray(); };
    div.append(x);
    return div;
  }));
}
function picture(data, kind = "jpeg") {
  const img = new Image();
  img.src = "data:image/" + kind + ";base64," + data;
  img.alt = "";
  return img;
}
async function shrink(blob) {                            // big photos are slow, so make them smaller
  const bitmap = await createImageBitmap(blob), size = Math.min(1, 1300 / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas"), pen = canvas.getContext("2d");
  canvas.width = Math.max(32, bitmap.width * size);
  canvas.height = Math.max(32, bitmap.height * size);
  pen.fillStyle = "#fff";
  pen.fillRect(0, 0, canvas.width, canvas.height);
  pen.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", 0.9).split(",")[1];
}
function addFiles(list) {                                // one at a time; send() waits for this
  loading = loading.then(() => readFiles(list, history));
}
async function readFiles(list, chat) {
  for (const blob of list) {
    const file = {name: blob.name || "picture", text: "", images: []};
    let problem = "";
    const wait = document.createElement("div");
    wait.className = "file";
    wait.textContent = "Reading " + file.name + "…";
    $("tray").append(wait);
    try {
      if (blob.type === "application/pdf") {
        const reply = await (await fetch("/pdf", {method: "POST", headers: {"Content-Type": "application/pdf"}, body: blob})).json();
        [file.text, file.images, problem] = [reply.text, reply.images, reply.problem];
      } else if (blob.type.startsWith("image/")) {
        file.images = [await shrink(blob)];
      } else {
        file.text = await blob.text();
        if (file.text.includes("\0")) { file.text = ""; throw 0; }     // not a text file
      }
    } catch (e) { problem = "Can't read " + file.name + ". Try a picture (.jpg, .png), a PDF or a text file."; }
    if (file.text.length > LIMIT) {
      file.text = file.text.slice(0, LIMIT);
      problem = file.name + " is long, so the model only gets the first part. For a whole PDF, use step8_ask_a_pdf.py.";
    }
    if (chat !== history) return;                        // "New chat" was clicked meanwhile
    if (problem) show("note", problem);
    if (file.text || file.images.length) files.push(file);
    tray();
  }
  $("box").focus();
}
function bold(div, text) {                               // turn **word** into bold
  div.replaceChildren(...text.split(/\*\*(.+?)\*\*/).map((part, i) => {
    if (i % 2 === 0) return part;
    const b = document.createElement("b");
    b.textContent = part;
    return b;
  }));
}
function busy(controller) {                              // while the AI works, Send becomes Stop
  stop = controller;
  $("send").textContent = stop ? "Stop" : "Send";
  $("draw").disabled = !!stop;
}
async function ask(path, data, each) {                   // send a request, handle each line as it arrives
  try {
    const reply = await fetch(path, {method: "POST", signal: stop.signal,
      headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)});
    const reader = reply.body.getReader(), decoder = new TextDecoder();
    let waiting = "", error = "";
    for (;;) {
      const {done, value} = await reader.read();
      if (done) return error;
      waiting += decoder.decode(value, {stream: true});
      const lines = waiting.split("\n");
      waiting = lines.pop();
      for (const line of lines.filter(Boolean)) {
        const piece = JSON.parse(line);
        error = piece.error || error;
        each(piece);
      }
      const main = document.querySelector("main");
      if (main.scrollHeight - main.scrollTop - main.clientHeight < 160) main.scrollTop = main.scrollHeight;
    }
  } catch (e) {
    return e.name === "AbortError" ? "" : "Lost contact with chat_in_browser.py. Is it still running?";
  }
}
async function draw() {
  await loading;
  if (stop) return;
  const prompt = $("box").value.trim(), images = files.flatMap(f => f.images);
  if (!prompt) { show("note", "Describe the picture first, then press Draw."); return; }
  busy(new AbortController());
  $("box").value = "";
  files = files.filter(f => !f.images.length);           // a text file can't be drawn from, so it stays
  tray();
  show("user", prompt).prepend(...images.map(data => picture(data)));
  const bubble = show("assistant", "Getting ready…");
  let width = 1024, height = 1024, done = false;
  if (images.length) {                                   // same shape as the first reference
    const first = picture(images[0]);
    await first.decode();
    const fit = n => Math.max(256, Math.round(n * 64 / Math.max(first.naturalWidth, first.naturalHeight)) * 16);
    [width, height] = [fit(first.naturalWidth), fit(first.naturalHeight)];
  }
  const error = await ask("/draw", {prompt, images, width, height}, piece => {
    if (piece.status) bubble.textContent = piece.status;
    if (!piece.picture) return;
    done = true;
    const img = picture(piece.picture, "png"), saved = document.createElement("small"), again = document.createElement("button");
    img.className = "drawn";
    img.alt = prompt;
    img.onload = () => bubble.scrollIntoView({block: "end"});
    saved.textContent = "Saved as pictures/" + piece.name;
    again.textContent = "Use this picture";
    again.onclick = async () => addFiles([new File([await (await fetch(img.src)).blob()], piece.name, {type: "image/png"})]);
    bubble.replaceChildren(img, saved, again);
  });
  if (error) { bubble.remove(); show("note", error); }
  else if (!done) bubble.textContent = "Stopped.";
  busy(null);
}
async function send() {
  if (stop) { stop.abort(); return; }
  await loading;
  if (stop) return;
  const images = files.flatMap(f => f.images), names = files.filter(f => f.text).map(f => f.name);
  const text = $("box").value.trim() || (files.length ? "What is this?" : "");
  if (!text) return;
  if (images.length && !canSee.includes($("model").value)) {
    show("note", $("model").value + " can't see pictures. Choose another model, such as " + (canSee[0] || "qwen3.5:2b") + ".");
    return;
  }
  const content = files.filter(f => f.text).map(f => "FILE " + f.name + ":\n" + f.text + "\n\n").join("") + text;
  const chat = history;                                  // "New chat" swaps in a fresh list
  $("box").value = "";
  chat.push(images.length ? {role: "user", content, images} : {role: "user", content});
  const mine = show("user", (names.length ? "[" + names.join(", ") + "]\n" : "") + text);
  mine.prepend(...images.map(data => picture(data)));
  files = [];
  tray();
  const bubble = show("assistant", "…");
  const system = $("system").value.trim();
  const messages = (system ? [{role: "system", content: system}] : []).concat(chat);   // the whole chat, every time
  busy(new AbortController());
  let answer = "";
  const error = await ask("/chat", {model: $("model").value, messages}, piece => {
    answer += piece.message ? piece.message.content : "";
    bold(bubble, answer || "…");
  });
  if (answer) chat.push({role: "assistant", content: answer});
  else { chat.pop(); bubble.remove(); }
  if (error) show("note", error);
  busy(null);
}
$("send").onclick = send;
$("draw").onclick = draw;
$("clear").onclick = newChat;
$("box").onkeydown = e => {                              // isComposing: an Indian-language keyboard is mid-letter
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!stop) send(); }
};
$("add").onclick = () => $("pick").click();
$("pick").onchange = () => { addFiles([...$("pick").files]); $("pick").value = ""; };
document.onpaste = e => {
  if (e.clipboardData.files.length) { e.preventDefault(); addFiles([...e.clipboardData.files]); }
};
document.ondragover = e => { e.preventDefault(); document.body.classList.add("drop"); };
document.ondragleave = e => { if (!e.relatedTarget) document.body.classList.remove("drop"); };
document.ondrop = e => { e.preventDefault(); document.body.classList.remove("drop"); addFiles([...e.dataTransfer.files]); };
fetch("/models").then(r => r.json()).then(({models, start, see, error}) => {
  canSee = see;
  for (const name of models) $("model").add(new Option(name, name, false, name === start));
  if (error) show("note", error);
});
newChat();
</script></html>"""


def models():
    """Every chat model on this laptop. Embedding models can't chat, so leave them out."""
    try:
        with urllib.request.urlopen(SERVER + "/api/tags", timeout=10) as reply:
            names = sorted(m["name"] for m in json.load(reply)["models"] if "embed" not in m["name"])
        see = []
        for name in names:                               # which ones accept pictures?
            with post("/api/show", {"model": name}) as reply:
                if "vision" in json.load(reply).get("capabilities", []):
                    see.append(name)
        return {"models": names, "start": MODEL, "see": see}
    except OSError:
        return {"models": [], "see": [], "error": "Can't reach Ollama. Run `ollama serve` in another terminal, then reload this page."}


def read_pdf(data):
    """Take the text out of a PDF. If it is a scan, turn the first pages into pictures instead."""
    try:
        import pymupdf
    except ImportError:
        return {"text": "", "images": [], "problem": "PDFs need one library. Run: pip install pymupdf"}
    try:
        pdf = pymupdf.open(stream=data, filetype="pdf")
        if pdf.needs_pass:
            return {"text": "", "images": [], "problem": "This PDF is locked with a password."}
        text = "\n".join(page.get_text() for page in pdf).strip()
        if len(text) > 30:
            return {"text": text, "images": [], "problem": ""}
        images = [base64.b64encode(page.get_pixmap(dpi=int(72 * 1300 / max(page.rect.width, page.rect.height)))
                                   .tobytes("jpeg")).decode() for page in list(pdf)[:MAX_PHOTOS]]
        problem = f"This PDF is scanned. The model will look at the first {MAX_PHOTOS} pages only." \
            if len(pdf) > MAX_PHOTOS else ""
        return {"text": "", "images": images, "problem": problem}
    except Exception as error:
        return {"text": "", "images": [], "problem": f"Can't open this PDF: {error}"}


def cannot_draw():
    """Why this laptop can't draw, or "" if it can."""
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        return "Drawing needs a Mac with an M1 chip or newer. Chatting works on any laptop."
    if not shutil.which("uvx"):
        return "Drawing needs uv. Get it from https://docs.astral.sh/uv and start this program again."
    cache = Path(os.environ.get("HF_HOME", Path.home() / ".cache/huggingface")) / "hub"
    if not (cache / ("models--" + PAINTER.replace("/", "--"))).exists():
        return ("The picture model isn't on this laptop yet. Run this once in a terminal (it downloads 4.6 GB):\n"
                f"uvx --python 3.12 --from mflux==0.25.0 mflux-generate-flux2 --model {PAINTER} "
                "--base-model flux2-klein-4b --prompt \"a red bicycle\" --output first.png")
    return ""


def draw(data):
    """Run the picture model. Report how it is going every second, then hand over the picture."""
    problem = cannot_draw()
    if problem:
        yield {"error": problem}
        return
    if not drawing.acquire(timeout=15):                   # after Stop, the last one needs a few seconds to close
        yield {"error": "It is already drawing a picture. Wait for that one to finish."}
        return
    try:
        with tempfile.TemporaryDirectory() as folder, open(Path(folder, "log"), "w+b") as log:
            PICTURES.mkdir(exist_ok=True)
            result = PICTURES / time.strftime("drawing_%Y%m%d_%H%M%S.png")
            references = []
            for number, image in enumerate(data["images"], 1):
                references.append(str(Path(folder, f"{number}.jpg")))
                Path(references[-1]).write_bytes(base64.b64decode(image))
            command = ["uvx", "--offline", "--python", "3.12", "--from", "mflux==0.25.0",
                       "mflux-generate-flux2-edit" if references else "mflux-generate-flux2",
                       "--model", PAINTER, "--base-model", "flux2-klein-4b",
                       "--width", str(int(data["width"])), "--height", str(int(data["height"])),
                       "--prompt=" + data["prompt"], "--output", str(result)]
            if references:
                command += ["--image-paths", *references]
            started = time.time()
            process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                       env={**os.environ, "HF_HUB_OFFLINE": "1"})
            try:
                while process.poll() is None:
                    said = Path(folder, "log").read_text(errors="replace")
                    steps = re.findall(r"(\d+)/(\d+) \[", said)       # its progress bar, such as 2/4 [
                    doing = "Getting ready"
                    if steps:
                        step, total = map(int, steps[-1])
                        doing = f"Drawing, step {step + 1} of {total}" if step < total else "Finishing"
                    yield {"status": f"{doing}… {time.time() - started:.0f} s"}
                    time.sleep(1)
            finally:
                process.terminate()                      # you pressed Stop (does nothing if it has finished)
                process.wait()
            if result.exists():
                yield {"picture": base64.b64encode(result.read_bytes()).decode(), "name": result.name}
            else:
                said = Path(folder, "log").read_text(errors="replace").strip()
                yield {"error": "The picture model stopped with a problem:\n" + said[-400:]}
    finally:
        drawing.release()


class Handler(BaseHTTPRequestHandler):
    def answer(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def do_GET(self):
        if self.path == "/":
            self.answer(PAGE.replace("LIMIT", str(MAX_LETTERS)), "text/html")
        elif self.path == "/models":
            self.answer(json.dumps(models()), "application/json")
        else:
            self.send_error(404)

    def do_POST(self):
        # Only accept these two types: other websites can't send them here without permission.
        kind = self.headers.get("Content-Type")
        if (self.path, kind) not in (("/chat", "application/json"), ("/draw", "application/json"),
                                     ("/pdf", "application/pdf")):
            return self.send_error(404)
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/pdf":
            return self.answer(json.dumps(read_pdf(body)), "application/json")
        data = json.loads(body)
        self.answer("", "application/x-ndjson")
        try:
            if self.path == "/draw":
                with closing(draw(data)) as pieces:      # closing: pressing Stop also stops the model
                    for piece in pieces:
                        self.wfile.write((json.dumps(piece) + "\n").encode())
                        self.wfile.flush()
                return
            with post("/api/chat", {"model": data["model"], "messages": data["messages"],
                                    "stream": True, "think": False}) as reply:
                for line in reply:                       # pass each word on as soon as it arrives
                    self.wfile.write(line)
                    self.wfile.flush()
        except SystemExit as problem:                    # llm.py explains problems this way
            self.wfile.write((json.dumps({"error": str(problem).strip()}) + "\n").encode())
        except (BrokenPipeError, ConnectionResetError):
            pass                                         # you pressed Stop or closed the page

    def log_message(self, *args):
        pass


def main():
    for port in range(8000, 8010):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)      # this laptop only
            break
        except OSError:
            continue
    else:
        raise SystemExit("Ports 8000 to 8009 are all busy. Close another program and try again.")
    address = f"http://localhost:{port}"
    print(f"Open {address} in your browser. Press Ctrl+C to stop.")
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
