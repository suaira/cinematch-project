# CineMatch: catatan untuk Claude Code

## Tentang pengguna
- Zulfika Madinatul Ilmi (ZMI), kelas 2 TI A, Politeknik Caltex Riau.
- Jawab dalam bahasa Indonesia yang santai dan sederhana.
- Laptop Windows, Python 3.13.0, VS Code.

## Proyek
Proyek akhir Aljabar Matriks, Proyek 1: sistem rekomendasi film (Streamlit).

Syarat penting dari modul:
- Minimal 2 algoritma inti ditulis manual, tanpa solver instan.
- Memuat 7 materi: matriks dasar, determinan, OBE, SPL, ruang vektor, eigen, transformasi linear.
- Laporan (template PA/KP PCR), lembar validasi hitung manual, log prompt AI (minimal 3 platform, dengan screenshot), video YouTube Shorts 2:30-3:00, GitHub, tanya jawab individu.
- Penggunaan AI boleh, tetapi harus dicatat jujur.

## Isi aplikasi
- `algorithms/`: matrix.py, gauss_jordan.py, similarity.py, recommendation.py, eigen.py
- `app.py`, `preprocessing.py`, `uji_matriks.py`
- `data/`: data utama 305 pengguna x 4871 film (50.418 rating) dan data kecil 8 x 10 (`matriks_kecil.csv`, `film_kecil.csv`)
- x1 = prediksi rating dari pengguna serupa (cosine similarity pada film yang sama-sama dinilai), x2 = kesesuaian genre (genre yang belum pernah dirating = 2,5, asumsi), x3 = popularitas
- Bobot w = (0.5, 0.3, 0.2) dari SPL A w = b, dengan det(A) = 35. Film acuan di SPL ini contoh buatan, bukan dari dataset.

## Cara menjalankan
    python uji_matriks.py          # harus 19 COCOK
    python -m streamlit run app.py

Hasil data kecil untuk U1: Shrek 3.317, LOTR 1 3.190, Titanic 3.161. Kalau angka ini berubah, ada yang salah.

## Status (25 Desember 2026)
- Versi data besar sudah dikirim, belum dikonfirmasi jalan di laptop.
- Berikutnya: GitHub, hitung manual, laporan, log AI, video, latihan tanya jawab.
- Tanyakan ke dosen: skala 0,5-5 boleh atau tidak, proposal 1 halaman perlu dikumpulkan atau tidak, batas kode buatan AI.
- Isi NIM di README.
- Jangan unggah `data/ratings.csv` dan `data/movies.csv`. Lisensi penyebaran ulang dataset belum jelas, jadi repo sebaiknya private.
- Sumber data: MovieLens Latest Small. Harper & Konstan (2015), ACM TiiS 5(4), https://doi.org/10.1145/2827872
