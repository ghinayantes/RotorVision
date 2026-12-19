"""Ukur waktu proses per frame 1280×720 untuk tiap metode (Tabel IV makalah).

Jalankan dari root repo:  python experiments/timing.py

Frame uji: assets/paper.png diperbesar ke 1280×720, sehingga segi empat ditemukan dan tahap
penghalusan sudut + pelurusan ikut terukur. Tiap metode dijalankan sekali untuk pemanasan,
lalu 100 kali. Dicatat median dua angka:
  deteksi_ms  deteksi tepi + kontur (Result.ms dari pipeline.process)
  total_ms    seluruh process(): perkecil, deteksi, kontur, gambar anotasi, penghalusan sudut,
              dan pelurusan
"""
import statistics
import sys
import time
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rotoredge import config  # noqa: E402
from rotoredge.detectors import METHODS  # noqa: E402
from rotoredge.pipeline import process  # noqa: E402

RUNS = 100


def main():
    frame = cv2.resize(cv2.imread(str(ROOT / "assets" / "paper.png")), (1280, 720))
    print(f"frame 1280x720, median {RUNS} run, threshold {config.DEFAULT_THRESH}")
    print(f"{'metode':<20}{'deteksi_ms':>12}{'total_ms':>10}")
    for name in METHODS:
        process(frame, name, config.DEFAULT_THRESH)
        det, tot = [], []
        for _ in range(RUNS):
            t0 = time.perf_counter()
            res = process(frame, name, config.DEFAULT_THRESH)
            tot.append((time.perf_counter() - t0) * 1000)
            det.append(res.ms)
        print(f"{name:<20}{statistics.median(det):>12.1f}{statistics.median(tot):>10.1f}")


if __name__ == "__main__":
    main()
