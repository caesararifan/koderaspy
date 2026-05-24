import requests
import os
from src.utils.logger import get_logger

class ApiService:
    def __init__(self):
        self.logger = get_logger()
        # URL Utama untuk kirim transaksi (Save Poin)
        self.transaction_url = os.getenv("VPS_API_URL") 
        # URL Baru untuk Reset Status (Tambahkan ini)
        self.reset_url = os.getenv("VPS_RESET_URL") 
        
        self.secret_key = os.getenv("API_SECRET_KEY")
        self.headers = {
            "Content-Type": "application/json",
            "x-secret-key": self.secret_key
        }

    def send_transaction(self, qr_code, total_trash, points_earned):
        payload = {
            "qr_code": qr_code,
            "total_trash": total_trash,
            "points_earned": points_earned
        }

        self.logger.info(f"[API] Mengirim data transaksi ke {self.transaction_url}")

        try:
            # Timeout 5 detik agar program tidak macet
            response = requests.post(self.transaction_url, json=payload, headers=self.headers, timeout=5)

            if response.status_code == 200:
                self.logger.info("[API] Sukses! Poin terkirim.")
                return True
            else:
                self.logger.warning(f"[API] Gagal Kirim Poin. Respon: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            self.logger.error(f"[API] Error Koneksi Transaksi: {e}")
            return False

    # --- FUNGSI BARU UNTUK RESET STATUS ---
    def reset_device_status(self):
        """
        Dipanggil ketika AI tidak menemukan botol atau ada error,
        supaya status di database kembali ke 'idle'.
        """
        if not self.reset_url:
            self.logger.error("[API] VPS_RESET_URL belum diatur di file .env!")
            return False

        self.logger.info(f"[API] Meminta Reset Status ke {self.reset_url} ...")

        try:
            response = requests.post(self.reset_url, headers=self.headers, timeout=5)

            if response.status_code == 200:
                self.logger.info("[API] Status alat berhasil di-reset ke IDLE.")
                return True
            else:
                self.logger.warning(f"[API] Gagal Reset. Respon: {response.status_code} - {response.text}")
                return False
        
        except Exception as e:
            self.logger.error(f"[API] Error Koneksi Reset: {e}")
            return False
