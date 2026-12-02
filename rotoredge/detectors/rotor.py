"""Detektor tepi berbasis rotor (aljabar geometri). BELUM DIIMPLEMENTASI.

Diisi setelah membaca bab 29 (Bayro-Corrochano & Flores) dan paper Mishra dkk.
Kontraknya sama dengan detektor lain:

    detect(frame_bgr: ndarray HxWx3 uint8) -> ndarray HxW uint8  (peta kekuatan tepi)

Setelah jadi, daftarkan di detectors/__init__.py:
    from .rotor import detect as rotor
    METHODS["Rotor"] = rotor
Tombol ganti metode di main.py akan otomatis mengenalinya.

Saran: tulis dengan operasi NumPy (seluruh array sekaligus), bukan loop per piksel.
"""


def detect(frame):
    raise NotImplementedError("Detektor rotor belum diimplementasikan.")
