"""Membaca, menyeleksi, dan menyimpan data dari MovieLens Latest Small.

Hanya perlu dijalankan jika ingin membuat ulang data. Taruh ratings.csv dan movies.csv
di folder data, lalu jalankan:  python preprocessing.py

Hasilnya dua pasang file:
1. matriks_rating.csv dan daftar_film.csv : data utama, setengah dari MovieLens
2. matriks_kecil.csv  dan film_kecil.csv  : 8 pengguna x 10 film untuk dihitung manual

Sumber data: Harper & Konstan (2015), https://doi.org/10.1145/2827872
"""
import random
import re
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"

# Angka awal pengacakan. Nilai 38 dipilih karena jumlah ratingnya tepat setengah (50.418)
SEED = 38

# Data kecil: ID asli di MovieLens -> label pendek
PENGGUNA_KECIL = {19: "U1", 115: "U2", 135: "U3", 177: "U4",
                  198: "U5", 304: "U6", 317: "U7", 391: "U8"}
FILM_KECIL = {588: "Aladdin", 364: "Lion King", 4306: "Shrek", 589: "Terminator 2",
              2571: "Matrix", 4993: "LOTR 1", 3578: "Gladiator", 356: "Forrest Gump",
              2762: "Sixth Sense", 1721: "Titanic"}


def rapikan_judul(judul):
    """'Matrix, The (1999)' menjadi 'The Matrix (1999)'."""
    return re.sub(r"^(.*), (The|A|An) (\(\d{4}\))$", r"\2 \1 \3", judul.strip())


def rapikan_genre(teks):
    """Membuang IMAX (format layar, bukan genre) dan tanda 'tanpa genre'."""
    return "|".join(g for g in teks.split("|") if g not in ("IMAX", "(no genres listed)"))


def simpan(ratings, movies, pengguna, film, file_rating, file_film):
    """Membentuk matriks R (baris = pengguna, kolom = film), lalu menyimpannya."""
    pilih = ratings[ratings.userId.isin(list(pengguna)) & ratings.movieId.isin(list(film))]
    R = pilih.pivot(index="userId", columns="movieId", values="rating")
    R = R.loc[list(pengguna), list(film)].rename(index=pengguna, columns=film)
    R.index.name, R.columns.name = "pengguna", None
    # Sel kosong = belum dirating, BUKAN rating 0
    R.to_csv(DATA / file_rating, float_format="%g")

    info = movies.set_index("movieId").loc[list(film)].reset_index()
    info.insert(1, "label", list(film.values()))
    info["genres"] = info["genres"].map(rapikan_genre)
    # Popularitas = banyak pengguna di SELURUH dataset (610 orang) yang merating film itu
    info["jumlah_penilai"] = ratings.groupby("movieId").size().loc[list(film)].values
    info.to_csv(DATA / file_film, index=False)

    terisi = int(R.count().sum())
    print(f"{file_rating}: {R.shape[0]} pengguna x {R.shape[1]} film, "
          f"{terisi} rating ({terisi / R.size:.1%} terisi)")


ratings = pd.read_csv(DATA / "ratings.csv")
movies = pd.read_csv(DATA / "movies.csv")

# ---------- DATA UTAMA: setengah pengguna dan setengah film ----------
# 1. Pilih setengah pengguna secara acak
semua = sorted(ratings.userId.unique().tolist())
terpilih = sorted(random.Random(SEED).sample(semua, len(semua) // 2))

# 2. Pilih setengah film, yaitu yang paling banyak dirating pengguna terpilih
jumlah = ratings[ratings.userId.isin(terpilih)].groupby("movieId").size().reset_index(name="n")
jumlah = jumlah.sort_values(["n", "movieId"], ascending=[False, True]).head(len(movies) // 2)

# 3. Beri label. Judul yang kembar diberi ID supaya tidak tertukar
judul = movies.set_index("movieId").title.map(rapikan_judul)
kembar = judul.duplicated(keep=False)
film = {i: f"{judul[i]} [{i}]" if kembar[i] else judul[i] for i in jumlah.movieId}
simpan(ratings, movies, {u: f"User {u}" for u in terpilih}, film, "matriks_rating.csv", "daftar_film.csv")

# ---------- DATA KECIL: untuk validasi hitungan manual ----------
simpan(ratings, movies, PENGGUNA_KECIL, FILM_KECIL, "matriks_kecil.csv", "film_kecil.csv")
