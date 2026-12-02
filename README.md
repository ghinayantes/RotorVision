# RotorVision

Demo deteksi tepi citra berwarna dari webcam untuk makalah Aljabar Linier dan Geometri
(topik: aljabar geometri dan rotor, penerapan pada deteksi tepi citra berwarna).

Webcam ditampilkan sebagai mirror. Program menggambar garis putih di sekeliling objek
dan menandai bentuk segi empat (misalnya kertas).

## Instalasi

```
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Menjalankan

```
python main.py
```

| Tombol | Fungsi |
|---|---|
| `q` / `Esc` | keluar |
| `m` | ganti metode deteksi tepi |
| `e` | tampil/sembunyikan jendela peta tepi |
| `d` | cetak info kontur ke terminal, simpan `debug_edges.png` & `debug_frame.png` |

Slider **Threshold** di jendela utama mengatur sensitivitas tepi.
Di Mac, beri izin kamera untuk Terminal/IDE di System Settings > Privacy & Security > Camera.

## Struktur

```
main.py                titik masuk
rotoredge/
  config.py            konstanta (resolusi, ambang luas kontur)
  camera.py            webcam
  shapes.py            threshold, kontur, deteksi segi empat
  detectors/           satu file per metode deteksi tepi
    sobel_gray.py      baseline: Sobel pada grayscale
    sobel_channel.py   pembanding: Sobel per kanal B, G, R
    rotor.py           metode rotor (belum diimplementasi)
  ui/                  panel status, pipeline, pixel inspector (menyusul)
experiments/           skrip uji pada gambar statis dan benchmark (menyusul)
assets/                gambar uji
docs/                  gambar untuk makalah
```

## Menambah metode baru

Buat `rotoredge/detectors/<nama>.py` berisi `detect(frame_bgr) -> peta tepi uint8`,
lalu daftarkan di `rotoredge/detectors/__init__.py`. Tombol `m` otomatis mengenalinya.
