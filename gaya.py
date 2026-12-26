"""Tampilan aplikasi (warna, kartu, menu). Tidak ada perhitungan di sini."""
from html import escape

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

/* Latar gelap dengan pendar ungu muda */
[data-testid="stApp"] {
    background:
        radial-gradient(circle at 0% 55%, rgba(120, 70, 105, .35) 0, transparent 38%),
        radial-gradient(circle at 100% 100%, rgba(120, 70, 105, .25) 0, transparent 40%),
        #09080a;
    background-attachment: fixed;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stApp"] :is(h1, h2, h3, p, li, label, button, input, th, td) {
    font-family: 'Poppins', sans-serif;
}
[data-testid="stApp"] h1 { font-size: 2rem; padding-bottom: .2rem; }
[data-testid="stApp"] h2 { font-size: 1.5rem; }
[data-testid="stApp"] h3 { font-size: 1.15rem; }

/* Bingkai utama */
[data-testid="stMainBlockContainer"] {
    max-width: 1240px;
    margin: 1.5rem auto;
    padding: 1.75rem;
    border-radius: 26px;
    background: linear-gradient(150deg, #3b353c 0%, #29252b 45%, #332a33 100%);
    border: 1px solid #4a414b;
    box-shadow: 0 24px 70px rgba(0, 0, 0, .55);
}

/* Menu di sisi kiri */
.st-key-menu [data-testid="stTabs"] > div { display: flex; flex-direction: row; gap: 1.25rem; }
.st-key-menu [role="tablist"] {
    flex: 0 0 210px; flex-direction: column; gap: .35rem;
    align-self: flex-start; position: sticky; top: 4rem; height: auto;
    padding: 1.2rem .7rem; border-radius: 22px; overflow: visible; background: #0d0b0e;
}
.st-key-menu [role="tablist"]::before {
    content: "🎬 CineMatch"; font: 600 1.15rem 'Poppins', sans-serif;
    color: #fff; padding: 0 .7rem .9rem;
}
.st-key-menu [role="tablist"]::after, .st-key-menu .react-aria-SelectionIndicator { display: none; }
.st-key-menu [role="tab"] {
    justify-content: flex-start; width: 100%; height: auto;
    padding: .6rem .8rem; margin: 0; border-radius: 12px;
}
.st-key-menu [role="tab"][data-selected="true"] {
    background: linear-gradient(90deg, #8d6a83 0%, #3a2b37 60%, #140f14 100%);
}
.st-key-menu [role="tab"] p { color: #e9e2e8; }
.st-key-menu [role="tabpanel"] { flex: 1; min-width: 0; }

@media (max-width: 800px) {
    .st-key-menu [data-testid="stTabs"] > div { flex-direction: column; }
    .st-key-menu [role="tablist"] { position: static; flex-basis: auto; }
}

/* Kartu hitam bergaris tipis */
[class*="st-key-kartu_"], [class*="st-key-rekom_"], [data-testid="stMetric"],
[data-testid="stExpander"] details, [data-testid="stTable"] {
    background: #100d11;
    border: 1px solid #3f3541;
    border-radius: 18px;
}
[data-testid="stMetric"] { padding: .9rem 1.1rem; }
[data-testid="stTable"] { padding: .4rem; }

/* Kartu film: tinggi selalu sama */
[class*="st-key-kartu_"] { height: 190px; overflow: hidden; justify-content: space-between; }
.judul-film {
    height: 3em; line-height: 1.5; font-weight: 600; font-size: .92rem; overflow: hidden;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
}
.genre-film { font-size: .78rem; color: #a99fab; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* Kartu rekomendasi: bagian judul dan genre setinggi sama */
.judul-rekom {
    height: 2.8em; line-height: 1.4; font-weight: 600; font-size: 1.15rem; overflow: hidden;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
}
.genre-rekom { height: 3.6rem; overflow: hidden; }

.judul-film, .genre-film, .judul-rekom, .chip { font-family: 'Poppins', sans-serif; }

/* Tombol pil */
[data-testid="stButton"] button {
    border-radius: 999px; background: #0d0b0e; border: 1px solid #cfc6ce;
    padding-inline: 1.1rem; white-space: nowrap;
}
[data-testid="stButton"] button:hover { background: #4a3346; border-color: #b87ba6; }

/* Sampul dan label genre */
.sampul {
    height: 110px; border-radius: 14px; display: flex; align-items: center; justify-content: center;
    font-size: 2.6rem; font-weight: 700; color: #fff;
}
.sampul-1 { background: radial-gradient(circle at 50% 120%, #e8bfda, #7d5273 45%, #1d141c); }
.sampul-2 { background: radial-gradient(circle at 15% 110%, #c99abb, #5c3d56 45%, #1d141c); }
.sampul-3 { background: radial-gradient(circle at 85% 110%, #a98aa0, #4a3646 45%, #1d141c); }
.chip {
    display: inline-block; margin: 0 .3rem .3rem 0; padding: .1rem .7rem; border-radius: 999px;
    border: 1px solid #6b5c6d; font-size: .75rem; color: #e9e2e8;
}
</style>
"""


def pasang_gaya():
    st.html(CSS)


def sampul(judul, peringkat):
    """Sampul buatan sendiri: huruf pertama judul di atas gradasi warna."""
    huruf = judul.removeprefix("The ")[:1].upper()
    st.markdown(f'<div class="sampul sampul-{peringkat}">{escape(huruf)}</div>', unsafe_allow_html=True)


def chip(daftar):
    """Deretan label kecil berbentuk pil."""
    isi = "".join(f'<span class="chip">{escape(x)}</span>' for x in daftar)
    st.markdown(isi, unsafe_allow_html=True)


def judul_kartu(judul, genre):
    """Isi kartu film dengan tinggi tetap. Judul panjang dipotong, lengkapnya muncul saat disorot."""
    st.markdown(f'<div class="judul-film" title="{escape(judul)}">{escape(judul)}</div>'
                f'<div class="genre-film">{escape(genre)}</div>', unsafe_allow_html=True)


def judul_rekomendasi(judul, genre):
    """Judul dan genre pada kartu rekomendasi, dengan tinggi tetap."""
    isi = "".join(f'<span class="chip">{escape(x)}</span>' for x in genre)
    st.markdown(f'<div class="judul-rekom" title="{escape(judul)}">{escape(judul)}</div>'
                f'<div class="genre-rekom">{isi}</div>', unsafe_allow_html=True)
