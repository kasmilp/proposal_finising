# 03. Kalibrasi Model Observasi — Pola menjadi LLR

> **Subbab proposal:** 1.2.7 (LLR), tabel 6 (ℓ(11), ℓ(lainnya)), 2.3.3
> (kalibrasi dari jendela berlabel), 1.2.10 (model observasi multi-target)

## 1. Masalah yang dijawab

Probe menghasilkan **pola biner** per siklus (b buruk dari M target), bukan
angka kualitas kontinu. CUSUM butuh skor log-likelihood per siklus. Model
observasi orde-pertama yang dipakai: kedua mode dikalibrasi sebagai proses
Bernoulli per target —

- **mode normal (sehat):** probabilitas bit buruk = `q0`,
- **mode terdegradasi:** probabilitas bit buruk = `q1`,

sehingga untuk pola dengan `b` bit buruk dari M:

```
ℓ(b) = b·ln(q1/(1−q1)) + (M−b)·ln((1−q1)/q1)
     − [ b·ln(q0/(1−q0)) + (M−b)·ln((1−q0)/q0) ]
     = bern(b, q1) − bern(b, q0)          # bern = b·ln q + (M−b)·ln(1−q)
```

## 2. Dua kalibrasi, dua jendela

| | Dari mana | Argumen | Run kanonik (ether1) |
|---|---|---|---|
| `q0` | **jendela kalibrasi awal** (`--calib 1500` siklus pertama, dianggap normal) | `--calib` | 0,0147 (172 dari 22.074 pasang target buruk) |
| `q1` | **siklus berat** di seluruh file (penanda: loss ≥ 50% atau RTT > median + 100 ms) | `--heavy-rtt-margin`, `--heavy-loss` | 0,4457 atas 185 siklus berat |

Jika siklus berat < 5, fallback: rata-rata fraksi buruk pada decile terburuk.
Penjaga: `q1 ≥ q0 + 0,05` dan `q0 ≤ 0,95` — tanpa pemisahan ini, seluruh ℓ ≈ 0
dan deteksi mati diam-diam (kasus `q0 = q1` tidak pernah lolos diam-diam).

## 3. Tabel LLR nyata (run kanonik, M = 2)

| Jalur | q0 | q1 | ℓ(b=0) | ℓ(b=1) | ℓ(b=2) |
|---|---:|---:|---:|---:|---:|
| ether1-ISP-A | 0,0147 | 0,4457 | **−1,151** | **+2,838** | **+6,826** |
| ether2-ISP-B | 0,0164 | 0,4766 | −1,262 | +2,741 | +6,744 |
| ether3-ISP-C | 0,0013 | 0,9765 | −7,501 | +2,844 | +13,189 |

Cara membaca: satu siklus dengan satu target buruk menambah bukti degradasi
**+2,84**; siklus sehat justru **mengurangi** −1,15 (itulah mengapa S↓ punya
lantai nol — bukti lama tidak menumpuk tanpa batas, Page 1954).

Jalur ether3 punya q0 sangat kecil (nyaris tak pernah buruk di jendela
kalibrasi) sehingga ℓ(b=0) sangat negatif (−7,5): satu siklus sehat
menghapus bukti hampir seluruhnya — perilaku yang tepat untuk jalur yang biasanya
bersih.

## 4. Mode `dua` (ℓ(11) dan ℓ(lainnya)) — padanan proposal

Proposal (tabel 6) memakai **dua nilai**: `ℓ(11)` bila kedua target buruk, dan
`ℓ(lainnya)` untuk semua pola lain. Jalankan dengan `--llr-mode dua`:

```
ℓ(11)     = bern(2, q1) − bern(2, q0)      # = ℓ(b=2)
ℓ(lainnya) = bern(1, q1) − bern(1, q0)     # = ℓ(b=1)
```

Mode `pola` (default) menghitung `ℓ(b=0)` terpisah — lebih ekspresif, tetapi
**bukan** syarat kebaruan; keduanya adalah orde-pertama. Yang menentukan
kebaruan adalah **asimetri ambang** (04), bukan bentuk ℓ.

## 5. Mengapa LLR per jalur, bukan global

Setiap WAN punya baseline berbeda (ether3 bersih, ether2 paling bervariasi:
q0 0,0164 dengan 18 episode). Kalibrasi per-interface membuat ambang dan ℓ
sebanding dengan "kebiasaan" jalur itu. Konsekuensi: `h↓` final berbeda per
jalur (04) — ini konsisten dengan proposal yang menurunkan ambang dari biaya
+ headroom per jalur, bukan satu angka global.

## 6. Kaitan ke biaya (arah yang sama dengan proposal 1.2.9)

Di sini `h↓` dipilih lewat **sapuan ARL** (04) — pendekatan statistik klasik
(Lorden). Proposal memilih jalan setahap lagi: `h↓` diturunkan dari biaya
keputusan salah (`C_salah`, laju koneksi λ, umur L) dan `h↑` dari biaya
tunda + headroom H. Keduanya memakai ℓ(b) yang sama; yang berbeda adalah
sumber angkanya. Sapuan ARL pada data baseline adalah **bahan baku** untuk
mengkalibrasi parameter biaya (berapa ARL yang "murah" pada lokasi ini).

## Cek pemahaman

1. Mengapa q1 diestimasi dari siklus berat, bukan dari jendela kalibrasi?
2. Apa yang terjadi bila q0 = q1 (tanpa penjaga)?
3. Mode `dua` mengabaikan pola `b=0` vs `b=1` — kapan itu merugikan?