"""Nilai dan vektor eigen dengan power iteration (modul eksplorasi)."""
import math

from algorithms.matrix import EPS, kali_matriks, transpose


def power_iteration(A, maks=1000, toleransi=1e-10):
    """Mencari nilai eigen terbesar dan vektor eigennya untuk matriks simetris.

    Vektor v terus dikali A lalu dinormalkan sampai nilai eigennya stabil.
    Mengembalikan (lambda, v, banyak iterasi).
    """
    n = len(A)
    v = [[1 / math.sqrt(n)] for _ in range(n)]
    lam = 0.0
    for it in range(1, maks + 1):
        Av = kali_matriks(A, v)
        panjang = math.sqrt(sum(x[0] ** 2 for x in Av))
        if panjang < EPS:
            return 0.0, [x[0] for x in v], it
        v = [[x[0] / panjang] for x in Av]
        baru = kali_matriks(transpose(v), kali_matriks(A, v))[0][0]  # v^T A v
        if abs(baru - lam) < toleransi:
            return baru, [x[0] for x in v], it
        lam = baru
    return lam, [x[0] for x in v], maks
