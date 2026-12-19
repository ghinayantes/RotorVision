"""Buat gambar uji sintetis di assets/ beserta ground truth batasnya di assets/gt/.

Jalankan dari root repo:  python experiments/make_test_images.py

Gambar yang dibuat:
  isoluminant.png        merah | hijau | abu-abu, kecerahan (luma OpenCV) sama, ~60
  isoluminant_noisy.png  sama, ditambah noise Gaussian (sigma 12, seed tetap)
  paper.png              "kertas" putih miring di atas meja cokelat (kasus normal)

Ground truth (gt/<nama>.png): 255 di piksel batas antar-wilayah, 0 di tempat lain.
"""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
W, H = 640, 360

# BGR. Luma OpenCV: Y = 0.299 R + 0.587 G + 0.114 B
RED = (0, 0, 200)      # Y = 59.8
GREEN = (0, 102, 0)    # Y = 59.9
GRAY = (60, 60, 60)    # Y = 60
SQUARE_CORNERS = [[W // 2 - 90, H // 2 - 70], [W // 2 + 90, H // 2 - 70],
                  [W // 2 + 90, H // 2 + 70], [W // 2 - 90, H // 2 + 70]]  # kotak abu-abu
PAPER_CORNERS = [[180, 70], [470, 50], [500, 300], [150, 310]]  # kiri-atas, kanan-atas, kanan-bawah, kiri-bawah


def boundaries(labels):
    """Piksel yang tetangga kanan atau bawahnya berlabel lain -> 255."""
    gt = np.zeros(labels.shape, np.uint8)
    gt[:, :-1][labels[:, :-1] != labels[:, 1:]] = 255
    gt[:-1, :][labels[:-1, :] != labels[1:, :]] = 255
    return gt


def isoluminant():
    labels = np.zeros((H, W), np.int32)
    labels[:, W // 2:] = 1
    cv2.rectangle(labels, tuple(SQUARE_CORNERS[0]), tuple(SQUARE_CORNERS[2]), 2, -1)
    img = np.zeros((H, W, 3), np.uint8)
    for k, color in enumerate((RED, GREEN, GRAY)):
        img[labels == k] = color
    return img, labels


def add_noise(img, sigma=12, seed=0):
    rng = np.random.default_rng(seed)
    noisy = img.astype(np.float32) + rng.normal(0, sigma, img.shape)
    return np.clip(noisy, 0, 255).astype(np.uint8)


def paper():
    labels = np.zeros((H, W), np.int32)
    corners = np.array(PAPER_CORNERS, np.int32)
    cv2.fillPoly(labels, [corners], 1)
    img = np.zeros((H, W, 3), np.uint8)
    img[labels == 0] = (40, 80, 120)    # meja cokelat
    img[labels == 1] = (235, 240, 240)  # kertas putih
    return img, labels


def main():
    (ASSETS / "gt").mkdir(parents=True, exist_ok=True)
    iso, iso_labels = isoluminant()
    pap, pap_labels = paper()
    images = {
        "isoluminant": (iso, iso_labels),
        "isoluminant_noisy": (add_noise(iso), iso_labels),
        "paper": (pap, pap_labels),
    }
    for name, (img, labels) in images.items():
        cv2.imwrite(str(ASSETS / f"{name}.png"), img)
        cv2.imwrite(str(ASSETS / "gt" / f"{name}.png"), boundaries(labels))
        print(f"assets/{name}.png")

    gray = cv2.cvtColor(iso, cv2.COLOR_BGR2GRAY)
    print("Nilai grayscale merah/hijau/abu:", gray[10, 10], gray[10, W - 10], gray[H // 2, W // 2])


if __name__ == "__main__":
    main()
