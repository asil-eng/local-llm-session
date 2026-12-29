"""
STEP 9 - Give it hands
======================
So far the model only talks. Here it can DO things on your laptop.

We send it a list of tools (ordinary Python functions). It can't run anything by
itself: it replies "please call open_website with this name", our code runs the
function, and we send the result back. An "AI agent" is this loop.

Run:   python step9_give_it_hands.py
Try:   what time is it?
       roll two dice and tell me the total
       open youtube
       save a note that the project is due on Friday
"""
import datetime
import json
import pathlib
import platform
import random
import subprocess
import webbrowser

from llm import ask, read

SITES = {"youtube": "https://www.youtube.com", "wikipedia": "https://www.wikipedia.org",
         "github": "https://github.com", "maps": "https://www.google.com/maps"}


# ---------- TOOLS: add your own function here, then describe it in TOOLS below ----------
def get_time():
    return datetime.datetime.now().strftime("%A %d %B %Y, %H:%M")


def roll_dice(count=1):
    return [random.randint(1, 6) for _ in range(min(int(count), 20))]


def open_website(name):
    if name.lower() not in SITES:                    # WE decide what is allowed
        return f"Not allowed. Choose one of: {', '.join(SITES)}"
    webbrowser.open(SITES[name.lower()])
    return f"Opened {name}"


def save_note(text):
    with open(pathlib.Path(__file__).parent / "my_notes.txt", "a", encoding="utf-8") as file:
        file.write(text + "\n")
    return "Saved to my_notes.txt"

def speak(text):                                     # the laptop's own voice, on Mac or Windows
    command = ["say"]
    if platform.system() == "Windows":
        command = ["powershell", "-NoProfile", "-Command",
                   "Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis."
                   "SpeechSynthesizer).Speak([Console]::In.ReadToEnd())"]
    subprocess.run(command, input=text, text=True)
    return "Said it out loud"

def tool(function, description, **parameters):
    """Describe a function in the format the model understands."""
    return {"type": "function", "function": {
        "name": function.__name__, "description": description,
        "parameters": {"type": "object", "properties": parameters,
                       "required": list(parameters)}}}


TOOLS = [
    tool(get_time, "Get the current date and time"),
    tool(roll_dice, "Roll six-sided dice",
         count={"type": "integer", "description": "How many dice to roll"}),
    tool(open_website, "Open a website in the browser",
         name={"type": "string", "enum": list(SITES)}),
    tool(save_note, "Save a short note to a file",
         text={"type": "string", "description": "The note to save"}),
    tool(speak, "Say something out loud through the speakers",
         text={"type": "string", "description": "The words to say"}),
]
FUNCTIONS = {f.__name__: f for f in (get_time, roll_dice, open_website, save_note,speak)}
# ----------------------------------------------------------------------------------------


def run(call):
    """Run the function the model asked for, and turn mistakes into text it can read."""
    name, arguments = call["function"]["name"], call["function"].get("arguments") or {}
    print(f"     [the model asks for: {name}({json.dumps(arguments)})]")
    try:
        result = FUNCTIONS[name](**arguments)
    except Exception as error:
        result = f"Error: {error}"
    print(f"     [our code answers:   {result}]")
    return {"role": "tool", "tool_name": name, "content": str(result)}


def main():
    messages = [{"role": "system", "content":
                 "You are a helpful laptop assistant. Use the tools when they help. Reply in one short sentence."}]
    print("Tell the assistant what to do. Type 'quit' to stop.")
    while True:
        request = read("\nYou: ")
        if request.lower() == "quit":
            break
        if not request:
            continue
        messages.append({"role": "user", "content": request})
        for _ in range(5):                           # the agent loop, with a limit
            reply = ask(messages, tools=TOOLS)["message"]
            messages.append(reply)
            if not reply.get("tool_calls"):
                print("AI:  " + reply["content"].strip())
                break
            messages += [run(call) for call in reply["tool_calls"]]


if __name__ == "__main__":
    main()
