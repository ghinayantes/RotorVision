"""Uji detektor rotor terhadap rumus dan klaim di paper Mishra dkk. (2008, 2015).

Jalankan dari root repo:  python -m pytest
"""
import cv2
import numpy as np
import pytest

from rotoredge import ga
from rotoredge.detectors import rotor

GRAY_AXIS = np.ones(3) / np.sqrt(3)


def test_rotor_keeps_gray_axis_and_rotates_perpendicular_by_90_degrees():
    R = ga.rotor(GRAY_AXIS, np.pi / 4)
    gray = np.array([2.0, 2.0, 2.0])
    np.testing.assert_allclose(ga.sandwich(R, gray), gray, atol=1e-12)

    perp = np.array([1.0, -1.0, 0.0])
    out = ga.sandwich(R, perp)
    assert np.dot(out, perp) == pytest.approx(0, abs=1e-12)
    assert np.linalg.norm(out) == pytest.approx(np.linalg.norm(perp))


@pytest.mark.parametrize("c", [(200, 0, 0), (0, 102, 0), (10, 200, 90), (255, 255, 255)])
def test_sandwich_matches_paper_eq3(c):
    """Eq. 3 (2008): R C R~ = 1/3 mu (r+g+b) +- 1/sqrt3 [(b-g), (r-b), (g-r)]."""
    r, g, b = c
    R = ga.rotor(GRAY_AXIS, np.pi / 4)
    lum = (r + g + b) / 3 * np.ones(3)
    chroma = np.array([b - g, r - b, g - r]) / np.sqrt(3)
    out = ga.sandwich(R, np.array(c, float))
    assert np.allclose(out, lum + chroma) or np.allclose(out, lum - chroma)


def test_two_opposite_rotations_sum_to_intensity_eq5():
    """Eq. 5 (2008): R C R~ + R~ C R = 2/3 mu (r+g+b)."""
    c = np.array([30.0, 140.0, 220.0])
    R = ga.rotor(GRAY_AXIS, np.pi / 4)
    total = ga.sandwich(R, c) + ga.sandwich(ga.reverse(R), c)
    np.testing.assert_allclose(total, 2 / 3 * c.sum() * np.ones(3), atol=1e-9)


def image(left_bgr, right_bgr, h=40, w=40):
    img = np.zeros((h, w, 3), np.uint8)
    img[:, : w // 2] = left_bgr
    img[:, w // 2:] = right_bgr
    return img


def test_homogeneous_region_gives_no_edge():
    assert rotor.detect(image((50, 120, 200), (50, 120, 200))).max() == 0


def test_isoluminant_red_green_boundary_is_detected():
    edges = rotor.detect(image((0, 0, 200), (0, 102, 0)))
    assert edges[:, 19:21].min() > 100
    assert edges[:, :15].max() == 0


def test_black_white_boundary_is_not_detected():
    """Paper 2008, Sec. 7.1: batas hitam-putih tetap abu-abu (rotor hanya melihat kroma)."""
    assert rotor.detect(image((0, 0, 0), (255, 255, 255))).max() == 0


def test_visualize_is_gray_in_homogeneous_region():
    vis = rotor.visualize(image((50, 120, 200), (50, 120, 200)))
    assert vis.shape == (40, 40, 3)
    assert np.ptp(vis[10, 10].astype(int)) <= 1


def test_fast_convolution_equals_per_pixel_sandwich():
    rng = np.random.default_rng(1)
    c = rng.uniform(0, 255, (12, 12, 3)).astype(np.float32)
    up = cv2.filter2D(c, -1, rotor.UPPER, borderType=cv2.BORDER_REPLICATE)
    low = cv2.filter2D(c, -1, rotor.LOWER, borderType=cv2.BORDER_REPLICATE)
    slow = rotor.S2 * (ga.sandwich(rotor.R, up) + ga.sandwich(rotor.R_REV, low))
    np.testing.assert_allclose(rotor.convolve(c), slow, rtol=1e-4, atol=1e-3)
