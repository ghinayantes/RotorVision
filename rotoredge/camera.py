"""Pembungkus webcam."""
import cv2

from . import config


class Camera:
    def __init__(self, index=config.CAM_INDEX, width=config.WIDTH, height=config.HEIGHT):
        self.cap = cv2.VideoCapture(index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        if not self.cap.isOpened():
            raise RuntimeError("Kamera tidak bisa dibuka. Cek izin kamera atau ganti CAM_INDEX.")

    def read(self):
        """Ambil satu frame BGR yang sudah di-mirror. None kalau gagal."""
        ok, frame = self.cap.read()
        if not ok:
            return None
        return cv2.flip(frame, 1)

    def release(self):
        self.cap.release()
