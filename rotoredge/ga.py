"""Rotor aljabar geometri 3D, disimpan sebagai quaternion [w, x, y, z].

Di G3, rotor R = cos(a) + B sin(a) dengan B bivektor satuan setara dengan quaternion
satuan (w = cos a, (x, y, z) = n sin a, n = sumbu tegak lurus bidang B).
Sandwich R v R~ memutar vektor v sejauh 2a mengelilingi n.

Konvensi sudut mengikuti paper Mishra dkk. (2008, eq. 9): R = cos(theta) + n sin(theta),
jadi theta = pi/4 memutar sejauh pi/2.
"""
import numpy as np


def rotor(axis, theta):
    """Rotor R = cos(theta) + n sin(theta), n = axis yang dinormalkan."""
    n = np.asarray(axis, float)
    n = n / np.linalg.norm(n)
    return np.concatenate([[np.cos(theta)], np.sin(theta) * n])


def reverse(R):
    """Reverse R~ (konjugat quaternion): membalik arah putaran."""
    return R * np.array([1.0, -1.0, -1.0, -1.0])


def qmul(p, q):
    """Perkalian geometri dua quaternion; p dan q boleh array (..., 4)."""
    pw, px, py, pz = np.moveaxis(p, -1, 0)
    qw, qx, qy, qz = np.moveaxis(q, -1, 0)
    return np.stack([
        pw * qw - px * qx - py * qy - pz * qz,
        pw * qx + px * qw + py * qz - pz * qy,
        pw * qy - px * qz + py * qw + pz * qx,
        pw * qz + px * qy - py * qx + pz * qw,
    ], axis=-1)


def sandwich(R, v):
    """R v R~ untuk vektor v berbentuk (..., 3). Return vektor hasil putaran (..., 3)."""
    v = np.asarray(v, float)
    vq = np.concatenate([np.zeros(v.shape[:-1] + (1,)), v], axis=-1)
    return qmul(qmul(R, vq), reverse(R))[..., 1:]
