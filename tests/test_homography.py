"""Uji homografi (DLT + SVD), pelurusan segi empat, dan detektor gabungan.

Jalankan dari root repo:  python -m pytest
"""
from pathlib import Path

import cv2
import numpy as np

from rotoredge.detectors import rotor_gray
from rotoredge.homography import dlt, order_corners, rectify
from rotoredge.pipeline import process

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SRC = np.array([[180, 70], [470, 50], [500, 300], [150, 310]], float)
DST = np.array([[0, 0], [319, 0], [319, 239], [0, 239]], float)


def test_dlt_matches_opencv():
    H = dlt(SRC, DST)
    ref = cv2.getPerspectiveTransform(SRC.astype(np.float32), DST.astype(np.float32))
    np.testing.assert_allclose(H, ref / ref[2, 2], rtol=1e-6, atol=1e-8)


def test_dlt_maps_each_corner_exactly():
    H = dlt(SRC, DST)
    p = np.c_[SRC, np.ones(4)] @ H.T
    np.testing.assert_allclose(p[:, :2] / p[:, 2:], DST, atol=1e-6)


def test_order_corners_any_input_order():
    shuffled = SRC[[2, 0, 3, 1]]
    np.testing.assert_array_equal(order_corners(shuffled), SRC)


def test_rectify_ground_truth_paper_is_white():
    img = cv2.imread(str(ASSETS / "paper.png"))
    out, _ = rectify(img, SRC)
    inner = out[5:-5, 5:-5].astype(int)
    assert (np.abs(inner - [235, 240, 240]).max(axis=2) < 40).mean() > 0.99


def image(left_bgr, right_bgr, h=40, w=40):
    img = np.zeros((h, w, 3), np.uint8)
    img[:, : w // 2] = left_bgr
    img[:, w // 2:] = right_bgr
    return img


def test_combined_detector_sees_color_and_intensity_edges():
    assert rotor_gray.detect(image((0, 0, 200), (0, 102, 0))).max() > 100   # isoluminan
    assert rotor_gray.detect(image((0, 0, 0), (255, 255, 255))).max() > 100  # hitam-putih


def test_paper_quad_found_by_combined_but_not_by_rotor():
    img = cv2.imread(str(ASSETS / "paper.png"))
    assert process(img, "Rotor", 60).quad is None
    r = process(img, "Rotor + kecerahan", 60)
    assert r.quad is not None and r.rectified is not None


def test_gray_square_inside_isoluminant_regions_is_a_quad():
    img = cv2.imread(str(ASSETS / "isoluminant.png"))
    r = process(img, "Rotor", 60)
    assert r.quad is not None
    assert any(o["segi_empat"] for o in r.objects)
