import cv2
import requests
import time

YOLO_SERVER = "http://192.168.1.10:5000/frame"

ROAD_ID = "B"   # change for each laptop

cam = cv2.VideoCapture(0)

while True:

    ret, frame = cam.read()

    if not ret:
        continue

    _, img = cv2.imencode(".jpg", frame)

    try:
        requests.post(
            YOLO_SERVER,
            files={"frame": img.tobytes()},
            data={"road": ROAD_ID}
        )
    except:
        pass

    time.sleep(1)