"""Satu langkah pemrosesan: frame -> peta tepi -> kontur -> gambar beranotasi + daftar objek."""
import time
from dataclasses import dataclass, field

import cv2
import numpy as np

from . import config
from .detectors import METHODS
from .detectors import rotor
from .shapes import find_shapes, is_quad

WHITE = (255, 255, 255)
GREEN = (80, 220, 120)


@dataclass
class Result:
    annotated: np.ndarray       # frame asli + garis putih + segi empat hijau
    edges: np.ndarray           # peta tepi biner (resolusi proses)
    rotor_view: np.ndarray      # keluaran konvolusi rotor berwarna (resolusi proses)
    ms: float                   # waktu deteksi tepi + kontur
    objects: list = field(default_factory=list)


def process(frame, method, thresh):
    h, w = frame.shape[:2]
    scale = max(w / config.PROC_W, 1.0)
    small = cv2.resize(frame, (int(w / scale), int(h / scale)))

    t0 = time.perf_counter()
    edge_map = METHODS[method](small)
    binary, contours = find_shapes(edge_map, thresh)
    ms = (time.perf_counter() - t0) * 1000

    out = frame.copy()
    line_w = max(2, w // 400)
    objects = []
    for c in sorted(contours, key=cv2.contourArea, reverse=True):
        big = (c * scale).astype(np.int32)
        cv2.drawContours(out, [big], -1, WHITE, line_w)
        quad, approx = is_quad(c)
        if quad:
            cv2.polylines(out, [(approx * scale).astype(np.int32)], True, GREEN, line_w + 1)
        x, y, bw, bh = cv2.boundingRect(big)
        n = len(objects) + 1
        cv2.putText(out, str(n), (x + 6, y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 5)
        cv2.putText(out, str(n), (x + 6, y + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                    GREEN if quad else WHITE, 2)
        objects.append({
            "no": n,
            "segi_empat": bool(quad),
            "sudut": int(len(approx)),
            "luas_persen": round(100 * cv2.contourArea(c) / edge_map.size, 1),
            "posisi": _position(x + bw / 2, y + bh / 2, w, h),
        })

    return Result(out, binary, rotor.visualize(small), ms, objects)


def _position(cx, cy, w, h):
    col = ["kiri", "tengah", "kanan"][min(int(3 * cx / w), 2)]
    row = ["atas", "tengah", "bawah"][min(int(3 * cy / h), 2)]
    return "tengah" if row == col == "tengah" else f"{row} {col}"
