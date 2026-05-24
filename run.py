import os
import cv2
import time
import threading
from flask import Flask, Response, render_template # Tambahkan render_template
from src.main_controller import MainController

# Bunuh proses Flask lama
os.system("sudo fuser -k 5000/tcp 2>/dev/null")

app = Flask(__name__)
controller = MainController()

# --- ROUTE BARU UNTUK DASHBOARD ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    def generate():
        while True:
            # Mengambil frame dari camera_service yang sedang berjalan
            if controller.camera and controller.camera.cap:
                frame = controller.camera.get_frame()
                if frame is not None:
                    _, buffer = cv2.imencode('.jpg', frame)
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            else:
                time.sleep(1)
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    print("[SYSTEM] Menjalankan Dashboard di http://localhost:5000")
    
    # Flask di Thread
    t = threading.Thread(target=lambda: app.run(host='0.0.0.0', port=5000, threaded=True, use_reloader=False))
    t.daemon = True
    t.start()

    # Main Controller
    controller.start()
