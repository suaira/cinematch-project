# 🎬 CineMatch

Sistem rekomendasi film sederhana berbasis aljabar matriks.
Proyek akhir mata kuliah Aljabar Matriks, Teknologi Informasi, Politeknik Caltex Riau (Alternatif Proyek 1).

**Disusun oleh:** Rafif Ihsan (NIM 2555301162) dan Zulfika Madinatul Ilmi (NIM 2555301210), kelas 2 TI A

## Cara menjalankan

Butuh Python 3.10 atau lebih baru.

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Aplikasi terbuka di `http://localhost:8501`. Jika diminta email, tekan Enter.

Menjalankan pengujian (harus muncul 19 baris COCOK):

```
python uji_matriks.py
```

## Cara memakai

1. Di tab **Cari film**, beri bintang minimal 3 film yang pernah ditonton, atau pilih pengguna contoh.
2. Tiga rekomendasi teratas langsung muncul.
3. Buka tab **Cara menghitung** untuk melihat asal setiap angka.

## Data

| Data | Ukuran | Rating | Kegunaan |
|---|---|---|---|
| Utama | 305 × 4.871 | 50.418 (3,4% terisi) | Dipakai aplikasi |
| Kecil | 8 × 10 | 55 (68,8% terisi) | Validasi hitungan manual |

Data utama adalah setengah dari MovieLens Latest Small: setengah pengguna dipilih acak
(seed 38, dipilih karena jumlah ratingnya tepat setengah), lalu setengah film yang paling
banyak mereka nilai. Skala rating 0,5 sampai 5. Sel kosong berarti belum dirating, bukan 0.
Pilihan datanya ada di tab **Data**.

Pada data utama ada dua batas supaya prediksi tidak berasal dari terlalu sedikit data:
pengguna dibandingkan hanya jika punya minimal 3 film yang sama, dan film direkomendasikan
hanya jika punya minimal 5 penilai dari pengguna tersebut.

## Cara kerja

Skor setiap film yang belum dirating pengguna:

**Skor = w₁x₁ + w₂x₂ + w₃x₃**

| Kriteria | Arti | Bobot bawaan |
|---|---|---|
| x₁ | Prediksi rating dari pengguna lain, dibobot cosine similarity | 0,5 |
| x₂ | Kesesuaian genre: rata-rata rating pengguna pada genre film itu (genre yang belum pernah dirating = 2,5) | 0,3 |
| x₃ | Popularitas: 5 × jumlah penilai / jumlah penilai terbanyak | 0,2 |

Bobot dicari dengan menyelesaikan SPL A·w = b memakai eliminasi Gauss-Jordan.

## Penerapan materi

| Materi | Peran | Letak |
|---|---|---|
| Dasar matriks | Fitur utama | `algorithms/matrix.py` |
| Determinan | Fitur utama: mengecek apakah bobot punya solusi tunggal | `algorithms/matrix.py` |
| OBE dan SPL | Fitur utama: mencari bobot | `algorithms/gauss_jordan.py` |
| Ruang vektor | Fitur utama: kemiripan pengguna | `algorithms/similarity.py` |
| Transformasi linier | Fitur utama: skor akhir F·w | `algorithms/recommendation.py` |
| Nilai dan vektor eigen | Eksplorasi, tidak memengaruhi rekomendasi | `algorithms/eigen.py` |

Semua algoritma di folder `algorithms` ditulis manual tanpa `numpy.linalg`.

## Struktur folder

```
cinematch/
├── data/
│   ├── matriks_rating.csv   data utama: 305 pengguna × 4.871 film
│   ├── daftar_film.csv      judul, genre, dan jumlah penilai data utama
│   ├── matriks_kecil.csv    data kecil: 8 pengguna × 10 film, untuk hitung manual
│   └── film_kecil.csv       keterangan film data kecil
├── algorithms/              algoritma aljabar matriks
├── preprocessing.py         membuat kedua data dari MovieLens
├── app.py                   tampilan Streamlit
├── uji_matriks.py           pengujian
└── requirements.txt
```

## Kasus uji

Pilih di tab **Cara menghitung**, bagian "Contoh kasus":

| Kasus | det(A) | Hasil |
|---|---|---|
| Normal | 35 | Solusi tunggal, w = (0,5; 0,3; 0,2) |
| Singular | 0 | Tidak ada solusi |
| Singular | 0 | Tak hingga banyak solusi |

## Keterbatasan

- Data kecil dipilih berdasarkan kriteria, bukan acak, sehingga hanya untuk validasi manual.
- Matriks data utama 96,6% kosong, sehingga banyak film tidak punya cukup penilai untuk diprediksi.
- Popularitas ikut menentukan skor, sehingga film terkenal lebih sering muncul.
- Film acuan dan skor pada SPL adalah contoh, sehingga bobotnya merupakan asumsi.
- Semua rating bernilai positif, sehingga cosine similarity antar pengguna cenderung tinggi.
- Genre yang belum pernah dirating pengguna diberi nilai netral 2,5. Angka ini asumsi (setengah dari 5).

## Sumber data

MovieLens Latest Small dari GroupLens: https://grouplens.org/datasets/movielens/latest/
(diunduh dari salinan di https://huggingface.co/datasets/johnidouglas/movie_lens_small_latest).
Untuk membuat ulang data, taruh `ratings.csv` dan `movies.csv` di folder `data`, lalu jalankan `python preprocessing.py`.

Harper, F. M., & Konstan, J. A. (2015). The MovieLens Datasets: History and Context.
*ACM Transactions on Interactive Intelligent Systems*, 5(4), Article 19. https://doi.org/10.1145/2827872
