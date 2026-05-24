import cv2
import time

# Inisialisasi kamera
cap = cv2.VideoCapture(0)
time.sleep(2) # Memberi waktu sensor untuk menyesuaikan cahaya

ret, frame = cap.read()

if ret:
    cv2.imwrite('test_sampah.jpg', frame)
    print("✅ Berhasil! Gambar tersimpan sebagai test_sampah.jpg")
else:
    print("❌ Gagal mengambil gambar.")

cap.release()
