import cv2
import os
import time
from flask import Flask, Response

app = Flask(__name__)

# Path ke file cascade
cascade_path = os.path.join(os.path.dirname(__file__), "cascades", "haarcascade_frontalface_default.xml")
face_cascade = cv2.CascadeClassifier(cascade_path)

def generate_frames():
    # Ganti 0 dengan path ke file video jika ingin menggunakan file video
    cap = cv2.VideoCapture("video.mp4")  
    # Turunkan resolusi untuk mengurangi beban CPU
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    
    frame_skip = 2  # Proses setiap 2 frame saja
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        if frame_count % frame_skip != 0:
            continue  # Lewati frame ini untuk mengurangi beban

        # Unggah frame ke GPU (jika OpenCV dengan CUDA sudah terpasang)
        try:
            gpu_frame = cv2.cuda_GpuMat()
            gpu_frame.upload(frame)
            # Konversi ke grayscale menggunakan CUDA
            gpu_gray = cv2.cuda.cvtColor(gpu_frame, cv2.COLOR_BGR2GRAY)
            gray = gpu_gray.download()
        except Exception as e:
            # Jika modul cv2.cuda tidak tersedia, fallback ke CPU
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Deteksi wajah menggunakan cascade (di CPU)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        # Tambahkan sedikit delay untuk mengurangi penggunaan CPU
        time.sleep(0.02)
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route("/")
def index():
    return "<p>Selamat datang! Untuk melihat stream video, akses /video_feed.</p>"

if __name__ == "__main__":
    app.run(debug=True)
