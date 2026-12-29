"""
BONUS - The Watcher
===================
An agent you program with a sentence. It keeps looking through your webcam, decides
for itself whether your rule is true, and speaks up when it is.

  look  ->  decide (the AI)  ->  speak (our code)  ->  look again

The pictures stay in your laptop's memory and are never saved. Only film people who say yes.

Needs: pip install opencv-python
Run:   python bonus/watcher.py              (webcam, Ctrl+C to stop)
       python bonus/watcher.py photo.jpg    (check one picture, once)
"""
import base64
import pathlib
import platform
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from llm import ask, read                                          # noqa: E402

# ---------- CHANGE THIS PART ----------
WATCH_FOR = "a person is holding a phone"
THEN = "tell them off like a strict but funny teacher"
PAUSE = 2           # seconds between two looks
QUIET = 10          # seconds to stay quiet after speaking
# --------------------------------------


def decide(picture, watch_for):
    """The AI looks at the picture and answers one question: is it true?"""
    reply = ask([{"role": "user", "images": [picture],
                  "content": f"Look at this picture. Is this true: \"{watch_for}\"? Answer only YES or NO."}],
                options={"temperature": 0, "num_predict": 5})
    return reply["message"]["content"].strip().upper().startswith("YES")


def write_line(picture, watch_for, then):
    """The AI looks again and writes what to say. It is different every time."""
    reply = ask([{"role": "user", "images": [picture],
                  "content": f"You are watching this room and you talk through a speaker. Your orders: "
                             f"when {watch_for}, {then}. It is happening now! Write only the words you say "
                             f"out loud, in one short sentence. Mention something you can see. No emojis."}],
                options={"temperature": 0.9, "num_predict": 60})
    return reply["message"]["content"].strip().strip('"')


def speak(text):
    """The laptop's own voice, not the AI's."""
    if platform.system() == "Darwin":
        subprocess.run(["say"], input=text, text=True)
    elif platform.system() == "Windows":
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis."
                        "SpeechSynthesizer).Speak([Console]::In.ReadToEnd())"], input=text, text=True)


def react(picture, watch_for, then):
    line = write_line(picture, watch_for, then)
    print(f"         SAYS: {line}", flush=True)
    speak(line)


def take_picture(camera):
    import cv2
    for _ in range(5):                      # throw away old frames the camera has kept
        ok, frame = camera.read()
    if not ok:
        raise SystemExit("The webcam gave no picture. Is another app using it?")
    height, width = frame.shape[:2]
    frame = cv2.resize(frame, (640, int(640 * height / width)))
    return base64.b64encode(cv2.imencode(".jpg", frame)[1].tobytes()).decode()


def open_camera():
    try:
        import cv2
    except ImportError:
        raise SystemExit("The webcam needs OpenCV: pip install opencv-python")
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Could not open the webcam. On a Mac, allow camera access for "
                         "Terminal / VS Code in System Settings > Privacy & Security.")
    time.sleep(1)                           # the first frames are dark
    return camera


def main():
    print("Press Enter to keep the example.")
    watch_for = read(f"Watch for  [{WATCH_FOR}]: ") or WATCH_FOR
    then = read(f"Then       [{THEN}]: ") or THEN

    if len(sys.argv) > 1:
        picture = base64.b64encode(pathlib.Path(sys.argv[1]).read_bytes()).decode()
        yes = decide(picture, watch_for)
        print("\nYES" if yes else "\nno")
        if yes:
            react(picture, watch_for, then)
        return

    camera = open_camera()
    print("\nWatching. Press Ctrl+C to stop.\n")
    quiet_until = 0
    try:
        while True:
            picture = take_picture(camera)
            yes = decide(picture, watch_for)
            print(time.strftime("%H:%M:%S"), "YES" if yes else "no", flush=True)
            if yes and time.time() > quiet_until:
                react(picture, watch_for, then)
                quiet_until = time.time() + QUIET
            time.sleep(PAUSE)
    except KeyboardInterrupt:
        print("\nStopped watching.")
    finally:
        camera.release()


if __name__ == "__main__":
    main()
