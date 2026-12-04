"""Deteksi tepi warna dengan konvolusi rotor (Mishra dkk. 2008, Sec. 7.1; Mishra dkk. 2015, Sec. 4).

Langkah (eq. 7-9 paper 2008, eq. 22-26 paper 2015):
1. Tiap piksel c = (r, g, b) adalah satu vektor di ruang warna.
2. Rotor R = cos(pi/4) + n sin(pi/4), n = (1,1,1)/sqrt3 (sumbu abu-abu).
   R c R~ memutar komponen warna yang tegak lurus sumbu abu-abu sejauh +90 derajat;
   R~ c R memutar sejauh -90 derajat. Komponen sejajar sumbu abu-abu (intensitas) tetap.
3. Mask horizontal 3x3:   mL = [R R R; 0 0 0; R~ R~ R~],  mR = [R~ R~ R~; 0 0 0; R R R]
   c^(m,n) = s^2 [ R (jumlah 3 piksel baris atas) R~ + R~ (jumlah 3 piksel baris bawah) R ]
   dengan s^2 = 1/6. Mask vertikal: baris dan kolom ditukar.
4. Di daerah warna seragam kedua putaran saling menghapus, c^ jatuh di sumbu abu-abu (eq. 5).
   Di batas warna c^ keluar dari sumbu abu-abu (eq. 6): itulah tepi.

Paper menampilkan c^ sebagai gambar berwarna dan tidak memberi rumus kekuatan tepi.
Pilihan program ini (bukan dari paper): kekuatan tepi = panjang komponen c^ yang tegak lurus
sumbu abu-abu, dikali 2 supaya sama dengan selisih kroma rata-rata baris atas dan bawah
(skala 0-255), lalu digabung arah horizontal dan vertikal seperti magnitudo Sobel.

Konsekuensi yang dinyatakan paper: batas yang hanya berbeda kecerahan (hitam-putih)
tidak terdeteksi, karena rotor hanya melihat perubahan kroma (hue dan saturasi).
"""
import cv2
import numpy as np

from .. import ga

INFO = {
    "ringkas": (
        "Setiap piksel dipandang sebagai sebuah vektor dalam ruang warna tiga dimensi (R, G, B). "
        "Rotor R = cos(π/4) + n sin(π/4), dengan n sebagai sumbu abu-abu, memutar komponen warna "
        "piksel pada baris atas sebesar +90°. Kebalikannya, R̃, memutar piksel pada baris bawah "
        "sebesar −90°. Hasil kedua putaran tersebut kemudian dijumlahkan. Pada daerah berwarna "
        "seragam, kedua putaran saling meniadakan sehingga hasilnya terletak pada sumbu abu-abu. "
        "Pada batas antarwarna, komponen warna tidak saling meniadakan, dan sisa komponen inilah "
        "yang ditetapkan sebagai tepi."
    ),
    "melihat": (
        "Perubahan kromatisitas (rona dan saturasi), dengan warna diperlakukan sebagai satu "
        "kesatuan vektor."
    ),
    "kelemahan": (
        "Komponen yang sejajar dengan sumbu abu-abu, yaitu kecerahan, tidak terpengaruh oleh "
        "rotasi. Oleh karena itu, batas yang hanya berbeda kecerahan, misalnya antara hitam dan "
        "putih, tidak terdeteksi."
    ),
    "sumber": [
        "Bayro-Corrochano, E., & Flores, S. (2002). Color Edge Detection Using Rotors. Dalam L. Dorst, C. Doran, & J. Lasenby (Ed.), Applications of Geometric Algebra in Computer Science and Engineering (hlm. 333–339). Birkhäuser.",
        "Mishra, B., Wilson, P., & Al-Hashimi, B. M. (2008). Advancement in Color Image Processing Using Geometric Algebra. Prosiding EUSIPCO 2008.",
        "Mishra, B., Wilson, P., & Wilcock, R. (2015). A Geometric Algebra Co-Processor for Color Edge Detection. Electronics, 4(1), 94–117.",
    ],
}

GRAY_AXIS = np.ones(3) / np.sqrt(3)
R = ga.rotor(GRAY_AXIS, np.pi / 4)
R_REV = ga.reverse(R)
# Sandwich R v R~ linear terhadap v, jadi cukup dihitung sekali untuk e1, e2, e3.
# Kolom ke-i = R e_i R~. Hasilnya identik dengan menghitung sandwich per piksel, tapi jauh lebih cepat.
M_R = ga.sandwich(R, np.eye(3)).T.astype(np.float32)
M_R_REV = ga.sandwich(R_REV, np.eye(3)).T.astype(np.float32)
S2 = 1 / 6      # s^2, s = 1/sqrt6 (eq. 9 paper 2008)
GAIN = 2.0      # 2 * |kroma c^| = selisih kroma rata-rata baris atas vs bawah
VIS_GAIN = 6.0  # penguat kroma khusus tampilan visualize(), supaya batas warna terlihat jelas

UPPER = np.array([[1, 1, 1], [0, 0, 0], [0, 0, 0]], np.float32)
LOWER = UPPER[::-1].copy()


def _rgb(frame_bgr):
    return frame_bgr[..., ::-1].astype(np.float32)


def convolve(c, vertical=False):
    """Konvolusi rotor eq. 7: c^ = s^2 [R (sum atas) R~ + R~ (sum bawah) R]. c: HxWx3 float."""
    up, low = (UPPER.T, LOWER.T) if vertical else (UPPER, LOWER)
    sum_up = cv2.filter2D(c, -1, up, borderType=cv2.BORDER_REPLICATE)
    sum_low = cv2.filter2D(c, -1, low, borderType=cv2.BORDER_REPLICATE)
    return S2 * (cv2.transform(sum_up, M_R) + cv2.transform(sum_low, M_R_REV))


def _chroma(c_hat):
    """Komponen c^ yang tegak lurus sumbu abu-abu."""
    return c_hat - c_hat.mean(axis=-1, keepdims=True)


def detect(frame):
    """frame BGR -> peta kekuatan tepi uint8 (0-255)."""
    c = _rgb(frame)
    h = np.linalg.norm(_chroma(convolve(c)), axis=-1)
    v = np.linalg.norm(_chroma(convolve(c, vertical=True)), axis=-1)
    return np.clip(GAIN * np.hypot(h, v), 0, 255).astype(np.uint8)


def visualize(frame):
    """Gambar c^ seperti Fig. 4 paper 2008: abu-abu di daerah seragam, berwarna di batas warna.

    Intensitas diambil dari c^ horizontal; kroma horizontal dan vertikal dijumlah dan
    dikuatkan VIS_GAIN kali supaya terlihat (hanya untuk tampilan). Return BGR uint8.
    """
    c = _rgb(frame)
    ch = convolve(c)
    cv_ = convolve(c, vertical=True)
    intensity = ch.mean(axis=-1, keepdims=True)
    out = intensity + VIS_GAIN * (_chroma(ch) + _chroma(cv_))
    return np.clip(out, 0, 255).astype(np.uint8)[..., ::-1].copy()
