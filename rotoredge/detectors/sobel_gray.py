"""Baseline: Sobel pada gambar grayscale (informasi warna dibuang)."""
import cv2

INFO = {
    "ringkas": (
        "Citra berwarna terlebih dahulu dikonversi menjadi citra skala keabuan (grayscale), "
        "sehingga setiap piksel hanya memiliki satu nilai kecerahan. Operator Sobel kemudian "
        "menghitung gradien kecerahan pada arah horizontal dan vertikal. Piksel dengan besar "
        "gradien yang tinggi ditetapkan sebagai tepi."
    ),
    "melihat": (
        "Perubahan kecerahan (intensitas). Informasi warna tidak digunakan."
    ),
    "kelemahan": (
        "Dua warna yang berbeda tetapi memiliki tingkat kecerahan yang sama (isoluminan), "
        "misalnya merah dan hijau tertentu, menghasilkan nilai keabuan yang sama. Akibatnya, "
        "batas di antara keduanya tidak terdeteksi."
    ),
    "sumber": [
        "Sobel, I., & Feldman, G. (1968). A 3×3 Isotropic Gradient Operator for Image Processing.",
    ],
}


def detect(frame):
    """frame BGR -> peta kekuatan tepi uint8 (0-255)."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    return cv2.convertScaleAbs(cv2.magnitude(gx, gy))
