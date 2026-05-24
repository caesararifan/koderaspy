import time
import cv2
import requests
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from src.services.camera_service import CameraService
from src.services.serial_service import SerialService

# Load .env dengan path absolut
base_dir = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=base_dir / '.env')

class MainController:
    def __init__(self):
        raw_url = os.getenv("VPS_API_URL", "").strip()
        base_api = raw_url.replace("/v1/transaction", "").rstrip("/")
        
        self.VPS_TRIGGER_URL = f"{base_api}/v1/device/check-trigger"
        self.VPS_RESET_URL    = f"{base_api}/v1/device/reset"
        self.VPS_SAVE_URL     = f"{base_api}/v1/transaction/save"
        self.VPS_AI_URL       = os.getenv("VPS_AI_URL")

        self.camera = None
        self.is_session_active = False
        self.current_qr_code = None
        self.user_name = None
        
        try:
            self.serial = SerialService()
            self.serial_ready = True
        except:
            self.serial_ready = False

    def start(self):
        os.system('clear')
        print("="*50)
        print("      SMART TRASH SYSTEM - STANDBY MODE")
        print("="*50)
        print(f"📡 API TARGET : {self.VPS_TRIGGER_URL}")
        print("-"*50)
        print("Menunggu perintah...", end="", flush=True)

        while True:
            try:
                if not self.is_session_active:
                    self.check_web_trigger()
                else:
                    self.process_trash_phase()
                time.sleep(1)
            except Exception as e:
                print(f"\n[LOOP ERROR] {e}")
                time.sleep(2)

    def check_web_trigger(self):
        try:
            print(".", end="", flush=True)
            res = requests.get(self.VPS_TRIGGER_URL, timeout=5)
            if res.status_code == 200:
                data = res.json()
                if data.get("status") == "active":
                    user = data.get("user", {})
                    self.user_name = user.get("name", "User")
                    self.current_qr_code = user.get("qr_code")

                    print(f"\n\n🚀 TRIGGER DITERIMA: {self.user_name}")
                    
                    # Inisialisasi kamera satu kali di sini
                    self.camera = CameraService()
                    if self.camera.start_camera():
                        print("✅ Kamera Flexible Berhasil Terhubung!")
                        self.is_session_active = True
                    else:
                        print("❌ GAGAL: Kamera tidak merespon.")
                        self.force_reset_server()
        except:
            pass

    def process_trash_phase(self):
        print(f"\n>>> SESI AKTIF: {self.user_name}")
        
        # Countdown 5 detik
        for i in range(5, 0, -1):
            import sys
            sys.stdout.write(f"\r    [📸] Menyiapkan jepretan dalam: {i} detik... ")
            sys.stdout.flush()
            
            # PENTING: Terus ambil frame agar feed video ke Flask berjalan
            if self.camera:
                self.camera.get_frame()
                
            time.sleep(1)

        print(f"\r    [📸] JEPRET! Menganalisis...               ", flush=True)
        
        # Ambil frame final untuk dikirim ke AI
        frame = self.camera.get_frame()
        
        if frame is not None:
            self.analyze_and_process(frame)
        else:
            print("    [!] Error: Frame tetap None (Cek kabel flexible).")
            self.force_reset_server()

        # Matikan kamera agar hardware dilepas kembali
        if self.camera:
            self.camera.release()
        
        self.camera = None
        self.is_session_active = False
        print(">>> KEMBALI STANDBY.\n" + "="*50)

    def analyze_and_process(self, frame):
        try:
            _, img_encoded = cv2.imencode(".jpg", frame)
            files = {"file": ("image.jpg", img_encoded.tobytes(), "image/jpeg")}
            res = requests.post(self.VPS_AI_URL, files=files, timeout=20)

            if res.status_code == 200:
                detected = res.json().get("data", {}).get("objects", [])
                print(f"    [AI] Deteksi: {detected}")

                if any(x in str(detected).lower() for x in ['bottle', 'plastic']):
                    print("    ✅ HASIL: VALID (BOTOL PLASTIK)")
                    if self.serial_ready:
                        self.serial.send_command("OPEN")
                        time.sleep(5)
                        self.serial.send_command("CLOSE")
                    self.add_points()
                else:
                    print("    ❌ HASIL: INVALID")
                    self.force_reset_server()
            else:
                self.force_reset_server()
        except:
            self.force_reset_server()

    def add_points(self):
        payload = {"qr_code": self.current_qr_code, "points": 50, "amount": 1}
        requests.post(self.VPS_SAVE_URL, json=payload, timeout=5)

    def force_reset_server(self):
        try: requests.post(self.VPS_RESET_URL, timeout=5)
        except: pass
