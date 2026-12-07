# 04. Bedah Rumus R8: Peta Aksi Sadar-SRLG & Kuantisasi Hash Minimal-Remap

> **Sumber di proposal:** Subbab 2.5.5 (*Peta Aksi dan Keputusan Rasio PCC*) & Kontribusi K3.

---

## Mengapa Status Jalur Tidak Langsung Diubah Jadi "Putus/Pindah Total"?

Misalkan CUSUM baru saja memutuskan `Starlink A = DIEVAKUASI`. Ada **dua kesalahan fatal** yang sering dilakukan sistem pembagian beban biasa:
1. **Salah tujuan evakuasi (buta SRLG):** memindahkan beban Starlink A ke **Starlink B**. Padahal data lapangan Desa Waeura membuktikan korelasi degradasi Starlink A dan B sangat tinggi ($0{,}57\text{–}0{,}78$ — peluang jatuh bersamaan $\approx 86\times$ peluang dasarnya!). Memindah beban A ke B sama saja mengirim pelanggan ke jalur yang juga sedang atau akan terganggu.
2. **Salah cara mengubah hash (rehash total):** mengubah seluruh aturan pembagian bucket secara serampangan, sehingga koneksi baru milik pelanggan yang seharusnya tetap stabil di FO atau Starlink B ikut terguncang berpindah-pindah jalur (*flapping* / $F$ tinggi).

**Solusi Usulan (K3):** menggabungkan **Peta Aksi Sadar-SRLG** dengan **Kuantisasi Hash Minimal-Remap (R8)**, yang hanya dijalankan **ketika terjadi transisi status** (berbasis kejadian, bukan setiap 6 detik!).

---

## Bagian 1 — Tiga Aturan Peta Aksi Sadar-SRLG (Status → Bobot Target $w$)

Dari bobot nominal $w_0 = (w_{\text{FO}},\, w_{\text{SL-A}},\, w_{\text{SL-B}})$ (misalnya $1/3 : 1/3 : 1/3$ atau sebanding kapasitas kontrak), peta aksi menghitung bobot target baru $w$:

| # | Kondisi Status 3 Jalur | Aturan Pengalihan Porsi | Alasan Teknis |
|---|---|---|---|
| **Aturan 1** | **Salah satu Starlink `DIEVAKUASI`** (FO `SEHAT`) | Porsi Starlink yang dievakuasi dialihkan **100% ke FO**, bukan ke Starlink lainnya | SRLG: Starlink A & B berbagi cuaca & konstelasi satelit yang sama |
| **Aturan 2** | **FO `DIEVAKUASI`** (Starlink `SEHAT`) | Porsi FO dibagi **proporsional** ke jalur Starlink yang berstatus `SEHAT` | FO adalah jalur terestrial kabel — tidak berbagi risiko (SRLG) dengan satelit LEO |
| **Aturan 3** | **Semua jalur `DIEVAKUASI` serentak** | **Pertahankan bobot nominal** $w = w_0$ | Tidak ada jalur sehat tujuan evakuasi; memaksa pemindahan hanya menambah gangguan |

### Contoh Numerik Bobot Target $w$ (Nominal $w_0 = (1/3,\; 1/3,\; 1/3)$)

| Skenario Status `(FO, SL-A, SL-B)` | Bobot Target $w = (w_{\text{FO}}, w_{\text{SL-A}}, w_{\text{SL-B}})$ | Penjelasan |
|---|---|---|
| `(SEHAT, SEHAT, SEHAT)` | $(1/3,\; 1/3,\; 1/3)$ | Kondisi normal |
| `(SEHAT, DIEVAKUASI, SEHAT)` | **$(2/3,\; 0,\; 1/3)$** | Aturan 1: porsi $1/3$ milik SL-A pindah ke FO (SL-B tetap $1/3$) |
| `(SEHAT, DIEVAKUASI, DIEVAKUASI)` | **$(1,\; 0,\; 0)$** | Aturan 1: kedua Starlink buruk → 100% ke FO |
| `(DIEVAKUASI, SEHAT, SEHAT)` | **$(0,\; 1/2,\; 1/2)$** | Aturan 2: porsi FO dibagi merata ke SL-A dan SL-B |
| `(DIEVAKUASI, DIEVAKUASI, DIEVAKUASI)` | **$(1/3,\; 1/3,\; 1/3)$** | Aturan 3: semua buruk → pertahankan nominal |

---

## R8 — Kuantisasi Bobot & Optimasi Minimal-Remap

### Rumus (Subbab 2.5.5 `proposal_baru.docx`)
$$n_i = Q_N(w_i), \qquad \sum_{i} n_i = N$$
$$m(t) = \arg\min_{m:\;|m^{-1}(i)| = n_i} \;\sum_{j=1}^{N} \mathbf{1}\!\left\{m_j \neq m_j(t^-)\right\}$$

### Pengertian Tiap Bagian Rumus (Jangan Takut Melihat Simbol $\arg\min$!)
- **$N$**: jumlah **kelompok hash (bucket)** pada pembagi beban (di PCC MikroTik berupa `per-connection-classifier=N/0`, `N/1`, ..., `N/(N-1)`).
- **$n_i = Q_N(w_i)$**: **kuantisasi** — membulatkan bobot pecahan kontinu $w_i$ menjadi jumlah bucket bilangan bulat $n_i$ sehingga totalnya tepat $N$. Contoh: jika $w_{\text{FO}} = 2/3$ dan $N = 3$, maka $n_{\text{FO}} = 2$ bucket.
- **$m(t^-)$**: peta bucket **lama** sebelum transisi, yaitu daftar tujuan WAN untuk setiap bucket $j = 1, \dots, N$.
- **$m(t)$**: peta bucket **baru** yang kita pilih.
- **Kendala $|m^{-1}(i)| = n_i$**: artinya jumlah bucket yang menunjuk ke jalur $i$ pada peta baru **harus tepat sama dengan $n_i$**.
- **$\sum_{j=1}^{N} \mathbf{1}\{m_j \neq m_j(t^-)\}$**: menghitung **berapa banyak bucket yang berubah tujuannya** dibanding peta lama.
- **$\arg\min$**: artinya *"pilihlah susunan peta baru $m(t)$ yang memenuhi kuota $n_i$ sekaligus membuat jumlah bucket yang berubah **SEMINIMAL MUNGKIN**!"*

### Batas Bawah Teoretis Jumlah Bucket Berubah
Jika jalur $i$ sebelumnya punya $c_i$ bucket dan sekarang harus punya $n_i$ bucket, maka jumlah perubahan minimal mutlak yang dapat dicapai adalah:
$$\Delta_{\min} = N - \sum_{i} \min(c_i,\; n_i)$$
Cara mencapainya sangat sederhana: **pertahankan semua bucket pada jalur yang kuotanya tidak berkurang**, dan **ubah HANYA bucket milik jalur yang kuotanya berkurang** untuk mengisi jalur yang kuotanya bertambah!

---

## Contoh Hitung Manual 1 — Kasus $N = 3$ Bucket (Contoh Proposal)

- **Peta lama $m(t^-)$** (rasio nominal $1:1:1$, yaitu $c = (1, 1, 1)$):
  - Bucket `3/0` → `FO`
  - Bucket `3/1` → `SL-A`
  - Bucket `3/2` → `SL-B`

- **Peristiwa:** `SL-A` berubah menjadi `DIEVAKUASI`!
  - Bobot target (Aturan 1): $w = (2/3,\; 0,\; 1/3)$
  - Kuantisasi $N = 3$: $n = (2,\; 0,\; 1)$
  - Batas bawah perubahan minimal: $\Delta_{\min} = 3 - (\min(1,2) + \min(1,0) + \min(1,1)) = 3 - (1 + 0 + 1) = \mathbf{1\text{ bucket}}$!

### Bandingkan Cara Naif vs Minimal-Remap

| Bucket PCC | Peta Lama $m(t^-)$ | Cara Naif (acak/rehash) | **Minimal-Remap $m(t)$** | Berubah? |
|---|---|---|---|---|
| `3/0` | `FO` | `SL-B` *(ikut pindah!)* | **`FO`** *(dipertahankan)* | Tidak (`0`) |
| `3/1` | `SL-A` | `FO` | **`FO`** *(dipindah dari SL-A)* | **Ya (`1`)** |
| `3/2` | `SL-B` | `FO` *(ikut pindah!)* | **`SL-B`** *(dipertahankan)* | Tidak (`0`) |
| **Total berubah** | — | **3 / 3 bucket (100% guncang!)** | **1 / 3 bucket (optimal $\Delta_{\min}=1$)** | — |

---

## Contoh Hitung Manual 2 — Kasus $N = 6$ Bucket (Lebih Halus, Nominal `2:2:2`)

- **Peta lama $m(t^-)$:** `[FO, FO, SL-A, SL-A, SL-B, SL-B]` ($c = (2, 2, 2)$)

1. **Jika `SL-A` dievakuasi** (Aturan 1 → $n = (4, 0, 2)$):
   - $\Delta_{\min} = 6 - (\min(2,4) + \min(2,0) + \min(2,2)) = 6 - (2 + 0 + 2) = \mathbf{2\text{ bucket}}$.
   - Peta baru $m(t)$: `[FO, FO, ` **`FO`, `FO`** `, SL-B, SL-B]` — hanya bucket 3 dan 4 milik SL-A yang diubah ke FO; 4 bucket lainnya **tidak disentuh sama sekali**!
2. **Jika `FO` dievakuasi** (Aturan 2 → porsi FO dibagi rata ke SL-A dan SL-B → $n = (0, 3, 3)$):
   - $\Delta_{\min} = 6 - (\min(2,0) + \min(2,3) + \min(2,3)) = 6 - (0 + 2 + 2) = \mathbf{2\text{ bucket}}$.
   - Peta baru $m(t)$: `[` **`SL-A`, `SL-B`** `, SL-A, SL-A, SL-B, SL-B]` — hanya 2 bucket milik FO yang dibagi ke SL-A dan SL-B!

---

## Realisasi Nyata di Dua Platform (Netral-Vendor)

- **MikroTik RouterOS (PCC):** kontroler mengirim perintah API-SSL **hanya untuk 1 aturan mangle** yang berubah (contoh $N=3$, bucket `3/1` diubah `new-connection-mark` / `routing-mark`-nya dari `to-SL-A` menjadi `to-FO`). Koneksi yang sudah berjalan tetap aman di jalurnya berkat tabel NAT (`connection-state=established,related`).
- **Linux `nftables` (pembanding netral-vendor):** memperbarui tepat entri peta `jhash` / `numgen` untuk indeks bucket yang berubah — membuktikan algoritma **bukan artefak RouterOS**.
