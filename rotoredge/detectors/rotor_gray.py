"""Gabungan: rotor (perubahan warna) dan Sobel grayscale (perubahan kecerahan), diambil yang terkuat.

Rotor buta terhadap selisih warna yang sejajar sumbu abu-abu (ruang nol proyeksi P),
grayscale buta terhadap selisih warna di ruang nol fungsional luma. Kedua ruang nol hanya
beririsan di vektor nol, jadi maksimum keduanya bereaksi pada setiap batas.
"""
import numpy as np

from . import rotor, sobel_gray

INFO = {
    "ringkas": (
        "Kekuatan tepi dihitung dua kali: dengan rotor, yang peka terhadap perubahan warna, dan "
        "dengan Sobel grayscale, yang peka terhadap perubahan kecerahan. Nilai yang lebih besar "
        "dari keduanya dipakai sebagai kekuatan tepi pada setiap piksel."
    ),
    "melihat": (
        "Perubahan warna (rona dan saturasi) sekaligus perubahan kecerahan."
    ),
    "kelemahan": (
        "Waktu prosesnya sedikit lebih lama daripada rotor saja, dan derau pada salah satu "
        "metode ikut muncul di hasil gabungan."
    ),
    "sumber": rotor.INFO["sumber"][1:] + sobel_gray.INFO["sumber"],
}


def detect(frame):
    """frame BGR -> peta kekuatan tepi uint8 (0-255)."""
    return np.maximum(rotor.detect(frame), sobel_gray.detect(frame))
