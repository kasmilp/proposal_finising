# 04. CUSUM Dua Arah — Barisan S↓/S↑, Ambang, dan Transisi

> **Subbab proposal:** 1.2.6 (QCD/ARL), 1.2.7 (CUSUM dua arah), 1.2.8
> (histeresis asimetris), 1.2.9 (biaya keputusan), 1.2.10 (integrasi)

## 1. Aturan pembaruan (per siklus, per jalur)

Dua statistik terpisah — inilah arti "dua arah":

```
status SEHAT:      S↓ ← max(0, S↓ + ℓ(b))          # akumulasi bukti degradasi
                   jika S↓ ≥ h↓  → status = DIEVAKUASI; reset S↓=S↑=0

status DIEVAKUASI: S↑ ← max(0, S↑ − ℓ(b))          # akumulasi bukti pemulihan
                   jika S↑ ≥ h↑  → status = SEHAT;     reset S↓=S↑=0
```

- Lantai nol (`max(0, …)`) mencegah bukti lama menumpuk tanpa batas (Page, 1954).
- `ℓ < 0` pada siklus sehat membuat S↓ turun (defensif), dan `−ℓ > 0` membuat
  S↑ naik ketika status DIEVAKUASI — arah cermin persis.
- Reset saat transisi = "bukti lama tidak relevan lagi untuk sisi berikutnya".
- **Asimetri:** `h↑ = asym × h↓`, default **4×** — mengikuti studi pendahuluan
  (13 Nov 2026): CUSUM dengan h↑ = 4 h↓ menurunkan E ke 0,26% dengan 1,6
  perubahan status/jam (vs 12,8/jam CUSUM simetris).

## 2. Contoh jendela nyata (CSV run kanonik, ether1-ISP-A)

Ambang jalur ini: `h↓ = 16,5`, `h↑ = 66,0` (hasil sapuan, lihat §3).

| ts_utc (2026-11-17) | b | ℓ | S↓ | S↑ | status D | status B (k=3) |
|---|---:|---:|---:|---:|---|---|
| 13:22:42 … 13:22:54 | 0 | −1,151 | 0 | 0 | SEHAT | SEHAT |
| 13:23:00 | 1 | +2,838 | 2,84 | 0 | SEHAT | SEHAT |
| 13:23:06 | 1 | +2,838 | 5,68 | 0 | SEHAT | SEHAT |
| 13:23:12 | 2 | +6,826 | 12,50 | 0 | SEHAT | **DIEVAKUASI** (3 buruk berturut) |
| 13:23:18 | 2 | +6,826 | 19,33 ≥ 16,5 → reset | 0 | **DIEVAKUASI** | DIEVAKUASI |
| 13:23:24 | 2 | +6,826 | 0 | 0 (ℓ>0 → S↑ tak naik) | DIEVAKUASI | DIEVAKUASI |
| 13:23:30 | 0 | −1,151 | 0 | 1,15 | DIEVAKUASI | DIEVAKUASI |
| 13:23:36 | 0 | −1,151 | 0 | 2,30 | DIEVAKUASI | DIEVAKUASI |

Dua pelajaran langsung dari angka nyata ini:

1. **B (hitungan) bereaksi lebih cepat** (13:23:12) karena ia tidak menimbang
   kekuatan bukti — tetapi inilah yang membuat B berganti 42 kali dalam 19,89
   jam (F = 2,11/jam) sementara D hanya 31 kali (F = 1,56/jam).
2. **Pemulihan D jauh lebih sabar:** dari siklus 13:23:30, C cukup 16,5/1,151 ≈
   15 siklus sehat (≈90 detik) untuk pulih, D butuh 66/1,151 ≈ 57 siklus
   (≈342 detik) — **3,8× lebih lama**. Inilah asimetri yang menaikkan U
   (kapasitas tertahan) namun menurunkan E dan F — lihat 05.

## 3. Pemilihan h↓: sapuan ARL pada jendela kalibrasi

`h↓` tidak ditetapkan sembarang: pada 1500 siklus pertama jalur (dianggap
normal), tiap kandidat h dijalankan satu arah dan **ARL terukur** = rata-rata
panjang run sampai alarm palsu. Kandidat terkecil yang memenuhi
`--target-arl 720` menang.

Sapuan nyata (ether2-ISP-B, jendela 1500 siklus):

| h | 1,0 | 3,0 | 4,5 | … | **10,0** |
|---|---:|---:|---:|---|---:|
| ARL | 31,2 | 107,5 | 134,4 | naik eksponensial | **1.075 ≥ 720 ✓** |
| alarm | 45 | 10 | 8 | | 1 (atau sedikit) |

Hasil per jalur (run kanonik):

| Jalur | h↓ | h↑ (=4×) | ARL terukur | Catatan |
|---|---:|---:|---:|---|
| ether1-ISP-A | 16,5 | 66,0 | `null` (0 alarm di jendela) | lolos karena arl tak hingga ≥ target — **konservatif** (lihat 06) |
| ether2-ISP-B | 10,0 | 40,0 | 1.075 | sapuan terukur penuh |
| ether3-ISP-C | 6,0 | 24,0 | `null` | jalur sangat bersih (q0 = 0,0013) |

Hubungan klasik yang mendasari sapuan ini (Lorden, 1971; Xie dkk., 2021):
ARL tumbuh **eksponensial** terhadap h, sedangkan tunda deteksi tumbuh
**linear** — trade-off inti QCD yang di proposal diarahkan ke biaya:
h↓ ↔ biaya salah + penundaan; h↑ ↔ biaya pemulihan keliru + headroom.

## 4. Empat kebijakan pada siklus yang sama (replay)

`run_policies` menjalankan A/B/C/D pada **deret siklus identik** — persis
semantik replay offline proposal (2.3.3): perbedaan hanya berasal dari aturan
keputusan, bukan dari masukan.

| ID | Aturan | Parameter run kanonik |
|---|---|---|
| A | selalu SEHAT (PCC statis) | rasio tetap, tanpa deteksi |
| B | k-sampel buruk/baik berturut → pindah | `k = 3` (≈18 detik buruk) |
| C | CUSUM dua arah **simetris** | `h↑ = h↓` (h↓ dari sapuan) |
| D | CUSUM dua arah **asimetris** | `h↑ = 4 × h↓` — **usulan** |

## 5. Catatan implementasi yang sering salah

1. **Transisi dicatat sebagai indeks siklus**, bukan posisi dalam daftar
   transisi — kalau tertukar, tunda deteksi dan alarm palsu salah semua
   (bug ini pernah ada di mesin dan diperbaiki; lihat 06 §4).
2. Reset kedua statistik saat transisi — tanpa reset, S↓ sisa dari sebelum
   evakuasi langsung memicu alarm berikutnya.
3. Kebijakan B tidak boleh memakai ℓ; ia memakai `link_bad` murni — jika B
   diberi LLR, pembanding kehilangan maknanya sebagai "praktik failover umum".

## Cek pemahaman

1. Berapa siklus sehat yang dibutuhkan C vs D untuk pulih pada angka §2, dan
   mengapa itu membuat U_D > U_C?
2. Mengapa sapuan ARL memilih h kecil pertama yang memenuhi target, bukan h
   dengan ARL terbesar?
3. Apa fungsi reset `S↓=S↑=0` ketika status berubah?