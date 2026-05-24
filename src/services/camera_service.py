import cv2
import os
import time
from dotenv import load_dotenv

class CameraService:
    def __init__(self):
        load_dotenv()
        # Ambil index dari .env, default 0 untuk /dev/video0
        self.camera_index = int(os.getenv("CAMERA_INDEX", 0))
        self.cap = None

    def start_camera(self):
        # Membuka kamera menggunakan backend V4L2
        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_V4L2)
        
        # Paksa format MJPG agar data mengalir lancar dari driver rpicam
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        if not self.cap.isOpened():
            print(f"❌ Gagal membuka kamera /dev/video{self.camera_index}")
            return False
            
        # Beri jeda 2 detik agar sensor stabil setelah inisialisasi
        time.sleep(2.0) 
        return True

    def get_frame(self):
        if self.cap and self.cap.isOpened():
            # Flush buffer: Ambil beberapa frame agar mendapatkan gambar terbaru
            for _ in range(5):
                self.cap.grab()
            
            ret, frame = self.cap.retrieve()
            
            # Jika retrieve gagal, coba baca langsung sebagai backup
            if not ret or frame is None:
                ret, frame = self.cap.read()
                
            return frame if ret else None
        return None

    def release(self):
        if self.cap:
            self.cap.release()
            self.cap = None
