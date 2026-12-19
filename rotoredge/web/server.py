"""Server web lokal: kamera diproses di thread latar, hasilnya dikirim ke browser.

Endpoint:
  GET  /                  halaman utama
  GET  /stream/<nama>     video MJPEG: utama | tepi | rotor | lurus
  GET  /api/state         statistik terakhir, daftar objek, metode, penjelasan
  POST /api/settings      {"method": ..., "threshold": ...}
  POST /api/snapshot      simpan gambar saat ini ke docs/snapshots/
"""
import threading
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, Response, jsonify, request, send_from_directory

from .. import config
from ..camera import Camera
from ..detectors import INFO, METHODS
from ..pipeline import process

STATIC = Path(__file__).parent / "static"
SNAPSHOTS = Path(__file__).resolve().parents[2] / "docs" / "snapshots"
STREAMS = ("utama", "tepi", "rotor", "lurus")


def _placeholder(text, w=640, h=360):
    img = np.zeros((h, w, 3), np.uint8)
    size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
    cv2.putText(img, text, ((w - size[0]) // 2, (h + size[1]) // 2),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (170, 170, 170), 2)
    return img


NO_QUAD = _placeholder("Belum ada segi empat")


class Engine:
    """Membaca kamera dan memproses frame terus-menerus di thread terpisah."""

    def __init__(self):
        self.lock = threading.Lock()
        self.method = next(iter(METHODS))
        self.threshold = config.DEFAULT_THRESH
        self.images = {}        # nama -> gambar BGR terakhir
        self.jpegs = {}         # nama -> bytes JPEG terakhir
        self.seq = 0
        self.stats = {"ms": 0.0, "fps": 0.0, "objects": []}
        self.error = None
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        try:
            cam = Camera()
        except RuntimeError as e:
            self.error = str(e)
            return
        last = time.perf_counter()
        fps = 0.0
        try:
            while self.running:
                frame = cam.read()
                if frame is None:
                    self.error = "Gagal membaca frame dari kamera."
                    break
                with self.lock:
                    method, thresh = self.method, self.threshold
                r = process(frame, method, thresh)
                images = {"utama": r.annotated, "tepi": r.edges, "rotor": r.rotor_view,
                          "lurus": r.rectified if r.rectified is not None else NO_QUAD}
                jpegs = {k: cv2.imencode(".jpg", v, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()
                         for k, v in images.items()}
                now = time.perf_counter()
                fps = 0.9 * fps + 0.1 * (1 / max(now - last, 1e-6))
                last = now
                with self.lock:
                    self.images, self.jpegs = images, jpegs
                    self.seq += 1
                    self.stats = {"ms": round(r.ms, 1), "fps": round(fps, 1), "objects": r.objects}
        finally:
            cam.release()

    def frames(self, name):
        """Generator MJPEG: kirim JPEG baru setiap kali frame berganti."""
        seen = -1
        while self.running:
            with self.lock:
                seq, jpg = self.seq, self.jpegs.get(name)
            if jpg is None or seq == seen:
                time.sleep(0.01)
                continue
            seen = seq
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"

    def snapshot(self):
        SNAPSHOTS.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        with self.lock:
            images, method = dict(self.images), self.method
        tag = method.lower().replace(" ", "_")
        paths = []
        for name, img in images.items():
            p = SNAPSHOTS / f"{stamp}_{tag}_{name}.png"
            cv2.imwrite(str(p), img)
            paths.append(f"docs/snapshots/{p.name}")
        return paths


def create_app():
    app = Flask(__name__, static_folder=None)
    engine = Engine()

    @app.get("/")
    def index():
        return send_from_directory(STATIC, "index.html")

    @app.get("/static/<path:name>")
    def static_file(name):
        return send_from_directory(STATIC, name)

    @app.get("/stream/<name>")
    def stream(name):
        if name not in STREAMS:
            return "stream tidak dikenal", 404
        return Response(engine.frames(name), mimetype="multipart/x-mixed-replace; boundary=frame")

    @app.get("/api/state")
    def state():
        with engine.lock:
            return jsonify({
                "method": engine.method,
                "threshold": engine.threshold,
                "methods": list(METHODS),
                "info": INFO,
                "error": engine.error,
                **engine.stats,
            })

    @app.post("/api/settings")
    def settings():
        data = request.get_json(silent=True) or {}
        with engine.lock:
            if data.get("method") in METHODS:
                engine.method = data["method"]
            if "threshold" in data:
                engine.threshold = max(0, min(255, int(data["threshold"])))
        return state()

    @app.post("/api/snapshot")
    def snapshot():
        return jsonify({"paths": engine.snapshot()})

    return app
