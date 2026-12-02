"""Dari peta tepi ke bentuk: threshold, kontur, deteksi segi empat."""
import cv2
import numpy as np

from . import config


def find_shapes(edges, thresh):
    """Threshold peta tepi, rapatkan celah, lalu cari kontur luar yang cukup besar.

    Return: (gambar biner, daftar kontur)
    """
    _, binary = cv2.threshold(edges, thresh, 255, cv2.THRESH_BINARY)
    binary = cv2.dilate(binary, np.ones((3, 3), np.uint8), iterations=2)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = config.MIN_AREA_RATIO * edges.size
    return binary, [c for c in contours if cv2.contourArea(c) > min_area]


def is_quad(contour):
    """Sederhanakan kontur jadi poligon. Return (apakah cembung 4 sudut, poligonnya)."""
    peri = cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
    return len(approx) == 4 and cv2.isContourConvex(approx), approx


def find_quads(binary):
    """Cari segi empat terbesar di peta biner. Return poligon 4 titik, atau None."""
    contours, _ = cv2.findContours(binary, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    min_area = config.MIN_AREA_RATIO * binary.size
    max_area = 0.9 * binary.size
    best, best_area = None, 0
    for c in contours:
        area = cv2.contourArea(c)
        if not (min_area < area < max_area):
            continue
        hull = cv2.convexHull(c)
        approx = cv2.approxPolyDP(hull, 0.03 * cv2.arcLength(hull, True), True)
        if len(approx) == 4 and area > best_area:
            best, best_area = approx, area
    return best
