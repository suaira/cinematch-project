"""Kemiripan antar pengguna dengan cosine similarity.

Rating yang belum diisi ditulis None, BUKAN 0.
"""
import math


def cosine_similarity(u, v):
    """Kemiripan dua pengguna, hanya dari film yang sama-sama dirating.

    Mengembalikan None jika tidak ada film yang sama.
    """
    pasangan = [(x, y) for x, y in zip(u, v) if x is not None and y is not None]
    if not pasangan:
        return None
    dot = sum(x * y for x, y in pasangan)
    panjang_u = math.sqrt(sum(x * x for x, _ in pasangan))
    panjang_v = math.sqrt(sum(y * y for _, y in pasangan))
    return dot / (panjang_u * panjang_v)


def kemiripan_pengguna(R, u, minimal_sama=1):
    """Kemiripan pengguna u dengan semua pengguna lain.

    Pengguna yang film samanya kurang dari minimal_sama diberi None (diabaikan),
    karena kemiripan dari 1 atau 2 film saja belum bisa dipercaya.
    """
    hasil = []
    for v in range(len(R)):
        sama = sum(x is not None and y is not None for x, y in zip(R[u], R[v]))
        hasil.append(None if v == u or sama < minimal_sama else cosine_similarity(R[u], R[v]))
    return hasil


def matriks_kemiripan(R):
    """Matriks S berisi kemiripan semua pasangan pengguna (0 jika tidak bisa dihitung)."""
    return [[cosine_similarity(u, v) or 0.0 for v in R] for u in R]
