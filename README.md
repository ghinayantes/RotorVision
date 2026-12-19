# RotorVision

Demo deteksi tepi citra berwarna dari webcam untuk makalah Aljabar Linier dan Geometri
(topik: aljabar geometri dan rotor, penerapan pada deteksi tepi citra berwarna).

Program berjalan sebagai halaman web lokal. Webcam ditampilkan sebagai mirror dengan garis
putih di sekeliling objek dan garis hijau pada bentuk segi empat (misalnya kertas). Segi empat
terbesar juga diluruskan dengan homografi, seperti aplikasi pemindai dokumen.
Sidebar menjelaskan metode yang dipakai, rujukannya, dan objek yang terdeteksi.

Empat metode dibandingkan:

| Metode | Peran | Yang dilihat |
|---|---|---|
| Sobel grayscale | baseline | perubahan kecerahan saja |
| Sobel per-kanal | pembanding | perubahan di kanal R, G, B secara terpisah |
| Rotor | metode utama | perubahan warna, dengan warna sebagai satu vektor 3D |
| Rotor + kecerahan | gabungan | nilai terbesar dari rotor dan Sobel grayscale: perubahan warna dan kecerahan |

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

Browser terbuka otomatis di http://127.0.0.1:8000. Tekan `Ctrl+C` di terminal untuk berhenti.
Di Mac, beri izin kamera untuk Terminal/IDE di System Settings > Privacy & Security > Camera.

Halaman berisi:

- **Kamera**: garis batas objek dan nomor objek.
- **Peta tepi**: piksel yang kekuatan tepinya di atas batas, dari metode yang dipilih.
- **Hasil rotor**: keluaran konvolusi rotor; warna seragam jadi abu-abu, batas antarwarna
  tetap berwarna (seperti Fig. 4 Mishra dkk. 2008).
- **Segi empat diluruskan**: segi empat hijau terbesar dipetakan ke persegi panjang tegak.
- **Sidebar**:
  - pilihan metode beserta prinsip kerja, informasi yang digunakan, keterbatasan, dan rujukan;
  - slider batas kekuatan tepi (threshold);
  - ringkasan hasil deteksi, daftar objek, waktu proses, dan gambar per detik;
  - tombol simpan gambar ke `docs/snapshots/`.

## Metode rotor

Dasar metodenya adalah Bayro-Corrochano & Flores (2002). Implementasi mengikuti rumus di
Mishra dkk. (EUSIPCO 2008, Sec. 7.1) dan Mishra dkk. (Electronics 2015, Sec. 4):

1. Tiap piksel adalah vektor warna c = (r, g, b).
2. Rotor R = cos(π/4) + n sin(π/4), dengan n = (1,1,1)/√3 (sumbu abu-abu).
   R c R̃ memutar komponen kroma sejauh +90°, R̃ c R sejauh −90°.
3. Mask 3×3: baris atas diputar dengan R, baris bawah dengan R̃, baris tengah nol,
   skala 1/6. Mask vertikal didapat dengan menukar baris dan kolom.
4. Warna seragam saling menghapus dan jatuh di sumbu abu-abu. Batas warna menyisakan kroma.

Paper tidak memberi rumus kekuatan tepi. Program ini memakai panjang komponen kroma hasil
konvolusi (dikali 2), digabung arah horizontal dan vertikal. Sesuai paper, batas yang
hanya berbeda kecerahan (misalnya hitam-putih) tidak terdeteksi.

## Deteksi segi empat dan koreksi perspektif

1. Peta tepi diberi threshold dan didilasi, lalu kontur dicari dengan hierarki dua tingkat
   (`RETR_CCOMP`). Lubang di dalam kontur ikut diambil kalau kontur luarnya bukan segi empat,
   sehingga benda di dalam benda lain tetap ditemukan.
2. Kontur disederhanakan dengan Douglas-Peucker. Poligon cembung bersudut empat = segi empat.
3. Sudut segi empat terbesar diperhalus dengan `cv2.cornerSubPix` (kontur dari peta tepi yang
   didilasi berada beberapa piksel di luar benda).
4. Homografi H (3×3) dari empat sudut ke persegi panjang dihitung dengan DLT: tiap pasangan
   titik memberi dua persamaan linear homogen, sistem `A h = 0` (8×9) diselesaikan dengan SVD
   (vektor singular dari nilai singular terkecil), dengan normalisasi Hartley. Hasilnya sama
   dengan `cv2.getPerspectiveTransform`. Lihat `rotoredge/homography.py`.

## Uji

Uji rumus (eq. 3, 5 paper 2008), perilaku detektor, homografi, dan deteksi segi empat:

```
python -m pytest
```

## Eksperimen

Bandingkan semua metode pada gambar statis:

```
python experiments/make_test_images.py   # buat gambar uji (sekali)
python experiments/compare.py            # semua gambar di assets/
python experiments/compare.py foto.jpg   # gambar tertentu
python experiments/quad_eval.py          # akurasi sudut segi empat + pelurusan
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

`quad_eval.py` mengukur, untuk kertas di `paper.png` dan kotak abu-abu di gambar isoluminan,
apakah segi empat ditemukan, rata-rata galat keempat sudut (piksel), dan persen isi benda pada
hasil pelurusan. Hasil: `docs/results_quad.csv` dan `docs/rectified.png`.

Hasil saat ini (threshold 60):

| Gambar | Sobel grayscale | Sobel per-kanal | Rotor | Rotor + kecerahan |
|---|---|---|---|---|
| `isoluminant.png` | recall 0.00 | recall 1.00 | recall 1.00 | recall 1.00 |
| `isoluminant_noisy.png` | recall 0.00 | recall 1.00, presisi 0.99 | recall 1.00, presisi 1.00 | recall 1.00, presisi 1.00 |
| `paper.png` | recall 1.00 | recall 1.00 | recall 0.00 (kekuatan maks 55) | recall 1.00 |
| galat sudut kertas | 0.6 px | 0.6 px | tidak ditemukan | 0.6 px |
| galat sudut kotak abu-abu | tidak ditemukan | 5.0 px | 3.6 px | 3.6 px |
| waktu per gambar | ~0.3 ms | ~1 ms | ~10 ms | ~11 ms |

Rotor gagal di `paper.png` karena batas kertas putih dan meja cokelat lebih banyak berbeda
kecerahan daripada warna. Metode gabungan menutup celah itu.

## Struktur

```
main.py                titik masuk (server web)
rotoredge/
  config.py            konstanta (resolusi, ambang luas kontur)
  camera.py            webcam
  shapes.py            threshold, kontur, uji segi empat
  homography.py        homografi DLT + SVD, penghalusan sudut, pelurusan segi empat
  ga.py                rotor aljabar geometri (quaternion)
  pipeline.py          frame -> tepi -> kontur -> gambar beranotasi + daftar objek
  detectors/           satu file per metode deteksi tepi
    sobel_gray.py      baseline: Sobel pada grayscale
    sobel_channel.py   pembanding: Sobel per kanal B, G, R
    rotor.py           metode utama: konvolusi rotor (Mishra dkk.)
    rotor_gray.py      gabungan: maksimum rotor dan Sobel grayscale
  web/                 server Flask + halaman HTML/CSS/JS (tema gelap, gaya kaca)
tests/                 uji rotor terhadap rumus paper, homografi, dan segi empat
experiments/
  make_test_images.py  pembuat gambar uji sintetis
  compare.py           pembanding metode (tabel + gambar)
  quad_eval.py         akurasi sudut segi empat dan hasil pelurusan
assets/                gambar uji; gt/ berisi kunci jawaban batas
docs/                  hasil eksperimen untuk makalah
```

## Menambah metode baru

Buat `rotoredge/detectors/<nama>.py` berisi:

- `detect(frame_bgr) -> peta tepi uint8`
- `INFO`: penjelasan untuk sidebar dengan kunci `ringkas` (prinsip kerja), `melihat`
  (informasi yang digunakan), `kelemahan` (keterbatasan), dan `sumber` (daftar rujukan)

Lalu daftarkan di `rotoredge/detectors/__init__.py`. Halaman web dan `compare.py` otomatis
mengenalinya.

## Rujukan

- Bayro-Corrochano, E., & Flores, S. (2002). Color Edge Detection Using Rotors. Dalam
  L. Dorst, C. Doran, & J. Lasenby (Ed.), *Applications of Geometric Algebra in Computer
  Science and Engineering* (hlm. 333–339). Birkhäuser.
- Mishra, B., Wilson, P., & Al-Hashimi, B. M. (2008). Advancement in Color Image Processing
  Using Geometric Algebra. *Prosiding EUSIPCO 2008*.
- Mishra, B., Wilson, P., & Wilcock, R. (2015). A Geometric Algebra Co-Processor for Color
  Edge Detection. *Electronics, 4*(1), 94–117.
- Koschan, A., & Abidi, M. (2005). Detection and Classification of Edges in Color Images.
  *IEEE Signal Processing Magazine, 22*(1).
- Sobel, I., & Feldman, G. (1968). A 3×3 Isotropic Gradient Operator for Image Processing.
- Hartley, R., & Zisserman, A. (2004). *Multiple View Geometry in Computer Vision* (2nd ed.).
  Cambridge University Press. (homografi, DLT ternormalisasi)
