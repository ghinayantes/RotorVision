"""Daftar metode deteksi tepi: nama tampilan -> fungsi detect(frame) -> peta tepi uint8.

INFO berisi penjelasan singkat tiap metode untuk ditampilkan di antarmuka.
"""
from . import rotor, sobel_channel, sobel_gray

METHODS = {
    "Sobel grayscale": sobel_gray.detect,
    "Sobel per-kanal": sobel_channel.detect,
    "Rotor": rotor.detect,
}

INFO = {
    "Sobel grayscale": sobel_gray.INFO,
    "Sobel per-kanal": sobel_channel.INFO,
    "Rotor": rotor.INFO,
}
