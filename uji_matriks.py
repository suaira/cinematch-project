"""Membandingkan hasil program dengan hitungan manual.  Jalankan: python uji_matriks.py"""
import csv

from algorithms.gauss_jordan import selesaikan_spl
from algorithms.matrix import determinan, kali_matriks, ukuran
from algorithms.recommendation import (
    kesesuaian_genre, popularitas, prediksi_rating, preferensi_genre, skor_akhir,
)
from algorithms.similarity import cosine_similarity


def cek(nama, hasil, manual):
    if isinstance(manual, float):
        cocok = abs(hasil - manual) < 0.001
        hasil = round(hasil, 4)
    else:
        cocok = hasil == manual
    print("COCOK" if cocok else "SALAH", "|", nama, "| program:", hasil, "| manual:", manual)


with open("data/matriks_kecil.csv", encoding="utf-8") as file:
    baris = list(csv.reader(file))
film = baris[0][1:]
R = [[int(x) if x else None for x in b[1:]] for b in baris[1:]]

cek("Ukuran R", ukuran(R), (8, 10))
cek("Perkalian matriks", kali_matriks([[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19, 22], [43, 50]])
cek("Determinan 2x2", determinan([[5, 4], [2, 4]]), 12)
cek("Determinan 3x3", determinan([[2, 0, 1], [1, 3, 2], [1, 1, 1]]), 0)
cek("Kemiripan U1 dan U4", cosine_similarity(R[0], R[3]), 0.919)

A = [[5, 4, 3], [3, 5, 2], [4, 2, 5]]
cek("Determinan matriks SPL", determinan(A), 35)
jenis, w, langkah = selesaikan_spl(A, [4.3, 3.4, 3.6])
cek("Jenis solusi SPL", jenis, "solusi tunggal")
cek("Bobot w1", w[0], 0.5)
cek("Bobot w2", w[1], 0.3)
cek("Bobot w3", w[2], 0.2)
cek("Skor F.w", skor_akhir([[4, 3, 5]], w)[0], 3.9)
cek("Kasus batas, det = 0", selesaikan_spl([[1, 2], [2, 4]], [3, 6])[0], "tak hingga banyak solusi")
cek("Kasus batas, det = 0", selesaikan_spl([[1, 2], [2, 4]], [3, 7])[0], "tidak ada solusi")
cek("Tanpa film yang sama", cosine_similarity([5, None], [None, 4]), None)

# Kecocokan genre dan skor akhir U1 (genre yang belum pernah dirating = 2.5)
with open("data/film_kecil.csv", encoding="utf-8") as file:
    info = list(csv.DictReader(file))
daftar = [x["genres"].split("|") for x in info]
genre = sorted({g for d in daftar for g in d})
G = [[1 if g in d else 0 for g in genre] for d in daftar]
pref = preferensi_genre(R[0], G)
x3 = popularitas([int(x["jumlah_penilai"]) for x in info])
for nama, manual_x2, manual_skor in [("Shrek", 2.6667, 3.317), ("LOTR 1", 2.75, 3.190),
                                     ("Titanic", None, 3.161)]:
    f = next(i for i, judul in enumerate(film) if nama in judul and R[0][i] is None)
    x2 = kesesuaian_genre(pref, G[f])
    if manual_x2 is not None:
        cek(f"Genre x2 {nama}", x2, manual_x2)
    cek(f"Skor U1 {nama}", skor_akhir([[prediksi_rating(R, 0, f), x2, x3[f]]], w)[0], manual_skor)

print("\nLangkah OBE untuk mencari bobot:")
for keterangan, M in langkah:
    print(" ", keterangan)
    for b in M:
        print("     ", [round(x, 3) for x in b])

print("\nPrediksi untuk U1:")
for f, judul in enumerate(film):
    if R[0][f] is None:
        print(f"  {judul}: {prediksi_rating(R, 0, f):.2f}")
