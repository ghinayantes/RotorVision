"""Bandingkan semua detektor di rotoredge.detectors.METHODS pada gambar statis.

Jalankan dari root repo:
    python experiments/make_test_images.py   # sekali, untuk membuat gambar uji
    python experiments/compare.py            # semua assets/*.png
    python experiments/compare.py foto.jpg   # gambar tertentu

Untuk tiap gambar dan metode dicatat:
  piksel_tepi  jumlah piksel dengan kekuatan tepi >= threshold
  maks         kekuatan tepi terbesar (0-255)
  ms           median waktu deteksi dari beberapa kali ulang
  recall       bagian batas ground truth yang tertangkap (toleransi 2 piksel)
  presisi      bagian piksel tepi yang memang dekat batas (toleransi 2 piksel)
recall/presisi hanya ada kalau assets/gt/<nama>.png tersedia.

Hasil: tabel di terminal, docs/results.csv, dan docs/compare_<nama>.png
(gambar asli + peta tepi tiap metode berdampingan).
"""
import csv
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rotoredge import config  # noqa: E402
from rotoredge.detectors import METHODS  # noqa: E402

ASSETS = ROOT / "assets"
DOCS = ROOT / "docs"
THRESH = config.DEFAULT_THRESH
REPEATS = 20
TOL = np.ones((5, 5), np.uint8)  # toleransi 2 piksel


def timed(detect, img):
    detect(img)  # pemanasan
    times = []
    for _ in range(REPEATS):
        t0 = time.perf_counter()
        edges = detect(img)
        times.append((time.perf_counter() - t0) * 1000)
    return edges, float(np.median(times))


def score(binary, gt):
    if gt is None:
        return None, None
    gt = gt > 0
    recall = (gt & (cv2.dilate(binary, TOL) > 0)).sum() / max(gt.sum(), 1)
    near = cv2.dilate(gt.astype(np.uint8), TOL) > 0
    precision = (near & (binary > 0)).sum() / max((binary > 0).sum(), 1)
    return recall, precision


def label(img, text):
    out = img.copy()
    cv2.putText(out, text, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4)
    cv2.putText(out, text, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    return out


def fmt(x):
    return "-" if x is None else f"{x:.2f}"


def run(path, writer):
    img = cv2.imread(str(path))
    if img is None:
        print(f"Lewati {path}: tidak bisa dibaca")
        return
    gt_path = ASSETS / "gt" / path.name
    gt = cv2.imread(str(gt_path), cv2.IMREAD_GRAYSCALE) if gt_path.exists() else None

    print(f"\n{path.name}  ({img.shape[1]}x{img.shape[0]}, threshold {THRESH})")
    print(f"  {'metode':<18}{'piksel_tepi':>12}{'maks':>6}{'ms':>8}{'recall':>8}{'presisi':>9}")
    panels = [label(img, "Asli")]
    for name, detect in METHODS.items():
        edges, ms = timed(detect, img)
        binary = np.where(edges >= THRESH, 255, 0).astype(np.uint8)
        n = int((binary > 0).sum())
        recall, precision = score(binary, gt)
        print(f"  {name:<18}{n:>12}{int(edges.max()):>6}{ms:>8.2f}{fmt(recall):>8}{fmt(precision):>9}")
        writer.writerow([path.name, name, THRESH, n, int(edges.max()), f"{ms:.2f}",
                         fmt(recall), fmt(precision)])
        panels.append(label(cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR), name))

    out = DOCS / f"compare_{path.stem}.png"
    cv2.imwrite(str(out), np.hstack(panels))
    print(f"  -> {out.relative_to(ROOT)}")


def main():
    paths = [Path(p) for p in sys.argv[1:]] or sorted(ASSETS.glob("*.png"))
    if not paths:
        print("Tidak ada gambar. Jalankan dulu: python experiments/make_test_images.py")
        return
    DOCS.mkdir(exist_ok=True)
    with open(DOCS / "results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["gambar", "metode", "threshold", "piksel_tepi", "maks", "ms",
                         "recall", "presisi"])
        for p in paths:
            run(p, writer)
    print(f"\nTabel: {(DOCS / 'results.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
