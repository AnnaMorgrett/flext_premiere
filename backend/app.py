import cv2
import os
from flask import Flask, Response

app = Flask(__name__)

# Muat file cascade
face_cascade = cv2.CascadeClassifier(
    os.path.join(os.path.dirname(__file__), "cascades", "haarcascade_frontalface_default.xml")
)

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"

def generate_frames():
    cap = cv2.VideoCapture("video.mp4")
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(debug=True)
