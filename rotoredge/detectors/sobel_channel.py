"""Pembanding: Sobel pada tiap kanal B, G, R terpisah, lalu diambil yang terkuat."""
import cv2
import numpy as np

INFO = {
    "ringkas": (
        "Citra dipisahkan menjadi tiga kanal warna, yaitu merah (R), hijau (G), dan biru (B). "
        "Operator Sobel diterapkan pada setiap kanal secara terpisah. Nilai gradien terbesar dari "
        "ketiga kanal kemudian dipilih sebagai kekuatan tepi pada piksel tersebut."
    ),
    "melihat": (
        "Perubahan nilai pada masing-masing kanal warna."
    ),
    "kelemahan": (
        "Ketiga kanal diproses secara terpisah, sehingga keterkaitan antarkanal diabaikan dan "
        "warna tidak diperlakukan sebagai satu kesatuan vektor."
    ),
    "sumber": [
        "Koschan, A., & Abidi, M. (2005). Detection and Classification of Edges in Color Images. IEEE Signal Processing Magazine, 22(1).",
    ],
}


def detect(frame):
    """frame BGR -> peta kekuatan tepi uint8 (0-255)."""
    blurred = cv2.GaussianBlur(frame, (5, 5), 0)
    mags = []
    for ch in cv2.split(blurred):
        gx = cv2.Sobel(ch, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(ch, cv2.CV_32F, 0, 1, ksize=3)
        mags.append(cv2.magnitude(gx, gy))
    return cv2.convertScaleAbs(np.maximum.reduce(mags))
