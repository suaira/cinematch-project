"""Operasi dasar matriks dan determinan, ditulis manual tanpa numpy.linalg.

Matriks ditulis sebagai list berisi baris, misalnya [[1, 2], [3, 4]].
"""
EPS = 1e-9  # angka yang lebih kecil dari ini dianggap nol (galat pembulatan)


def ukuran(A):
    """Mengembalikan (jumlah baris, jumlah kolom)."""
    return len(A), len(A[0])


def transpose(A):
    """Baris menjadi kolom, kolom menjadi baris."""
    m, n = ukuran(A)
    return [[A[i][j] for i in range(m)] for j in range(n)]


def tambah_matriks(A, B):
    """A + B: jumlahkan elemen pada posisi yang sama."""
    if ukuran(A) != ukuran(B):
        raise ValueError("Ukuran A dan B harus sama")
    return [[a + b for a, b in zip(x, y)] for x, y in zip(A, B)]


def kali_skalar(k, A):
    """k x A: setiap elemen dikali k."""
    return [[k * a for a in baris] for baris in A]


def kali_matriks(A, B):
    """C = A x B, dengan c_ij = jumlah dari a_ik * b_kj."""
    m, n = ukuran(A)
    p, q = ukuran(B)
    if n != p:
        raise ValueError(f"Kolom A ({n}) harus sama dengan baris B ({p})")
    C = [[0] * q for _ in range(m)]
    for i in range(m):          # setiap baris A
        for j in range(q):      # setiap kolom B
            for k in range(n):  # jumlahkan hasil kali pasangannya
                C[i][j] += A[i][k] * B[k][j]
    return C


def determinan(A):
    """Determinan dengan ekspansi kofaktor pada baris pertama."""
    n, kolom = ukuran(A)
    if n != kolom:
        raise ValueError("Determinan hanya ada untuk matriks persegi")
    if n == 1:
        return A[0][0]
    if n == 2:
        return A[0][0] * A[1][1] - A[0][1] * A[1][0]
    total = 0
    for j in range(n):
        minor = [baris[:j] + baris[j + 1:] for baris in A[1:]]
        total += (-1) ** j * A[0][j] * determinan(minor)
    return total
