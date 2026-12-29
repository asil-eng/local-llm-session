"""
STEP 6 - Private eyes
=====================
The model looks through your webcam and narrates you like a wildlife documentary.
The picture goes from your camera to your own laptop's memory and nowhere else.
You can do this with the Wi-Fi off.

Run:   python step6_private_eyes.py              (webcam, needs opencv-python)
       python step6_private_eyes.py photo.jpg    (any picture, nothing to install)
"""
import base64
import sys

from llm import read, say

STYLES = {
    "1": "You are a wildlife documentary narrator. Describe the human in this picture as a rare animal, "
         "in 2 funny, kind sentences. Mention something you can really see.",
    "2": "You are a detective. List 3 clues you can see in this picture and what each one suggests.",
    "3": "You are a sports commentator. Shout about what is happening in this picture in 2 excited sentences.",
    "4": "List every object you can see in this picture, separated by commas.",
}


def photo_from_webcam():
    """Take one picture and return it as JPEG bytes."""
    try:
        import cv2
    except ImportError:
        raise SystemExit("The webcam needs OpenCV: pip install opencv-python\n"
                         "Or use a picture: python step6_private_eyes.py photo.jpg")
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise SystemExit("Could not open the webcam. On a Mac, allow camera access for "
                         "Terminal / VS Code in System Settings > Privacy & Security.")
    for _ in range(15):                     # the first frames are dark, so skip them
        ok, frame = camera.read()
    camera.release()
    if not ok:
        raise SystemExit("The webcam opened but gave no picture. Is another app using it?")
    height, width = frame.shape[:2]
    frame = cv2.resize(frame, (640, int(640 * height / width)))      # smaller = faster
    return cv2.imencode(".jpg", frame)[1].tobytes()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    while True:
        print("\n1 = documentary   2 = detective   3 = sports   4 = list objects   q = quit")
        choice = read("Or type your own question about the picture: ")
        if choice.lower() == "q":
            break
        prompt = STYLES.get(choice, choice or STYLES["1"])
        if path:
            with open(path, "rb") as file:
                picture = file.read()
        else:
            picture = photo_from_webcam()
        print()
        say([{"role": "user", "content": prompt,
              "images": [base64.b64encode(picture).decode()]}],
            options={"num_predict": 200})


if __name__ == "__main__":
    main()
