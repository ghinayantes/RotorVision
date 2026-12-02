"""Konstanta aplikasi."""

CAM_INDEX = 0                # 0 = webcam bawaan; coba 1, 2 kalau salah kamera
WIDTH, HEIGHT = 1280, 720    # resolusi kamera/tampilan yang diminta (driver bisa memberi yang lain)
PROC_W = 640                 # lebar gambar untuk pemrosesan (lebih kecil = lebih cepat)
MIN_AREA_RATIO = 0.02        # kontur lebih kecil dari 2% luas frame diabaikan
DEFAULT_THRESH = 60          # nilai awal slider threshold (0-255)
WINDOW = "RotorVision"
