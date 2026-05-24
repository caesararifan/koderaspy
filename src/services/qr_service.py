import cv2
import time
from pyzbar.pyzbar import decode
from src.utils.logger import get_logger

class QrService:
    def __init__(self):
        self.logger = get_logger()
        self.last_scan_data = None
        self.last_scan_time = 0
        # Pyzbar tidak butuh inisialisasi objek detector awal
        self.logger.info("[QR] Service Ready (Ultra Fast Mode via Pyzbar).")

    def scan_qr(self, frame):
        """
        Mencari QR Code menggunakan library PYZBAR (Cepat & Akurat).
        """
        try:
            if frame is None:
                return None

            # --- OPTIMASI 1: RESIZE ---
            # Perkecil gambar agar ZBar tidak perlu memproses jutaan piksel
            # Lebar 400px - 500px sudah sangat cukup untuk QR Code
            height, width = frame.shape[:2]
            target_width = 400
            
            if width > target_width:
                scaling_factor = target_width / float(width)
                new_dims = (target_width, int(height * scaling_factor))
                processed_frame = cv2.resize(frame, new_dims, interpolation=cv2.INTER_LINEAR)
            else:
                processed_frame = frame

            # --- OPTIMASI 2: GRAYSCALE ---
            # Ubah ke hitam putih. ZBar bekerja lebih cepat di mode ini.
            gray_frame = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2GRAY)

            # --- DETEKSI (Decoding) ---
            # decode() mengembalikan list objek yang ditemukan
            decoded_objects = decode(gray_frame)

            for obj in decoded_objects:
                # Ambil data teksnya
                qr_data = obj.data.decode("utf-8")
                
                # Filter QR kosong/sampah
                if not qr_data:
                    continue

                # --- DEBOUNCE LOGIC ---
                # Mencegah spam log jika QR yang sama terdeteksi terus menerus
                # Jeda 3 detik sebelum boleh scan QR yang SAMA lagi
                if qr_data != self.last_scan_data or (time.time() - self.last_scan_time > 3):
                    self.logger.info(f"[QR] Terdeteksi (Pyzbar): {qr_data}")
                    self.last_scan_data = qr_data
                    self.last_scan_time = time.time()
                    return qr_data

            return None

        except Exception as e:
            # Uncomment baris ini jika ingin melihat error di terminal
            # self.logger.error(f"[QR] Error scan: {e}")
            return None
