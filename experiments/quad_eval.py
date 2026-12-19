"""Uji deteksi segi empat dan koreksi perspektif pada gambar uji yang posisi sudutnya diketahui.

Jalankan dari root repo:  python experiments/quad_eval.py

Kasus uji:
  paper.png              kertas putih di atas meja cokelat (sudut: PAPER_CORNERS)
  isoluminant.png        kotak abu-abu di tengah bidang merah dan hijau (sudut: SQUARE_CORNERS)
  isoluminant_noisy.png  sama, dengan noise

Untuk tiap gambar dan metode di rotoredge.detectors.METHODS dicatat:
  segi_empat      apakah segi empat ditemukan (threshold DEFAULT_THRESH)
  galat_sudut_px  rata-rata jarak 4 sudut segi empat terbesar ke sudut aslinya
  ukuran_lurus    ukuran gambar setelah diluruskan dengan homografi
  isi_persen      persen piksel hasil pelurusan yang berwarna isi benda (selisih < 40 per kanal)

Hasil: docs/results_quad.csv dan docs/rectified.png (kontur + hasil pelurusan, metode gabungan).
"""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

from make_test_images import PAPER_CORNERS, SQUARE_CORNERS  # noqa: E402
from rotoredge import config  # noqa: E402
from rotoredge.detectors import METHODS  # noqa: E402
from rotoredge.homography import order_corners  # noqa: E402
from rotoredge.pipeline import process  # noqa: E402

CASES = [  # gambar, sudut asli, warna isi (BGR)
    ("paper.png", PAPER_CORNERS, (235, 240, 240)),
    ("isoluminant.png", SQUARE_CORNERS, (60, 60, 60)),
    ("isoluminant_noisy.png", SQUARE_CORNERS, (60, 60, 60)),
]
SHOW = "Rotor + kecerahan"


def side_by_side(r):
    h = r.annotated.shape[0]
    rect = cv2.resize(r.rectified, (int(r.rectified.shape[1] * h / r.rectified.shape[0]), h))
    gap = np.full((h, 8, 3), 255, np.uint8)
    return np.hstack([r.annotated, gap, rect])


def main():
    rows, figs = [], []
    print(f"threshold {config.DEFAULT_THRESH}")
    print(f"  {'gambar':<23}{'metode':<20}{'segi_empat':>11}{'galat_sudut_px':>16}"
          f"{'ukuran_lurus':>14}{'isi_persen':>12}")
    for fname, corners, fill in CASES:
        img = cv2.imread(str(ROOT / "assets" / fname))
        if img is None:
            print("Jalankan dulu: python experiments/make_test_images.py")
            return
        gt = np.array(corners, float)
        for name in METHODS:
            r = process(img, name, config.DEFAULT_THRESH)
            if r.quad is None:
                row = [fname, name, "tidak", "-", "-", "-"]
            else:
                err = np.linalg.norm(order_corners(r.quad) - gt, axis=1).mean()
                h, w = r.rectified.shape[:2]
                inside = (np.abs(r.rectified.astype(int) - fill).max(axis=2) < 40).mean() * 100
                row = [fname, name, "ya", f"{err:.1f}", f"{w}x{h}", f"{inside:.1f}"]
                if name == SHOW and fname != "isoluminant_noisy.png":
                    figs.append(side_by_side(r))
            rows.append(row)
            print(f"  {row[0]:<23}{row[1]:<20}{row[2]:>11}{row[3]:>16}{row[4]:>14}{row[5]:>12}")

    with open(ROOT / "docs" / "results_quad.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["gambar", "metode", "segi_empat", "galat_sudut_px", "ukuran_lurus", "isi_persen"])
        writer.writerows(rows)
    if figs:
        width = max(f.shape[1] for f in figs)
        figs = [np.pad(f, ((0, 8), (0, width - f.shape[1]), (0, 0)), constant_values=255) for f in figs]
        cv2.imwrite(str(ROOT / "docs" / "rectified.png"), np.vstack(figs)[:-8])
        print("  -> docs/rectified.png")
    print("Tabel: docs/results_quad.csv")


if __name__ == "__main__":
    main()
