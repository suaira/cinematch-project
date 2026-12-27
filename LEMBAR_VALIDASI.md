# Lembar Validasi Hitung Manual — CineMatch

Nama: Rafif Ihsan (2555301162), Zulfika Madinatul Ilmi (2555301210) · Kelas: 2 TI A · Tanggal: …………

Data: `data/matriks_kecil.csv` (8 pengguna × 10 film), pengguna yang dihitung: **U1**.

Kolom **Program** berasal dari kode. Isi kolom **Manual** dari hitunganmu sendiri (tulis tangan atau kalkulator), lalu bandingkan. Selisih kecil (±0,001) wajar karena pembulatan.

> Lembar ini disusun dengan bantuan AI. Catat di log prompt AI, dan hitung ulang sendiri setiap angkanya.

## 1. Matriks rating R (ordo 8 × 10)

| | Aladdin | Lion King | Shrek | Terminator 2 | Matrix | LOTR 1 | Gladiator | Forrest Gump | Sixth Sense | Titanic |
|---|---|---|---|---|---|---|---|---|---|---|
| U1 | 3 | 3 | – | 5 | 4 | – | 3 | 2 | 4 | – |
| U2 | 4 | 4 | – | 5 | 3 | – | 5 | – | 3 | 4 |
| U3 | – | – | 4 | 4 | 5 | 5 | 2 | – | 3 | 2 |
| U4 | 4 | 4 | 4 | – | 3 | 2 | – | 5 | – | 5 |
| U5 | – | 4 | – | 3 | 5 | 2 | 3 | 5 | 1 | – |
| U6 | 4 | 2 | – | 5 | 4 | – | – | 5 | 2 | 5 |
| U7 | – | – | 4 | 4 | 4 | – | 3 | 5 | 2 | – |
| U8 | – | – | 4 | 4 | 5 | 5 | 1 | 5 | 2 | – |

## 2. Cosine similarity U1 dengan pengguna lain

`cos(u, v) = (u · v) / (‖u‖ ‖v‖)`, hanya dari film yang dinilai keduanya.

| Pasangan | u · v | ‖u‖ | ‖v‖ | Program | Manual |
|---|---|---|---|---|---|
| U1 – U2 | 88 | √84 | √100 | 0.9602 | ………… |
| U1 – U3 | 58 | √66 | √54 | 0.9715 | ………… |
| U1 – U4 | 46 | √38 | √66 | 0.9185 | ………… |
| U1 – U5 | 70 | √79 | √85 | 0.8542 | ………… |
| U1 – U6 | 77 | √79 | √90 | 0.9132 | ………… |
| U1 – U7 | 63 | √70 | √70 | 0.9000 | ………… |
| U1 – U8 | 61 | √70 | √71 | 0.8653 | ………… |

## 3. x₁: perkiraan rating (rata-rata berbobot kemiripan)

`x₁ = Σ(kemiripan × rating) / Σ kemiripan`, dari pengguna yang sudah menilai film itu. Pakai kemiripan 4 desimal.

**Shrek** (penilai: U3, U4, U7, U8)

- Pembilang: 0.9715×4 + 0.9185×4 + 0.9000×4 + 0.8653×4 = 14.6214
- Penyebut: 0.9715 + 0.9185 + 0.9000 + 0.8653 = 3.6553
- Program: **4.000** · Manual: …………

**LOTR 1** (penilai: U3, U4, U5, U8)

- Pembilang: 0.9715×5 + 0.9185×2 + 0.8542×2 + 0.8653×5 = 12.7296
- Penyebut: 0.9715 + 0.9185 + 0.8542 + 0.8653 = 3.6096
- Program: **3.527** · Manual: …………

**Titanic** (penilai: U2, U3, U4, U6)

- Pembilang: 0.9602×4 + 0.9715×2 + 0.9185×5 + 0.9132×5 = 14.9423
- Penyebut: 0.9602 + 0.9715 + 0.9185 + 0.9132 = 3.7634
- Program: **3.970** · Manual: …………

## 4. x₂: kecocokan genre

Rata-rata bintang U1 per genre. Genre yang belum pernah dinilai diberi **2,5** (asumsi).

| Genre | Film yang dinilai U1 | Rata-rata | Manual |
|---|---|---|---|
| Adventure | Aladdin (3), Lion King (3), Gladiator (3) | 3.000 | ………… |
| Animation | Aladdin (3), Lion King (3) | 3.000 | ………… |
| Children | Aladdin (3), Lion King (3) | 3.000 | ………… |
| Comedy | Aladdin (3), Forrest Gump (2) | 2.500 | ………… |
| Drama | Lion King (3), Gladiator (3), Forrest Gump (2), Sixth Sense (4) | 3.000 | ………… |
| Fantasy | belum ada | 2,5 (netral) | ………… |
| Romance | Forrest Gump (2) | 2.000 | ………… |

| Film | Hitungan | Program | Manual |
|---|---|---|---|
| Shrek | (3.000 + 3.000 + 3.000 + 2.500 + 2.500 + 2.000) / 6 | 2.667 | ………… |
| LOTR 1 | (3.000 + 2.500) / 2 | 2.750 | ………… |
| Titanic | (3.000 + 2.000) / 2 | 2.500 | ………… |

## 5. x₃: popularitas

`x₃ = 5 × jumlah penilai / jumlah terbanyak (329)`

| Film | Hitungan | Program | Manual |
|---|---|---|---|
| Shrek | 5 × 170 / 329 | 2.584 | ………… |
| LOTR 1 | 5 × 198 / 329 | 3.009 | ………… |
| Titanic | 5 × 140 / 329 | 2.128 | ………… |

## 6. SPL bobot: A·w = b

Tiga film acuan dan skornya adalah **contoh buatan (asumsi)**, bukan dari dataset.

```
[5 4 3] [w₁]   [4.3]
[3 5 2] [w₂] = [3.4]
[4 2 5] [w₃]   [3.6]
```

### Determinan (ekspansi baris 1)

```
det(A) = 5(5·5 − 2·2) − 4(3·5 − 2·4) + 3(3·2 − 5·4)
       = 105 − 28 − 42 = 35
```

det(A) ≠ 0, jadi solusinya tunggal. Manual: …………

### OBE

Urutan operasi di sini dipilih agar mudah dihitung tangan. Urutan di program berbeda (pivot dijadikan 1 dulu), hasilnya sama.

```
Awal:              [5  4  3 | 4.3]
                   [3  5  2 | 3.4]
                   [4  2  5 | 3.6]

B2 = 5·B2 − 3·B1:  [0 13  1 | 4.1]
B3 = 5·B3 − 4·B1:  [0 −6 13 | 0.8]
B3 = 13·B3 + 6·B2: [0  0 175 | 35]

175·w₃ = 35                    →  w₃ = 0.2
13·w₂ + 0.2 = 4.1              →  w₂ = 0.3
5·w₁ + 4(0.3) + 3(0.2) = 4.3   →  w₁ = 0.5
```

Program: w = (0.5, 0.3, 0.2) · Manual: …………

### Kasus singular

Kalau film C diganti menjadi salinan kriteria film A (`5 4 3`), maka det(A) = 0:

- skor 3.6: B3 − B1 = `0 0 0 | −0.7` → tidak ada solusi.
- skor 4.3: B3 − B1 = `0 0 0 | 0` → tak hingga banyak solusi.

## 7. Skor akhir: transformasi linear skor = F·w

| Film | 0.5·x₁ + 0.3·x₂ + 0.2·x₃ | Program | Manual |
|---|---|---|---|
| Shrek | 0.5(4.000) + 0.3(2.667) + 0.2(2.584) | **3.317** | ………… |
| LOTR 1 | 0.5(3.527) + 0.3(2.750) + 0.2(3.009) | **3.190** | ………… |
| Titanic | 0.5(3.970) + 0.3(2.500) + 0.2(2.128) | **3.161** | ………… |

Urutan rekomendasi U1: **Shrek, LOTR 1, Titanic**.

## 8. Nilai dan vektor eigen (contoh kecil 2 × 2)

Matriks kemiripan U1 dan U4: `S = [[1, 0.9185], [0.9185, 1]]`

```
det(S − λI) = (1 − λ)² − 0.9185² = 0
λ = 1 ± 0.9185   →   λ₁ = 1.9185,  λ₂ = 0.0815

Untuk λ₁: (S − λ₁I)v = 0  →  v₁ = v₂  →  v = (0.7071, 0.7071)
```

| | Program (power iteration) | Manual |
|---|---|---|
| λ terbesar | 1.9185 | ………… |
| vektor eigen | (0.7071, 0.7071) | ………… |

Contoh 2 × 2 ini untuk hitung manual. Tab Eksplorasi memakai cara yang sama pada matriks 8 pengguna.

## Kesimpulan

Cocok / tidak cocok: …………

Catatan: …………
