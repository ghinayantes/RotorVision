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

## Eksperimen

Bandingkan semua metode pada gambar statis:

```
python experiments/make_test_images.py   # buat gambar uji (sekali)
python experiments/compare.py            # semua gambar di assets/
python experiments/compare.py foto.jpg   # gambar tertentu
```

Gambar uji:

| Gambar | Isi | Menguji |
|---|---|---|
| `isoluminant.png` | merah, hijau, abu-abu dengan kecerahan sama | batas yang hilang di grayscale |
| `isoluminant_noisy.png` | sama, ditambah noise | ketahanan terhadap noise |
| `paper.png` | kertas putih di atas meja cokelat | kasus normal |

`compare.py` mencatat per metode:

- **piksel_tepi**: jumlah piksel dengan kekuatan tepi ≥ threshold
- **ms**: median waktu deteksi
- **recall**: bagian batas asli yang ditemukan
- **presisi**: bagian tepi yang benar-benar berada di batas asli

Recall dan presisi memakai kunci jawaban di `assets/gt/` (toleransi 2 piksel), jadi
hanya muncul untuk gambar uji sintetis. Threshold diambil dari `DEFAULT_THRESH` di
`rotoredge/config.py`.

Hasil tersimpan di `docs/results.csv` dan `docs/compare_<nama>.png`.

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
experiments/
  make_test_images.py  pembuat gambar uji sintetis
  compare.py           pembanding metode (tabel + gambar)
assets/                gambar uji; gt/ berisi kunci jawaban batas
docs/                  hasil eksperimen untuk makalah
```

## Menambah metode baru

Buat `rotoredge/detectors/<nama>.py` berisi `detect(frame_bgr) -> peta tepi uint8`,
lalu daftarkan di `rotoredge/detectors/__init__.py`. Tombol `m` dan `compare.py` otomatis mengenalinya.
