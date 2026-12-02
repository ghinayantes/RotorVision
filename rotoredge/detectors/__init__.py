"""Daftar metode deteksi tepi: nama tampilan -> fungsi detect(frame) -> peta tepi uint8."""
from .sobel_gray import detect as sobel_gray
from .sobel_channel import detect as sobel_channel

METHODS = {
    "Sobel grayscale": sobel_gray,
    "Sobel per-kanal": sobel_channel,
    # "Rotor": rotor,   # aktifkan setelah detectors/rotor.py selesai
}
