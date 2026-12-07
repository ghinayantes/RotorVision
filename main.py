"""RotorVision: webcam -> deteksi tepi -> kontur, ditampilkan sebagai halaman web lokal.

Jalankan dari folder ini:  python main.py
Lalu buka http://127.0.0.1:8000 (terbuka otomatis). Tekan Ctrl+C di terminal untuk berhenti.
"""
import threading
import webbrowser

from rotoredge.web.server import create_app

HOST, PORT = "127.0.0.1", 8000


def main():
    app = create_app()
    url = f"http://{HOST}:{PORT}"
    print(f"RotorVision berjalan di {url}  (Ctrl+C untuk berhenti)")
    threading.Timer(1.0, webbrowser.open, [url]).start()
    app.run(host=HOST, port=PORT, threaded=True, debug=False)


if __name__ == "__main__":
    main()
