from flask import Flask, request
from ultralytics import YOLO
import numpy as np
import cv2
import requests
import threading
import time

model = YOLO("yolov8n.pt")

RASPBERRY_PI = "http://192.168.1.50:6000/signal"

roads = ["A","B","C","D"]

densities = {r:0 for r in roads}

emergency = None

vehicle_classes = ["car","bus","truck","motorcycle"]

app = Flask(__name__)

@app.route("/frame", methods=["POST"])
def frame():

    global emergency

    road = request.form["road"]

    file = request.files["frame"].read()

    img = cv2.imdecode(np.frombuffer(file,np.uint8),1)

    results = model(img)

    h,w,_ = img.shape

    frame_area = h*w

    vehicle_area = 0

    for r in results:

        for box in r.boxes:

            cls = int(box.cls)

            label = model.names[cls]

            x1,y1,x2,y2 = map(int,box.xyxy[0])

            area = (x2-x1)*(y2-y1)

            if label in vehicle_classes:
                vehicle_area += area

            if label == "ambulance":
                emergency = road

    density = vehicle_area/frame_area

    densities[road] = density

    return {"status":"ok"}


def send_signal(road, t):

    try:
        requests.post(RASPBERRY_PI,json={
        "road":road,
        "time":t})
    except:
        pass


def scheduler():

    global emergency

    while True:

        if emergency:

            print("Emergency detected on road", emergency)

            send_signal(emergency,25)

            emergency = None

            continue

        for r in roads:

            d = densities[r]

            green_time = 10 + (d*20)

            print("Road",r,"density",d)

            send_signal(r,green_time)

            time.sleep(green_time)


if __name__ == "__main__":

    threading.Thread(target=scheduler).start()

    app.run(host="0.0.0.0", port=5000)