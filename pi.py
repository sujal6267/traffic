import cv2
import requests
from flask import Flask, request
import RPi.GPIO as GPIO
import threading
import time

YOLO_SERVER = "http://192.168.1.10:5000/frame"

app = Flask(__name__)

GPIO.setmode(GPIO.BCM)

roads = {
"A": (17,27,22),
"B": (5,6,13),
"C": (19,26,21),
"D": (16,20,12)
}

for pins in roads.values():
    for p in pins:
        GPIO.setup(p, GPIO.OUT)

def all_red():
    for r in roads.values():
        red,yellow,green=r
        GPIO.output(red,1)
        GPIO.output(yellow,0)
        GPIO.output(green,0)

@app.route("/signal", methods=["POST"])
def signal():

    data = request.json
    road = data["road"]
    duration = int(data["time"])

    print("Green for road",road)

    all_red()

    red,yellow,green = roads[road]

    GPIO.output(red,0)
    GPIO.output(green,1)

    time.sleep(duration)

    GPIO.output(green,0)
    GPIO.output(yellow,1)

    time.sleep(2)

    GPIO.output(yellow,0)
    GPIO.output(red,1)

    return {"status":"ok"}

def camera_loop():

    cam = cv2.VideoCapture(0)  # USB webcam

    while True:

        ret, frame = cam.read()

        if not ret:
            continue

        _, img = cv2.imencode(".jpg", frame)

        try:
            requests.post(
                YOLO_SERVER,
                files={"frame": img.tobytes()},
                data={"road":"A"}
            )
        except:
            pass

        time.sleep(1)

if __name__ == "__main__":

    threading.Thread(target=camera_loop).start()

    app.run(host="0.0.0.0", port=6000)