"""RotorVision: webcam -> deteksi tepi -> kontur -> garis putih + deteksi kertas.

Jalankan dari folder ini:  python main.py
Tombol: q/Esc = keluar, m = ganti metode, e = tampil/sembunyikan peta tepi,
        d = cetak info kontur dan simpan debug_edges.png / debug_frame.png.
"""
import time

import cv2
import numpy as np

from rotoredge import config
from rotoredge.camera import Camera
from rotoredge.detectors import METHODS
from rotoredge.shapes import find_shapes, is_quad

EDGE_WINDOW = "Peta tepi"


def draw_status(img, lines):
    """Tulis baris status di pojok kiri atas (kuning, dengan bayangan hitam)."""
    for i, text in enumerate(lines):
        pos = (12, 28 + i * 26)
        cv2.putText(img, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
        cv2.putText(img, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)


def dump_debug(binary, out):
    """Cetak luas & jumlah sudut 4 kontur terbesar, lalu simpan gambar debug."""
    cs, _ = cv2.findContours(binary, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for c in sorted(cs, key=cv2.contourArea, reverse=True)[:4]:
        hull = cv2.convexHull(c)
        n = len(cv2.approxPolyDP(hull, 0.03 * cv2.arcLength(hull, True), True))
        print(f"luas={cv2.contourArea(c) / binary.size:.1%}  titik={n}")
    print("---")
    cv2.imwrite("debug_edges.png", binary)
    cv2.imwrite("debug_frame.png", out)


def main():
    names = list(METHODS)
    method_idx = 0
    show_edges = True

    cam = Camera()
    cv2.namedWindow(config.WINDOW)
    cv2.createTrackbar("Threshold", config.WINDOW, config.DEFAULT_THRESH, 255, lambda v: None)

    try:
        while True:
            frame = cam.read()
            if frame is None:
                break

            h, w = frame.shape[:2]
            scale = max(w / config.PROC_W, 1.0)
            small = cv2.resize(frame, (int(w / scale), int(h / scale)))

            name = names[method_idx]
            thresh = cv2.getTrackbarPos("Threshold", config.WINDOW)

            t0 = time.perf_counter()
            edges = METHODS[name](small)
            binary, contours = find_shapes(edges, thresh)
            ms = (time.perf_counter() - t0) * 1000

            out = frame.copy()
            line_w = max(2, w // 400)
            quads = 0
            for c in contours:
                cv2.drawContours(out, [(c * scale).astype(np.int32)], -1, (255, 255, 255), line_w)
                quad, approx = is_quad(c)
                if quad:
                    quads += 1
                    approx_big = (approx * scale).astype(np.int32)
                    cv2.polylines(out, [approx_big], True, (0, 255, 0), line_w + 1)
                    x, y = approx_big[0][0]
                    cv2.putText(out, "4 sudut (kertas?)", (int(x), max(int(y) - 10, 30)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            draw_status(out, [
                f"Metode: {name}  (m = ganti)",
                f"Threshold: {thresh}",
                f"Kontur: {len(contours)} | Segi empat: {quads}",
                f"Proses: {ms:.1f} ms",
            ])

            cv2.imshow(config.WINDOW, out)
            if show_edges:
                cv2.imshow(EDGE_WINDOW, binary)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
            if key == ord("m"):
                method_idx = (method_idx + 1) % len(names)
            if key == ord("e"):
                show_edges = not show_edges
                if not show_edges:
                    cv2.destroyWindow(EDGE_WINDOW)
            if key == ord("d"):
                dump_debug(binary, out)
            if cv2.getWindowProperty(config.WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
