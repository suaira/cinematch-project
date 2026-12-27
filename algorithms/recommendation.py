"""Tiga kriteria (x1, x2, x3) dan skor akhir rekomendasi.

x1 = prediksi rating, x2 = kesesuaian genre, x3 = popularitas.
"""
from algorithms.matrix import kali_matriks
from algorithms.similarity import kemiripan_pengguna

NILAI_NETRAL = 2.5  # asumsi: setengah dari 5, untuk genre yang belum pernah dirating


def prediksi_rating(R, u, f, kemiripan=None):
    """Prediksi rating pengguna u untuk film f: rata-rata berbobot kemiripan.

    kemiripan = hasil kemiripan_pengguna(R, u). Cukup dihitung sekali lalu dipakai
    untuk semua film, supaya cepat pada data besar.
    """
    if kemiripan is None:
        kemiripan = kemiripan_pengguna(R, u)
    atas = bawah = 0
    for v in range(len(R)):
        s = kemiripan[v]
        if s is None or R[v][f] is None:
            continue
        atas += s * R[v][f]
        bawah += s
    return atas / bawah if bawah > 0 else None


def preferensi_genre(r, G):
    """Rata-rata rating pengguna untuk setiap genre.

    r = vektor rating pengguna, G = matriks film x genre berisi 0 atau 1.
    Dihitung dari (r x G) / (penanda x G). None jika genre itu belum pernah dirating.
    """
    nilai = [[x if x is not None else 0 for x in r]]   # film kosong tidak ikut dijumlah
    penanda = [[1 if x is not None else 0 for x in r]]  # 1 = sudah dirating
    jumlah = kali_matriks(nilai, G)[0]
    banyak = kali_matriks(penanda, G)[0]
    return [j / b if b else None for j, b in zip(jumlah, banyak)]


def kesesuaian_genre(preferensi, genre_film):
    """Rata-rata preferensi pengguna pada genre milik film.

    Genre yang belum pernah dirating bernilai netral, begitu juga film tanpa genre.
    """
    cocok = [NILAI_NETRAL if p is None else p for p, g in zip(preferensi, genre_film) if g]
    return sum(cocok) / len(cocok) if cocok else NILAI_NETRAL


def popularitas(jumlah_penilai):
    """Mengubah jumlah penilai ke skala 5: 5 x jumlah / jumlah terbanyak."""
    terbanyak = max(jumlah_penilai)
    return [5 * x / terbanyak for x in jumlah_penilai]


def skor_akhir(F, w):
    """T(f) = F w: mengubah nilai kriteria setiap film menjadi satu skor."""
    hasil = kali_matriks(F, [[x] for x in w])  # w dijadikan vektor kolom
    return [baris[0] for baris in hasil]
