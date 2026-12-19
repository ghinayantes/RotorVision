"""Dari peta tepi ke bentuk: threshold, kontur, uji segi empat."""
import cv2
import numpy as np

from . import config


def find_shapes(edges, thresh):
    """Threshold peta tepi, rapatkan celah, lalu cari kontur yang cukup besar.

    Kontur dicari dengan hierarki dua tingkat (RETR_CCOMP): kontur luar dan lubang di
    dalamnya. Lubang ikut diambil kalau kontur luarnya bukan segi empat, sehingga benda di
    dalam benda lain (misalnya kotak di tengah dua bidang warna) tetap ditemukan. Kalau kontur
    luarnya segi empat, lubangnya hanyalah sisi dalam garis tepi benda yang sama.

    Return: (gambar biner, daftar kontur)
    """
    _, binary = cv2.threshold(edges, thresh, 255, cv2.THRESH_BINARY)
    binary = cv2.dilate(binary, np.ones((3, 3), np.uint8), iterations=2)
    contours, hierarchy = cv2.findContours(binary, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    min_area = config.MIN_AREA_RATIO * edges.size
    keep = []
    for c, (_, _, _, parent) in zip(contours, hierarchy[0] if hierarchy is not None else []):
        if cv2.contourArea(c) <= min_area:
            continue
        if parent >= 0 and is_quad(contours[parent])[0]:
            continue
        keep.append(c)
    return binary, keep


def is_quad(contour):
    """Sederhanakan kontur jadi poligon. Return (apakah cembung 4 sudut, poligonnya)."""
    peri = cv2.arcLength(contour, True)
    approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
    return len(approx) == 4 and cv2.isContourConvex(approx), approx

