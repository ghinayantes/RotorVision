"""Koreksi perspektif segi empat dengan homografi (Direct Linear Transform).

Homografi H (matriks 3x3) memetakan titik bidang dalam koordinat homogen:
    [u, v, 1]^T  ~  H [x, y, 1]^T
Setiap pasangan titik (x, y) -> (u, v) memberi dua persamaan linear homogen dalam 9 entri H.
Empat pasangan memberi sistem A h = 0 dengan A berukuran 8x9. Solusi tak-nol h adalah vektor
singular kanan dari nilai singular terkecil A (ruang nol A), dicari dengan SVD.
Sebelum SVD, titik dinormalkan (pusat di titik berat, jarak rata-rata sqrt2) supaya A
berkondisi baik (normalisasi Hartley).
"""
import cv2
import numpy as np


def order_corners(pts):
    """4 titik sembarang urutan -> [kiri-atas, kanan-atas, kanan-bawah, kiri-bawah]."""
    p = np.asarray(pts, float).reshape(4, 2)
    s = p.sum(axis=1)            # x + y: kecil di kiri-atas, besar di kanan-bawah
    d = p[:, 1] - p[:, 0]        # y - x: kecil di kanan-atas, besar di kiri-bawah
    return np.array([p[s.argmin()], p[d.argmin()], p[s.argmax()], p[d.argmax()]])


def _normalizer(p):
    """Matriks T yang memindah titik berat ke asal dan membuat jarak rata-rata sqrt2."""
    c = p.mean(axis=0)
    scale = np.sqrt(2) / np.mean(np.linalg.norm(p - c, axis=1))
    return np.array([[scale, 0, -scale * c[0]],
                     [0, scale, -scale * c[1]],
                     [0, 0, 1]])


def _apply(T, p):
    q = np.c_[p, np.ones(len(p))] @ T.T
    return q[:, :2] / q[:, 2:]


def dlt(src, dst):
    """Homografi H dengan H [x y 1]^T ~ [u v 1]^T untuk tiap pasangan titik (minimal 4)."""
    src, dst = np.asarray(src, float), np.asarray(dst, float)
    Ts, Td = _normalizer(src), _normalizer(dst)
    a, b = _apply(Ts, src), _apply(Td, dst)
    rows = []
    for (x, y), (u, v) in zip(a, b):
        rows.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        rows.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, vt = np.linalg.svd(np.array(rows))
    Hn = vt[-1].reshape(3, 3)            # vektor singular dari nilai singular terkecil
    H = np.linalg.inv(Td) @ Hn @ Ts      # kembalikan ke koordinat piksel
    return H / H[2, 2]


def refine_corners(frame, quad, win=7):
    """Perhalus 4 sudut ke posisi sub-piksel dengan cv2.cornerSubPix pada citra grayscale.

    Kontur dari peta tepi yang didilasi berada beberapa piksel di luar benda; cornerSubPix
    menggeser tiap sudut ke titik tempat gradien kecerahan menyatu. Sudut yang bergeser lebih
    jauh dari jendela pencarian (misalnya di batas isoluminan, yang tidak punya gradien
    kecerahan) dikembalikan ke posisi semula.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    q = np.asarray(quad, np.float32).reshape(-1, 1, 2).copy()
    cv2.cornerSubPix(gray, q, (win, win), (-1, -1),
                     (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.01))
    q = q.reshape(-1, 2)
    p = np.asarray(quad, np.float32).reshape(-1, 2)
    moved = np.linalg.norm(q - p, axis=1) > win
    q[moved] = p[moved]
    return q


def rectify(frame, quad):
    """Luruskan segi empat di frame menjadi persegi panjang tegak.

    Ukuran hasil = sisi terpanjang pasangan sisi berhadapan. Return (gambar, H).
    """
    c = order_corners(quad)
    w = int(round(max(np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[3]))))
    h = int(round(max(np.linalg.norm(c[3] - c[0]), np.linalg.norm(c[2] - c[1]))))
    dst = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], float)
    H = dlt(c, dst)
    return cv2.warpPerspective(frame, H, (w, h)), H
