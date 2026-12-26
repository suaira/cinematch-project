"""Operasi Baris Elementer (OBE) dan penyelesaian SPL, ditulis manual."""
from algorithms.matrix import EPS, ukuran


def obe(M, kolom_pivot):
    """Gauss-Jordan sampai bentuk eselon baris tereduksi (RREF).

    kolom_pivot = banyak kolom yang boleh menjadi pivot (kolom b tidak ikut).
    Mengembalikan (RREF, daftar kolom pivot, daftar langkah).
    """
    M = [[float(x) for x in baris] for baris in M]  # salin, data asli aman
    m, n = ukuran(M)
    langkah = [("Matriks awal", [b[:] for b in M])]
    pivot = []
    r = 0  # baris tempat pivot berikutnya
    for c in range(kolom_pivot):
        if r == m:
            break
        # Pilih angka terbesar di kolom ini agar tidak membagi dengan nol
        p = max(range(r, m), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < EPS:
            continue  # kolom ini tidak punya pivot
        if p != r:  # (a) tukar baris
            M[r], M[p] = M[p], M[r]
            langkah.append((f"Tukar B{r+1} dan B{p+1}", [b[:] for b in M]))
        k = M[r][c]
        if abs(k - 1) > EPS:  # (b) bagi baris supaya pivot menjadi 1
            M[r] = [x / k for x in M[r]]
            langkah.append((f"B{r+1} = B{r+1} / ({k:.4g})", [b[:] for b in M]))
        for i in range(m):  # (c) nolkan angka lain di kolom pivot
            f = M[i][c]
            if i != r and abs(f) > EPS:
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
                langkah.append((f"B{i+1} = B{i+1} - ({f:.4g}) x B{r+1}",
                                [b[:] for b in M]))
        pivot.append(c)
        r += 1
    return M, pivot, langkah


def selesaikan_spl(A, b):
    """Menyelesaikan A w = b. Mengembalikan (jenis solusi, w atau None, langkah)."""
    n = ukuran(A)[1]
    augmented = [list(baris) + [b[i]] for i, baris in enumerate(A)]
    M, pivot, langkah = obe(augmented, n)
    for baris in M:  # baris 0 0 ... 0 | angka bukan nol = mustahil
        if all(abs(x) < EPS for x in baris[:n]) and abs(baris[n]) > EPS:
            return "tidak ada solusi", None, langkah
    if len(pivot) < n:
        return "tak hingga banyak solusi", None, langkah
    return "solusi tunggal", [M[i][n] for i in range(n)], langkah
