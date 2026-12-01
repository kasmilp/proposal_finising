# 02. Praproses — Dari Sampel Probe ke Pola Biner per Siklus

> **Subbab proposal:** 1.2.1 (definisi buruk: median bergulir + 30 ms), 2.5
> (model observasi M target), 1.2.10 (siklus Δt)

## 1. Urutan transformasi

```
sampel probe (2 s)  →  buruk/netral per sampel  →  bit per target per siklus
                      median bergulir 900 s        b = Σ bit  (0..M)
                                                   link_bad = (b ≥ 1)
```

## 2. Median RTT bergulir (bukan rata-rata file)

Aturan proposal: sampel **buruk** bila paket hilang **atau** RTT melampaui
**median bergulirnya lebih dari 30 ms**. Median (bukan mean) dipilih karena
lonjakan Starlink mencapai ratusan ms dan akan menaikkan mean sehingga ambang
ikut naik — deteksi jadi buta terhadap lonjakan itu sendiri.

Implementasi (`RollingRTT`): deque waktu + daftar terurut (`bisect`), jendela
`--median-window 900` detik. Pada probe 2 s → ±450 sampel per (interface,
target); median dihitung ulang tiap sampel, O(log n) insort.

Sampel pertama (jendela kosong) dan sampel `success=true` tanpa `rtt_ms`
dinetralkan (`bad=False`) — bukan `True` — supaya awal rekaman tidak memicu
alarma palsu massal.

## 3. Aturan buruk vs penanda berat (dua ambang berbeda, dua tujuan)

| | Aturan **buruk** | Penanda **berat** |
|---|---|---|
| Syarat | `success=false` ATAU `rtt > median + 30 ms` | `loss ≥ 50%` ATAU `rtt > median + 100 ms` |
| Dipakai untuk | bit pola → LLR → CUSUM (keputusan) | estimasi q1 saja (kalibrasi) |
| Argumen | `--rtt-margin 30` | `--heavy-rtt-margin 100`, `--heavy-loss 50` |

Memisahkan keduanya penting: jika q1 diestimasi memakai aturan yang sama dengan
q0, mode "terdegradasi" akan terlalu mirip dengan mode "normal" dan LLR ≈ 0.
Penanda berat menangkap **episode jelas** (mis. 185 siklus berat pada
ether1-ISP-A di run kanonik) tanpa memakai ambang keputusan.

## 4. Agregasi ke siklus Δt = 6 detik

Kolektor mengirim ping **berurutan** antar interface (bukan serentak). Dengan
Δt = 6 s = 3× `probe_interval` (2 s), tiap target punya ±3 sampel per siklus,
sehingga urutan pengiriman tidak menentukan hasil siklus.

Pola per siklus (run kanonik, M = 2):

| b | Makna | Jumlah di 11.719 siklus ether1 |
|---:|---|---|
| 0 | kedua target sehat | mayoritas (q0 = 0,0147 → ±172 siklus "buruk parsial") |
| 1 | satu target buruk | sedang |
| 2 | kedua target buruk | 185 siklus berat (campuran b=2 & penanda berat) |

Bit per target = `sum(buruk) * 2 >= len(sampel)` — target dianggap buruk bila
**≥ separuh** sampelnya di siklus itu buruk ( mayoritas ), sehingga satu
sampel hilang tunggal di tengah siklus sehat tidak langsung membalik bit.

`link_bad` (untuk metrik E dan kebijakan B) = `b ≥ 1` — jalur dianggap
terdegradasi bila **minimal satu** targetnya buruk (M = 2 target berbagi
jalur yang sama; keduanya adalah pengukur satu WAN).

## 5. Sampel hilang dan siklus kosong

| Situasi | Perlakuan |
|---|---|
| Baris JSON rusak (`JSONDecodeError`) | dilewati, dihitung di `terbaca − terpakai` |
| Interface tidak di filter | dilewati |
| Target tidak mengirim sampel dalam siklus | bit target tidak dibentuk; `pairs = len(bits)` menyesuaikan → b dihitung terhadap target yang ada |
| Seluruh siklus kosong (router reboot) | slot tidak muncul di `sorted(cycles[iface])` → celah waktu terlihat di kolom `ts_utc` CSV; deteksi tidak "menyambung" dua segmen yang jauh karena statistik CUSUM direset hanya oleh transisi, dan celah > Δt wajib diperlakukan sebagai batas segmen saat menganalisis (lihat 06) |

## 6. Keluaran tahap ini (kolom CSV)

`hasil/<stem>_per_siklus.csv`:

```
ts_utc, interface, M, b, buruk, llr, S_down_D, S_up_D, status_D, status_C, status_B, status_A
2026-11-17T13:23:00+00:00, ether1-ISP-A, 2, 1, 1, 2.8375, 2.8375, 0.0, SEHAT, SEHAT, SEHAT, SEHAT
```

Satu baris = satu siklus satu jalur — inilah "data yang dihasilkan CUSUM dua
arah" yang dibahas di 04 dan 05.

## Cek pemahaman

1. Mengapa bit target memakai ambang mayoritas, bukan "ada satu sampel buruk"?
2. Apa yang terjadi pada deteksi bila jendela median diset 0 (siklus pertama)?
3. Bedakan `b`, `link_bad`, dan `heavy` — masing-masing dipakai di tahap mana?