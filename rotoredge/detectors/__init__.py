"""Daftar metode deteksi tepi: nama tampilan -> fungsi detect(frame) -> peta tepi uint8.

INFO berisi penjelasan singkat tiap metode untuk ditampilkan di antarmuka.
"""
from . import rotor, rotor_gray, sobel_channel, sobel_gray

METHODS = {
    "Sobel grayscale": sobel_gray.detect,
    "Sobel per-kanal": sobel_channel.detect,
    "Rotor": rotor.detect,
    "Rotor + kecerahan": rotor_gray.detect,
}

INFO = {
    "Sobel grayscale": sobel_gray.INFO,
    "Sobel per-kanal": sobel_channel.INFO,
    "Rotor": rotor.INFO,
    "Rotor + kecerahan": rotor_gray.INFO,
}
