"""CineMatch: sistem rekomendasi film berbasis aljabar matriks.

Jalankan: python -m streamlit run app.py
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from algorithms.eigen import power_iteration
from algorithms.gauss_jordan import selesaikan_spl
from algorithms.matrix import (
    EPS, determinan, kali_matriks, kali_skalar, tambah_matriks, transpose, ukuran,
)
from algorithms.recommendation import (
    kesesuaian_genre, popularitas, prediksi_rating, preferensi_genre, skor_akhir,
)
from algorithms.similarity import kemiripan_pengguna, matriks_kemiripan
from gaya import chip, judul_kartu, judul_rekomendasi, pasang_gaya, sampul

DATA = Path(__file__).parent / "data"
MINIMAL_RATING = 3
JENDELA = 10  # banyak baris dan kolom matriks yang ditampilkan sekaligus

# Tiap data: file rating, file film, minimal film yang sama, minimal penilai film
BESAR = "Data utama (setengah MovieLens)"
KECIL = "Data kecil 8 × 10 (untuk hitung manual)"
SUMBER = {
    BESAR: ("matriks_rating.csv", "daftar_film.csv", 3, 5),
    KECIL: ("matriks_kecil.csv", "film_kecil.csv", 1, 1),
}
KRITERIA = ["x₁ Prediksi", "x₂ Genre", "x₃ Popularitas"]

# Contoh SPL: tiap baris = nilai x1, x2, x3 sebuah film acuan, lalu skor yang diinginkan
CONTOH = {
    "Normal (solusi tunggal)": [[5, 4, 3, 4.3], [3, 5, 2, 3.4], [4, 2, 5, 3.6]],
    "Singular (tidak ada solusi)": [[5, 4, 3, 4.3], [3, 5, 2, 3.4], [5, 4, 3, 3.6]],
    "Singular (tak hingga banyak solusi)": [[5, 4, 3, 4.3], [3, 5, 2, 3.4], [5, 4, 3, 4.3]],
}
NORMAL = next(iter(CONTOH))
BOBOT_NORMAL = (0.5, 0.3, 0.2)  # hasil SPL contoh "Normal"

st.set_page_config(page_title="CineMatch", page_icon="🎬", layout="wide")


# ---------- MEMBACA DATA ----------
@st.cache_resource(show_spinner="Membaca data rating...")
def baca_rating(sumber):
    """Membaca CSV menjadi (daftar pengguna, daftar film, matriks R)."""
    df = pd.read_csv(sumber, index_col=0).apply(pd.to_numeric)
    if df.shape[0] < 2 or df.shape[1] < 2:
        raise ValueError("Minimal 2 pengguna dan 2 film.")
    if ((df < 0.5) | (df > 5)).any().any():
        raise ValueError("Rating harus 0,5 sampai 5. Kosongkan sel yang belum dirating, jangan diisi 0.")
    R = [[None if pd.isna(x) else float(x) for x in baris] for baris in df.values]
    return [str(x) for x in df.index], [str(x) for x in df.columns], R


@st.cache_resource(show_spinner=False)
def baca_film(sumber, film):
    """Membaca keterangan film: (daftar genre, matriks genre G, jumlah penilai)."""
    df = pd.read_csv(sumber).set_index("label")
    dikenal = set(df.index)
    hilang = [f for f in film if f not in dikenal]
    if hilang:
        raise ValueError(f"Film ini belum ada di keterangan film: {', '.join(hilang[:5])}.")
    df = df.loc[film]
    milik = [[g for g in str(x).split("|") if g] for x in df["genres"].fillna("")]
    genre = sorted({g for daftar in milik for g in daftar})
    G = [[1 if g in daftar else 0 for g in genre] for daftar in milik]
    return genre, G, [int(x) for x in df["jumlah_penilai"]]


# ---------- FUNGSI BANTU TAMPILAN ----------
def tabel(M, baris, kolom, desimal=None):
    """Menampilkan matriks. Sel None ditulis sebagai tanda –."""
    def tulis(x):
        if x is None:
            return "–"
        if isinstance(x, str):
            return x
        return f"{x:g}" if desimal is None else f"{x:.{desimal}f}"
    st.table(pd.DataFrame([[tulis(x) for x in b] for b in M], index=baris, columns=kolom))


def tabel_rating(M, baris, kolom):
    """Matriks rating berwarna: makin tinggi rating, makin pekat warnanya."""
    def warna(x):
        if x is None:
            return "color: #6f6571"
        return f"background-color: rgba(184, 123, 166, {0.08 + 0.1 * x:.2f})"
    isi = pd.DataFrame([["–" if x is None else f"{x:g}" for x in b] for b in M], index=baris, columns=kolom)
    gaya = pd.DataFrame([[warna(x) for x in b] for b in M], index=baris, columns=kolom)
    st.table(isi.style.apply(lambda _: gaya, axis=None))


def latex(M, desimal=3):
    """Mengubah matriks menjadi tulisan LaTeX."""
    isi = r" \\ ".join(" & ".join(f"{round(x, desimal) + 0:g}" for x in b) for b in M)
    return r"\begin{bmatrix}" + isi + r"\end{bmatrix}"


def grafik(nilai, label, nama, datar=True):
    """Grafik batang sederhana. nilai dan label sama panjang, urutannya dipertahankan.

    Tidak bisa di-zoom, supaya menggulir halaman tidak mengubah skalanya.
    """
    kategori = alt.X("label:N", sort=None, title=None, axis=alt.Axis(labelAngle=0, labelLimit=260))
    angkanya = alt.Y("nilai:Q", title=None)
    if datar:
        kategori = alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=260))
        angkanya = alt.X("nilai:Q", title=None)
    batang = alt.Chart(pd.DataFrame({"label": label, "nilai": nilai})).mark_bar(color="#B87BA6", cornerRadiusEnd=5)
    tinggi = max(150, 34 * len(label)) if datar else 280
    st.altair_chart(batang.encode(kategori, angkanya, tooltip=[
        alt.Tooltip("label:N", title="Keterangan"), alt.Tooltip("nilai:Q", title=nama, format=".4~f")
    ]).properties(height=tinggi), width="stretch")


def angka(x):
    """4871 menjadi 4.871 (penulisan Indonesia)."""
    return f"{x:,}".replace(",", ".")


def isi_contoh():
    """Mengisi angka SPL sesuai contoh kasus yang dipilih."""
    for i, baris in enumerate(CONTOH[st.session_state.contoh]):
        for j, x in enumerate(baris):
            st.session_state[f"spl{i}{j}"] = float(x)


def kembali_normal():
    st.session_state.contoh = NORMAL
    isi_contoh()


def hapus_rating():
    for kunci in list(st.session_state):
        if str(kunci).startswith("bintang_"):
            st.session_state[kunci] = None


# ---------- KERANGKA HALAMAN ----------
pasang_gaya()
st.title("Mau nonton :primary[apa hari ini?]")
st.markdown("Temukan film berikutnya untuk ditonton, berdasarkan selera orang yang mirip denganmu.")
tab_cari, tab_hitung, tab_data, tab_eks = st.container(key="menu").tabs(
    ["🍿 Cari film", "🧮 Cara menghitung", "📊 Data", "🔬 Eksplorasi"])

with tab_data:
    pilihan_data = st.radio("Data yang dipakai", list(SUMBER), horizontal=True)
    wadah_data = st.container()
    with st.expander("Pakai data sendiri (CSV)"):
        st.write("Tidak wajib. Kalau dikosongkan, aplikasi memakai data yang dipilih di atas.")
        kiri, kanan = st.columns(2)
        file_rating = kiri.file_uploader("Data rating", type="csv")
        kiri.caption("Baris = pengguna, kolom = film, rating 0,5-5. Sel kosong = belum dirating.")
        file_film = kanan.file_uploader("Keterangan film", type="csv")
        kanan.caption("Hanya perlu jika ada film baru. Kolom: label, genres (dipisah tanda |), jumlah_penilai.")

nama_rating, nama_film, minimal_sama, minimal_penilai = SUMBER[pilihan_data]
if file_rating:
    minimal_sama = minimal_penilai = 1
try:
    pengguna, film, R = baca_rating(file_rating or str(DATA / nama_rating))
    genre, G, jumlah_penilai = baca_film(file_film or str(DATA / nama_film), film)
except Exception as galat:
    st.error(f"Data tidak bisa dibaca. {galat} Periksa file di tab Data, bagian \"Pakai data sendiri\".")
    st.stop()

m, n = ukuran(R)
x3 = popularitas(jumlah_penilai)
terbanyak = sorted(range(n), key=lambda f: jumlah_penilai[f], reverse=True)  # film terpopuler dulu
genre_film = [[g for g, ada in zip(genre, G[f]) if ada] for f in range(n)]

# ---------- TAB 2, BAGIAN BOBOT (dihitung dulu karena dipakai tab 1) ----------
if "spl00" not in st.session_state:
    kembali_normal()

with tab_hitung:
    st.markdown("**Skor film = w₁ × prediksi rating + w₂ × kecocokan genre + w₃ × popularitas**")
    st.write("Bagian 1 menjelaskan kenapa sebuah film direkomendasikan. "
             "Bagian 2 menjelaskan asal bobot w₁, w₂, w₃.")
    wadah_skor = st.container()  # Bagian 1, diisi setelah skor dihitung
    st.divider()
    st.subheader("Bagian 2. Dari mana bobot w₁, w₂, w₃?")
    st.info("Untuk percobaan: perubahan di bagian ini ikut mengubah hasil di tab \"Cari film\".")
    st.write("Bobot w dicari dari tiga film acuan yang skornya sudah ditentukan. "
             "Tiap film menjadi satu persamaan, lalu diselesaikan sebagai SPL A·w = b.")
    st.selectbox("Contoh kasus", list(CONTOH), key="contoh", on_change=isi_contoh)
    with st.expander("Ubah angka film acuan"):
        for kolom, teks in zip(st.columns([1, 2, 2, 2, 2]), ["", *KRITERIA, "Skor yang diinginkan"]):
            kolom.markdown(f"**{teks}**" if teks else "")
        isian = []
        for i in range(3):
            kolom = st.columns([1, 2, 2, 2, 2], vertical_alignment="center")
            kolom[0].markdown(f"Film {'ABC'[i]}")
            isian.append([kolom[j + 1].number_input(
                f"Film {'ABC'[i]} kolom {j + 1}", step=0.1, format="%.2f",
                key=f"spl{i}{j}", label_visibility="collapsed") for j in range(4)])
    A = [baris[:3] for baris in isian]
    target = [baris[3] for baris in isian]
    det = determinan(A)
    jenis, w, langkah = selesaikan_spl(A, target)

    st.latex(latex(A) + r"\begin{bmatrix}w_1\\w_2\\w_3\end{bmatrix}=" + latex([[x] for x in target]))
    a, b = st.columns(2)
    a.metric("det(A)", f"{round(det, 4) + 0:g}")
    b.metric("Jenis solusi", jenis)
    if w is None:
        st.error("det(A) = 0, jadi A singular dan bobot tidak bisa ditentukan.")
    else:
        for kolom, teks, nilai in zip(st.columns(3), ["w₁ Prediksi", "w₂ Genre", "w₃ Popularitas"], w):
            kolom.metric(teks, f"{nilai:.3f}")
        if min(w) < -EPS or abs(sum(w) - 1) > 0.001:
            st.warning(f"Jumlah bobot = {sum(w):.3f}. Bobot yang wajar tidak negatif dan berjumlah 1, "
                       "jadi skor akhir bisa keluar dari skala 0-5.")
    with st.expander("Lihat langkah OBE (Gauss-Jordan)"):
        for nomor, (keterangan, M) in enumerate(langkah):
            kiri, kanan = st.columns([1, 2])
            kiri.markdown(f"**{nomor}.** {keterangan}")
            kanan.latex(latex(M))

# ---------- TAB 1: CARI FILM ----------
with tab_cari:
    mode = st.radio("Mau mencari film untuk siapa?", ["Untuk saya", "Untuk pengguna contoh"], horizontal=True)
    if mode == "Untuk saya":
        kiri, kanan = st.columns([3, 1], vertical_alignment="bottom")
        kiri.subheader("Beri bintang film yang pernah kamu tonton")
        kanan.button("Hapus semua bintang", on_click=hapus_rating)
        st.caption(f"Isi minimal {MINIMAL_RATING} film dan lewati yang belum kamu tonton. "
                   "Klik bintang yang sama sekali lagi untuk membatalkan.")
        kartu = list(range(n)) if n <= JENDELA else terbanyak[:JENDELA]
        if n > JENDELA:
            sudah = set(kartu)
            tambahan = st.multiselect(
                f"Cari film lain ({angka(n)} film tersedia)", [f for f in terbanyak if f not in sudah],
                format_func=lambda f: film[f], placeholder="Ketik judul film dalam bahasa Inggris",
                key=f"tambahan_{pilihan_data}")
            kartu = tambahan[::-1] + kartu  # film hasil pencarian tampil di atas, yang terbaru paling depan
        saya = [None] * n
        for awal in range(0, len(kartu), 5):
            for kolom, f in zip(st.columns(5), kartu[awal:awal + 5]):
                with kolom.container(border=True, key=f"kartu_{f}"):
                    judul_kartu(film[f], ", ".join(genre_film[f][:2]) or "Tanpa genre")
                    bintang = st.feedback("stars", key=f"bintang_{film[f]}")
                    saya[f] = None if bintang is None else bintang + 1
        nama, sebutan = "Kamu", "kamu"
        R_pakai, pengguna_pakai, u = R + [saya], pengguna + [nama], m
    else:
        nama = st.selectbox("Pilih pengguna", pengguna)
        sebutan = nama
        R_pakai, pengguna_pakai, u = R, pengguna, pengguna.index(nama)
        dinilai = sorted((f for f in range(n) if R[u][f] is not None), key=lambda f: R[u][f], reverse=True)
        st.markdown(f"{nama} sudah menilai **{angka(len(dinilai))} film**. Yang paling disukai: " + ", ".join(
            f"{film[f]} ({R[u][f]:g}★)" for f in dinilai[:JENDELA]))

    dirating = [x for x in R_pakai[u] if x is not None]
    cukup = mode != "Untuk saya" or len(dirating) >= MINIMAL_RATING
    pref = preferensi_genre(R_pakai[u], G)
    calon, F = [], []  # F = matriks kriteria: [x1 prediksi, x2 genre, x3 popularitas]
    mirip = kemiripan_pengguna(R_pakai, u, minimal_sama) if cukup else []
    tetangga = [v for v, s in enumerate(mirip) if s is not None]
    for f in range(n):
        if cukup and R_pakai[u][f] is None:
            if sum(R_pakai[v][f] is not None for v in tetangga) < minimal_penilai:
                continue  # penilainya terlalu sedikit, prediksinya belum bisa dipercaya
            p = prediksi_rating(R_pakai, u, f, mirip)
            if p is not None:
                x2 = kesesuaian_genre(pref, G[f])
                if x2 is None:  # semua genrenya baru: pakai rata-rata rating pengguna
                    x2 = sum(dirating) / len(dirating)
                calon.append(f)
                F.append([p, x2, x3[f]])
    skor = skor_akhir(F, w) if w is not None and calon else []
    urutan = sorted(range(len(skor)), key=lambda i: skor[i], reverse=True)

    st.divider()
    if not cukup:
        st.progress(len(dirating) / MINIMAL_RATING,
                    text=f"⭐ {len(dirating)} dari {MINIMAL_RATING} film. Beri {MINIMAL_RATING - len(dirating)} "
                         "bintang lagi untuk membuka rekomendasimu.")
    elif w is None:
        st.error("Rekomendasi belum bisa dihitung karena bobot di tab \"Cara menghitung\" tidak punya solusi tunggal.")
        st.button("Kembalikan ke bobot normal", on_click=kembali_normal)
    elif not calon:
        st.info("Tidak ada film yang bisa direkomendasikan: semua film sudah dinilai "
                "atau tidak ada pengguna lain yang bisa dibandingkan.")
    else:
        st.subheader(f"Rekomendasi untuk {sebutan}")
        persen = f"perkiraan rating {w[0]:.0%} · genre {w[1]:.0%} · popularitas {w[2]:.0%}"
        if any(abs(a - b) > 0.001 for a, b in zip(w, BOBOT_NORMAL)):
            st.warning(f"Sedang memakai bobot yang diubah: {persen}.")
            st.button("Kembalikan ke bobot normal", on_click=kembali_normal, key="normal_diubah")
        else:
            st.caption(f"Dinilai dari: {persen}. Mau tahu asalnya? Buka tab 🧮 Cara menghitung.")
        for kolom, (peringkat, i) in zip(st.columns(3), enumerate(urutan[:3], 1)):
            with kolom.container(border=True, key=f"rekom_{peringkat}"):
                sampul(film[calon[i]], peringkat)
                st.caption(f"Peringkat {peringkat}")
                judul_rekomendasi(film[calon[i]], genre_film[calon[i]] or ["Tanpa genre"])
                st.progress(min(max(skor[i] / 5, 0.0), 1.0), text=f"Skor **{skor[i]:.2f}** dari 5")
                st.markdown(f"- Perkiraan rating: **{F[i][0]:.1f}**\n"
                            f"- Kecocokan genre: **{F[i][1]:.1f}**\n"
                            f"- Popularitas: **{F[i][2]:.1f}**")
        if n > JENDELA:
            st.caption(f"Dipilih dari {angka(len(calon))} film yang belum dinilai dan punya cukup penilai.")
        if len(calon) < 3:
            st.caption(f"Hanya {len(calon)} film yang belum dinilai dan bisa dihitung.")

# ---------- TAB 2, BAGIAN SKOR ----------
with wadah_skor:
    st.subheader(f"Bagian 1. Kenapa film ini direkomendasikan untuk {sebutan}?")
    if not skor:
        st.info("Belum ada rekomendasi yang bisa dijelaskan. Lengkapi dulu di tab \"Cari film\".")
    else:
        tampil = urutan[:5]  # hanya film teratas yang dijabarkan
        pilih = st.selectbox(f"Pilih film ({len(tampil)} teratas)", tampil,
                             format_func=lambda i: f"{tampil.index(i) + 1}. {film[calon[i]]}")
        tanya = ["Menurut orang yang seleranya mirip, nilainya berapa? (x₁)",
                 "Seberapa cocok genrenya? (x₂)", "Seberapa populer? (x₃)"]
        tabel([[f"{x:.3f}", f"{b:.3f}", f"{x * b:.3f}"] for x, b in zip(F[pilih], w)],
              tanya, ["Nilai (skala 5)", "Bobot", "Nilai × bobot"])
        st.markdown(f"**Skor akhir = {' + '.join(f'{b:.3f} × {x:.3f}' for x, b in zip(F[pilih], w))} "
                    f"= {skor[pilih]:.3f}**")
        st.markdown("**Kriteria mana yang paling menyumbang skor?**")
        grafik([x * b for x, b in zip(F[pilih], w)], ["Perkiraan rating", "Genre", "Popularitas"], "Sumbangan")

        st.markdown("#### 🎛️ Coba-coba: bagaimana kalau bobotnya lain?")
        st.caption("Geser dan lihat peringkatnya berubah. Ini hanya percobaan, rekomendasi asli tetap "
                   "memakai bobot dari SPL di Bagian 2.")
        geser = [kol.slider(teks, 0, 100, awal, 5, key=f"coba_{teks}") for kol, teks, awal in
                 zip(st.columns(3), ["Perkiraan rating", "Genre", "Popularitas"], [50, 30, 20])]
        if sum(geser) == 0:
            st.warning("Geser minimal satu kriteria di atas 0.")
        else:
            w_coba = [g / sum(geser) for g in geser]  # dibagi totalnya supaya berjumlah 1
            skor_coba = skor_akhir(F, w_coba)
            teratas = sorted(range(len(skor_coba)), key=lambda i: skor_coba[i], reverse=True)[:5]
            baris_coba = []
            for baru, i in enumerate(teratas, 1):
                lama = urutan.index(i) + 1
                pindah = "tetap" if lama == baru else f"▲ naik dari {lama}" if lama > baru else f"▼ turun dari {lama}"
                baris_coba.append([film[calon[i]], f"{skor_coba[i]:.3f}", pindah])
            st.caption("Bobot percobaan: " + " · ".join(f"{x:.0%}" for x in w_coba))
            tabel(baris_coba, [f"#{k}" for k in range(1, len(teratas) + 1)], ["Film", "Skor", "Perubahan"])

        st.write("Mau lihat asal tiap angka? Buka langkah di bawah ini.")
        with st.expander("Langkah 1: siapa yang seleranya mirip?"):
            st.write("Rating dua orang dibandingkan sebagai vektor, hanya pada film yang sama-sama dinilai. "
                     "Makin dekat ke 1, makin mirip.")
            st.latex(r"\cos(u,v)=\frac{u\cdot v}{\|u\|\,\|v\|}")
            lihat = tetangga
            if len(tetangga) > JENDELA:
                lihat = sorted(tetangga, key=lambda v: mirip[v], reverse=True)[:JENDELA]
                st.write(f"Ada {len(tetangga)} pengguna yang punya minimal {minimal_sama} film yang sama. "
                         f"Ini {JENDELA} yang paling mirip:")
            sama = [sum(x is not None and y is not None for x, y in zip(R_pakai[u], R_pakai[v])) for v in lihat]
            teratas_mirip = sorted(lihat, key=lambda v: mirip[v], reverse=True)
            grafik([mirip[v] for v in teratas_mirip], [pengguna_pakai[v] for v in teratas_mirip], "Kemiripan")
            tabel([[f"{a}", f"{mirip[v]:.3f}"] for a, v in zip(sama, lihat)],
                  [pengguna_pakai[v] for v in lihat], ["Film yang sama", "Kemiripan"])
        with st.expander("Langkah 2: x₁, perkiraan rating"):
            st.write("Rata-rata rating dari orang lain. Rating orang yang lebih mirip dihitung lebih besar.")
            st.latex(r"x_1=\frac{\sum s_v\,r_v}{\sum s_v}")
            for i in [pilih]:
                f = calon[i]
                pakai = [(mirip[v], R_pakai[v][f]) for v in tetangga if R_pakai[v][f] is not None]
                sisa = " + …" if len(pakai) > JENDELA else ""
                atas = " + ".join(f"{s:.3f}·{r:g}" for s, r in pakai[:4 if sisa else None]) + sisa
                bawah = " + ".join(f"{s:.3f}" for s, _ in pakai[:4 if sisa else None]) + sisa
                teks = f"**{film[f]}** = ({atas}) / ({bawah})"
                if sisa:
                    teks += f" = {sum(s * r for s, r in pakai):.3f} / {sum(s for s, _ in pakai):.3f}"
                st.markdown(f"{teks} = **{F[i][0]:.3f}**")
                if sisa:
                    st.caption(f"Dari {len(pakai)} penilai, yang ditulis hanya 4 suku pertama.")
        with st.expander("Langkah 3: x₂, kecocokan genre"):
            st.write(f"Rata-rata rating {sebutan} untuk setiap genre:")
            tabel([[f"{x:.2f}"] for x in pref if x is not None],
                  [g for g, x in zip(genre, pref) if x is not None], ["Rata-rata"])
            for i in [pilih]:
                f, x2 = calon[i], F[i][1]
                ada = [(g, p) for g, p, punya in zip(genre, pref, G[f]) if punya and p is not None]
                lewat = [g for g, p, punya in zip(genre, pref, G[f]) if punya and p is None]
                if ada:
                    teks = " + ".join(f"{p:.2f} ({g})" for g, p in ada)
                    st.markdown(f"**{film[f]}** = ({teks}) / {len(ada)} = **{x2:.3f}**")
                else:
                    st.markdown(f"**{film[f]}** = rata-rata semua rating = **{x2:.3f}**")
                if lewat:
                    st.caption(f"Tidak dihitung karena belum pernah dinilai: {', '.join(lewat)}")
        with st.expander("Langkah 4: x₃, popularitas"):
            st.write("Jumlah orang yang menilai film itu di MovieLens, diubah ke skala 5.")
            for f in [calon[pilih]]:
                st.markdown(f"**{film[f]}** = 5 × {jumlah_penilai[f]} / {max(jumlah_penilai)} = **{x3[f]:.3f}**")
        with st.expander("Langkah 5: skor akhir (transformasi linier F·w)"):
            st.write("Semua film teratas dihitung sekaligus dengan satu perkalian matriks.")
            st.latex(latex([F[i] for i in tampil]) + latex([[x] for x in w]) + "=" + latex([[skor[i]] for i in tampil]))
            tabel([F[i] + [skor[i]] for i in tampil], [film[calon[i]] for i in tampil],
                  KRITERIA + ["Skor akhir"], 3)

# ---------- TAB 3: DATA ----------
with wadah_data:
    terisi = n * m - sum(baris.count(None) for baris in R)
    st.subheader("Siapa menilai film apa?")
    TAMPILAN = ["✨ Ringkasan", "👤 Kenali pengguna", "🎞️ Kenali film", "🔢 Tabel matriks"]
    lihat = st.segmented_control("Mau lihat apa?", TAMPILAN, default=TAMPILAN[0], key="lihat_data") or TAMPILAN[0]

    if lihat == TAMPILAN[0]:
        st.write("Semua rating disimpan dalam **matriks R**: satu baris = satu pengguna, "
                 "satu kolom = satu film.")
        a, b, c = st.columns(3)
        a.metric("Pengguna (baris)", angka(m))
        b.metric("Film (kolom)", angka(n))
        c.metric("Sel yang terisi", f"{100 * terisi / (m * n):.1f}%", help=f"{angka(terisi)} rating")
        semua = [x for baris in R for x in baris if x is not None]
        kiri, kanan = st.columns(2)
        with kiri:
            st.markdown("**Bintang berapa yang paling sering diberikan?**")
            tingkat = sorted(set(semua))
            grafik([semua.count(t) for t in tingkat], [f"{t:g}★" for t in tingkat], "Jumlah rating", datar=False)
        with kanan:
            st.markdown("**Genre apa yang filmnya paling banyak?**")
            banyak = sorted(((sum(b[j] for b in G), g) for j, g in enumerate(genre)), reverse=True)[:8]
            grafik([x for x, _ in banyak], [g for _, g in banyak], "Jumlah film")
        st.markdown("**10 film yang paling banyak dinilai di MovieLens**")
        grafik([jumlah_penilai[f] for f in terbanyak[:10]], [film[f] for f in terbanyak[:10]], "Jumlah penilai")

    elif lihat == TAMPILAN[1]:
        orang = st.selectbox("Pilih pengguna", pengguna, key=f"kenali_p_{pilihan_data}")
        v = pengguna.index(orang)
        punya = sorted((f for f in range(n) if R[v][f] is not None), key=lambda f: R[v][f], reverse=True)
        if not punya:
            st.info("Pengguna ini belum menilai film apa pun.")
        else:
            a, b = st.columns(2)
            a.metric("Film yang dinilai", angka(len(punya)))
            b.metric("Rata-rata bintang", f"{sum(R[v][f] for f in punya) / len(punya):.2f}")
            kiri, kanan = st.columns(2)
            with kiri:
                st.markdown(f"**Selera genre {orang}**")
                suka = sorted(((p, g) for p, g in zip(preferensi_genre(R[v], G), genre) if p is not None),
                              reverse=True)
                grafik([p for p, _ in suka], [g for _, g in suka], "Rata-rata bintang")
            with kanan:
                st.markdown("**Film favoritnya**")
                tabel([[f"{R[v][f]:g}★"] for f in punya[:8]], [film[f] for f in punya[:8]], ["Bintang"])

    elif lihat == TAMPILAN[2]:
        f = st.selectbox("Pilih film", terbanyak, format_func=lambda x: film[x], key=f"kenali_f_{pilihan_data}")
        chip(genre_film[f] or ["Tanpa genre"])
        nilai = [R[v][f] for v in range(m) if R[v][f] is not None]
        a, b, c = st.columns(3)
        a.metric("Dinilai di data ini", f"{angka(len(nilai))} orang")
        b.metric("Rata-rata bintang", f"{sum(nilai) / len(nilai):.2f}" if nilai else "–")
        c.metric("Popularitas x₃", f"{x3[f]:.2f} dari 5")
        if nilai:
            st.markdown("**Sebaran bintang untuk film ini**")
            tingkat = sorted(set(nilai))
            grafik([nilai.count(t) for t in tingkat], [f"{t:g}★" for t in tingkat], "Jumlah orang", datar=False)

    else:
        urut = st.toggle("Tampilkan pengguna yang paling banyak menilai lebih dulu", value=True)
        baris_data = sorted(range(m), key=lambda v: R[v].count(None)) if urut else list(range(m))
        halaman_p = halaman_f = 1
        maks_p, maks_f = -(-m // JENDELA), -(-n // JENDELA)  # pembagian dibulatkan ke atas
        if maks_p > 1 or maks_f > 1:
            a, b = st.columns(2)
            halaman_p = a.number_input(f"Halaman pengguna (1 sampai {angka(maks_p)})", 1, maks_p,
                                       key=f"hal_pengguna_{pilihan_data}")
            halaman_f = b.number_input(f"Halaman film (1 sampai {angka(maks_f)})", 1, maks_f,
                                       key=f"hal_film_{pilihan_data}")
        lihat_p = baris_data[(halaman_p - 1) * JENDELA:halaman_p * JENDELA]
        lihat_f = range((halaman_f - 1) * JENDELA, min(halaman_f * JENDELA, n))
        label_p, label_f = [pengguna[v] for v in lihat_p], [film[f] for f in lihat_f]
        R_lihat = [[R[v][f] for f in lihat_f] for v in lihat_p]
        st.markdown(f"Sedang tampil **{len(lihat_p)} dari {angka(m)} pengguna** "
                    f"dan **{len(lihat_f)} dari {angka(n)} film**.")
        chip(["Warna pekat = rating tinggi", "Warna muda = rating rendah", "– = belum dinilai (bukan 0)"])
        tabel_rating(R_lihat, label_p, label_f)
        st.caption("Pengguna anonim dan hanya dibedakan dengan nomor. Nomornya bisa loncat, "
                   "karena nomor itu nama pengguna, bukan urutan baris.")
        st.markdown("**Matriks lain yang dibuat dari data ini**")
        with st.expander("Transpose Rᵀ: tabel yang sama, baris dan kolomnya ditukar"):
            tabel(transpose(R_lihat), label_f, label_p)
        with st.expander("Matriks genre G: film ini termasuk genre apa? (1 = ya, 0 = tidak)"):
            tabel(transpose([G[f] for f in lihat_f]), genre, label_f)
        with st.expander("Popularitas x₃: seberapa banyak film ini dinilai?"):
            st.latex(r"x_3 = 5 \times \frac{\text{jumlah penilai film}}{\text{jumlah penilai terbanyak}}")
            tabel([[a, f"{b:.2f}"] for a, b in ((jumlah_penilai[f], x3[f]) for f in lihat_f)],
                  label_f, ["Jumlah penilai", "x₃"])

# ---------- TAB 4: EKSPLORASI ----------
with tab_eks:
    st.info("Bagian ini untuk mempelajari konsep. Hasilnya tidak dipakai untuk menentukan rekomendasi.")

    st.subheader("Nilai dan vektor eigen matriks kemiripan S")
    aktif = sorted(range(m), key=lambda v: R[v].count(None))[:8]  # 8 pengguna dengan rating terbanyak
    if m > 8:
        st.write("Memakai 8 pengguna yang paling banyak memberi rating.")
    label_s = [pengguna[v] for v in sorted(aktif)]
    S = matriks_kemiripan([R[v] for v in sorted(aktif)])
    tabel(S, label_s, label_s, 3)
    lam, vek, iterasi = power_iteration(S)
    Sv = [x[0] for x in kali_matriks(S, [[x] for x in vek])]
    st.write(f"Nilai eigen terbesar **λ = {lam:.4f}**, didapat dengan power iteration ({iterasi} iterasi).")
    st.markdown("**Geser untuk melihat cara power iteration menemukan vektornya**")
    ke = st.slider("Iterasi ke-", 0, 8, 0, help="Iterasi 0 adalah tebakan awal: hanya elemen pertama yang berisi.")
    coba = [1.0] + [0.0] * (len(S) - 1)  # sengaja mulai dari satu orang supaya perubahannya terlihat
    for _ in range(ke):
        kali = [x[0] for x in kali_matriks(S, [[x] for x in coba])]
        panjang = sum(x * x for x in kali) ** 0.5 or 1
        coba = [x / panjang for x in kali]
    grafik(coba, label_s, "Isi vektor", datar=False)
    st.caption("Tiap langkah: vektor dikali S, lalu dibagi panjangnya. Lama-lama bentuknya tidak berubah lagi, "
               "itulah vektor eigen.")
    tabel([[v, sv, lam * v] for v, sv in zip(vek, Sv)], label_s, ["v", "S·v", "λ·v"], 4)
    selisih = max(abs(sv - lam * v) for v, sv in zip(vek, Sv))
    if selisih < 0.001:
        st.success(f"Terbukti S·v ≈ λ·v. Selisih terbesar {selisih:.1e}.")
    else:
        st.warning(f"S·v belum sama dengan λ·v. Selisih terbesar {selisih:.1e}.")

    st.divider()
    st.subheader("Determinan sub-matriks rating 3 × 3")
    awal_f = ["Aladdin", "Lion King", "Terminator 2"]
    if not set(awal_f) <= set(film):
        awal_f = [film[f] for f in terbanyak[:3]]
    letak = [film.index(f) for f in awal_f]
    awal_p = [pengguna[v] for v in range(m) if all(R[v][f] is not None for f in letak)][:3]
    a, b = st.columns(2)
    pilih_p = a.multiselect("Pilih 3 pengguna", pengguna, awal_p, max_selections=3)
    pilih_f = b.multiselect("Pilih 3 film", film, awal_f, max_selections=3)
    if len(pilih_p) != 3 or len(pilih_f) != 3:
        st.caption("Pilih tepat 3 pengguna dan 3 film.")
    else:
        sub = [[R[pengguna.index(p)][film.index(f)] for f in pilih_f] for p in pilih_p]
        if any(x is None for baris in sub for x in baris):
            st.warning("Ada sel yang belum dinilai. Pilih kombinasi lain.")
        else:
            d = determinan(sub)
            st.latex(r"\det" + latex(sub) + f"={d:g}")
            st.write("Non-singular: ketiga baris bebas linier." if abs(d) > EPS
                     else "Singular: ada baris yang merupakan kombinasi linier baris lain.")
            st.caption("Determinan ini bukan ukuran kualitas rekomendasi.")

    st.divider()
    st.subheader("Operasi dasar matriks")
    kolom = st.columns(3)
    P, Q = [], []
    for wadah, M, nama_m, isi in [(kolom[0], P, "P", [[1, 2], [3, 4]]), (kolom[1], Q, "Q", [[5, 6], [7, 8]])]:
        wadah.markdown(f"**Matriks {nama_m}**")
        for i in range(2):
            sel = wadah.columns(2)
            M.append([sel[j].number_input(f"{nama_m}{i + 1}{j + 1}", value=isi[i][j], step=1) for j in range(2)])
    k = kolom[2].number_input("Skalar k", value=2, step=1)
    st.latex("P+Q=" + latex(tambah_matriks(P, Q)) + r"\qquad kP=" + latex(kali_skalar(k, P))
             + r"\qquad PQ=" + latex(kali_matriks(P, Q)))
