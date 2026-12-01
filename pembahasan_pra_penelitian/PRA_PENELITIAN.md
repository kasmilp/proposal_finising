# Pra Penelitian — Laporan Satu File

> **Tanggal laporan:** 1 Desember 2026
> **Lokasi:** RT/RW Net, Kabupaten Buru — 1 jalur FO (IndiHome) + 2 terminal Starlink LEO
> **Perangkat inti:** MikroTik RB1100AHx4 · RouterOS 7.22.2 · 3 jalur WAN (ether1-ISP-A, ether2-ISP-B, ether3-ISP-C)
> **Relasi ke proposal:** pra-penelitian ini adalah sumber angka studi pendahuluan di subbab 1.1 serta bahan kalibrasi untuk Bab II — seluruh angka di bawah berasal dari data di repo dan dapat direproduksi (§9).

---

## 1. Tujuan dan lingkup

1. **Mengkarakterisasi** kualitas tiga jalur WAN di lokasi nyata (RTT, loss, jitter, korelasi antarjalur, episode degradasi, throughput).
2. **Membangun basis data baseline read-only** dengan kolektor `Kolektor_Baseline/collector.py` (akun read-only; tanpa operasi tulis ke router).
3. **Menguji jalur pengolahan CUSUM dua arah** pada rekaman tersebut secara **replay** — tanpa menyentuh trafik pelanggan — untuk memperoleh parameter awal (q₀/q₁, sapuan ambang h↓/h↑) dan metrik E/U/F.
4. **Menyimpulkan implikasi** bagi desain penelitian utama (Δt, margin ambang, rasio asimetri, urutan validasi).

Di luar lingkup: penulisan keputusan ke router (mode bayangan/aktif = tahap penelitian utama), label insiden cuaca, dan generalisasi ke lokasi lain.

## 2. Cara pengukuran

| Komponen | Spesifikasi terukur |
|---|---|
| Probe | `/ping interface=…` **di router**, tiap **2 detik**, 2 target publik: `1.1.1.1`, `8.8.8.8` (M = 2) |
| Record | JSONL per observasi: `kind` = probe, interface, route, mangle, nat, resource, … |
| Interval lain | interface counter 10 s · route/mangle 60 s · NAT 300 s |
| Perangkat lunak | Python 3.11 · `librouteros 4.2.2` (venv `Kolektor_Baseline/.venv`) · Ubuntu/Windows host |
| Keamanan | akun `read` saja; endpoint `/print` + `/ping` (test); tidak ada `add/set/remove` |

## 3. Data terkumpul (inventaris)

**20 file JSONL · 550 MB · 13 November – 1 Desember 2026.**

| File utama (≥ 5 MB) | Ukuran | Keterangan |
|---|---:|---|
| `…20261117_181759.jsonl` | **143,5 MB** | rekaman terpanjang → run replay kanonik (§5) |
| `…20261126_003135.jsonl` | 78,0 MB | malam panjang |
| `…20261125_002823.jsonl` | 57,7 MB | malam |
| `…20261201_052738.jsonl` | 57,6 MB | terbaru (1 Des) |
| `…20261126_190601.jsonl` | 62,6 MB | malam |
| `…20261130_185345.jsonl` | 49,8 MB | 7,11 jam |
| `…20261127_043559.jsonl` | 48,5 MB | — |
| `…20261125_175422.jsonl` | 30,3 MB | — |
| `…20261113_050431.jsonl` | 15,6 MB | studi pendahuluan 13 Nov (Gambar 10/11) |
| `…20261127_132505.jsonl` | 5,3 MB | — |
| 10 file < 1 MB | ~1,1 MB | uji cepat `--once` |

Laporan analisis: **6 file `report_*.json`** (`analyze_baseline.py`); agregat terakhir
`report_20261119_140603.json`: **211.716 record**, rentang 13 Nov 04:43 – 18 Nov 14:11, gabungan 9 file rekaman.

## 4. Karakterisasi jalur (hasil analisis baseline)

### 4.1 Probe per jalur × target (gabungan 13–18 Nov, n ≈ 32.020 per pasang)

| Interface | Target | Loss | RTT median | RTT p95 | RTT maks | Jitter | ACF lag 15 s |
|---|---|---:|---:|---:|---:|---:|---:|
| ether1-ISP-A | 1.1.1.1 | 0,334% | 46,73 ms | 62,36 | 265,95 | 5,89 | 0,721 |
| ether1-ISP-A | 8.8.8.8 | 0,287% | 59,34 ms | 74,78 | 186,80 | 5,82 | 0,299 |
| ether2-ISP-B | 1.1.1.1 | 0,272% | 46,27 ms | 62,47 | 159,55 | 6,12 | 0,733 |
| ether2-ISP-B | 8.8.8.8 | 0,350% | 59,76 ms | 76,53 | 170,94 | 6,16 | 0,506 |
| ether3-ISP-C | 1.1.1.1 | 0,434% | 46,64 ms | 47,45 | 617,62 | **0,37** | 0,957 |
| ether3-ISP-C | 8.8.8.8 | 0,434% | 45,83 ms | 46,43 | 161,41 | **0,27** | 0,325 |

**Baca:** dua jalur bervariasi (jitter ±6 ms, p95 jauh di atas median, banyak episode pendek) versus satu jalur sangat stabil (jitter 0,3 ms, p95 ≈ median) dengan satu lonjakan ekstrem 617 ms. Karakteristik beda → **kalibrasi q₀/q₁ harus per jalur** (dilakukan di §5).

### 4.2 Korelasi antarjalur (Pearson, RTT per target)

| Pasangan | r (1.1.1.1) | r (8.8.8.8) |
|---|---:|---:|
| ether1 × ether2 | **0,740** | **0,522** |
| ether1 × ether3 | 0,016 | −0,142 |
| ether2 × ether3 | −0,015 | 0,052 |

Pasangan ether1×ether2 **berkorelasi kuat**, pasangan dengan ether3 nyaris nol — selaras dengan klaim proposal (dua terminal Starlink berkorelasi **0,70–0,78**, berbagi SRLG; jalur lain independen).
**Item terbuka:** pemetaan nama interface (ISP-A/B/C) ke jalur fisik (FO vs dua Starlink) belum tercatat eksplisit di data — wajib dikonfirmasi di lapangan sebelum peta aksi SRLG dikunci (§8).

### 4.3 Episode degradasi & throughput

| Interface | n episode (1.1.1.1 / 8.8.8.8) | total | median durasi |
|---|---:|---:|---:|
| ether1-ISP-A | 154 / 172 | 1.375 / 1.614 s | 2,6 / 2,7 s |
| ether2-ISP-B | 143 / 220 | 1.490 / 1.986 s | 2,8 / 2,9 s |
| ether3-ISP-C | 20 / 18 | 1.218 / 1.158 s | 10,3 / 7,4 s |

Throughput rata-rata: ether1 16,32 / ether2 15,20 / ether3 **21,38** Mbps (rx mean; p95 26,6 / 26,4 / 51,8).

**Baca:** degradasi jalur dinamis berlangsung **detik** (median ≈ 3 s) → aturan berbasis hitungan tetap (k-sampel) terlalu lambat/sering berubah; deteksi sekuensial dengan akumulasi bukti dibutuhkan.

## 5. Uji pengolahan CUSUM dua arah (replay)

Mesin: `pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py` (stdlib; streaming; median RTT bergulir 900 s; buruk = hilang paket **atau** RTT > median + 30 ms; siklus Δt = 6 s; LLR dari q₀ jendela kalibrasi & q₁ siklus berat; h↓ lewat sapuan ARL, h↑ = 4 × h↓).

**Run kanonik:** file `…20261117_181759.jsonl` · **19,89 jam** · 174.352 probe · 35.165 siklus · kalibrasi 1.500 siklus · target ARL 720 · bobot byte (ternormalisasi): 0,3216 / 0,3004 / 0,3780.

| Kebijakan (masukan identik = replay) | E | U | F/jam | Transisi | Alarm palsu | Tunda |
|---|---:|---:|---:|---:|---:|---:|
| A — PCC statis | 0,01709 | 0 | 0 | 0 | 0 | — |
| B — k-sampel (k=3) | 0,01247 | 0,00238 | 2,11 | 42 | 0 | 12,0 s |
| C — CUSUM simetris | 0,01247 | 0,00690 | 1,56 | 31 | 6 | 10,8 s |
| **D — CUSUM asimetris (usulan)** | **0,01189** | 0,02874 | **1,56** | 31 | 6 | 10,8 s |

Ambang terkalibrasi per jalur (run ini): ether1 h↓ 16,5 / h↑ 66 · ether2 10 / 40 · ether3 6 / 24; q₀ = 0,0147 / 0,0164 / 0,0013.

**Baca:** D menurunkan E **pada F setara** dengan C; U_D ≈ 4× U_C — titik pada **frontier E–U** yang persis menjadi objek Gambar 10 (kurva E–U dari rekaman 13 Nov). Replay deterministik terbukti: run ulang dua kali pada file kecil 13 Nov menghasilkan SHA-256 CSV identik (`363713DE…30B8682`) — properti kode yang berlaku untuk semua run.

## 6. Studi pendahuluan awal (rekaman 13 Nov — dikutip subbab 1.1)

Pada rekaman `…20261113_050431.jsonl` (132,6 menit, 05:04 WITA), beban pada jalur terbukti buruk dalam 60 detik berikutnya:

| Kebijakan | E | F |
|---|---:|---:|
| PCC statis 1:1:1 | **6,52%** | 0 |
| k-sampel-berturut | 5,94% | 38 /jam |
| CUSUM simetris | 2,39% | 12,8 /jam |
| CUSUM asimetris (h↑ = 4 h↓) | **0,26%** | 1,6 /jam |

- Malam bersih: asimetri rasio 4× menahan kapasitas sehat 4,6%; **rasio 8× melonjak ke 17,8%** → asimetri bermanfaat tetapi besarnya harus diturunkan dari biaya + headroom, bukan ditebak.
- Malam 17 Nov: **76% siklus buruk berasal dari jalur FO** — jalur kabel punya episode sendiri.
- Provenansi Gambar 10 & Gambar 11 proposal: keduanya berasal dari file 13 Nov ini (lihat `pembahasan_cusum_kolektor_baseline/07_PROVENANSI_GAMBAR.md`).

## 7. Temuan kunci

1. **PCC statis menyimpan 6,52% beban pada jalur yang terbukti buruk** — keputusan tak menyadari kondisi jalur (masalah empiris, bukan asumsi).
2. **Asimetri 4× menurunkan E 26× (6,52% → 0,26%) tanpa F meledak**; 8× borong U (17,8%) → ambang asimetris harus fungsi headroom.
3. **SRLG nyata:** pasangan ether1×ether2 r = 0,740/0,522, pasangan lain ≈ 0 — evakuasi antarjalur berkorelasi wajib diarahkan ke jalur independen.
4. **Asumsi i.i.d. lemah:** ACF lag 15 s mencapai 0,72–0,96 (rekonfigurasi satelit periodik) → perlu window-limited CUSUM / AR-CuSum (rekomendasi R3).
5. **Degradasi berdurasi detik** (median episode 2,6–2,9 s) dengan loss rata-rata < 0,5% → hitungan tetap tidak cukup; akumulasi bukti + ambang dibutuhkan.
6. **Karakteristik jalur berbeda tajam** (jitter 6 ms vs 0,3 ms) → kalibrasi LLR & sapuan ARL per jalur, bukan satu parameter global.
7. **Replay deterministik terbukti** pada tingkat kode (SHA identik antar-run) — dasar klaim "masukan identik" pada H1/H2.

## 8. Implikasi untuk penelitian utama

| Aspek | Keputusan dari pra-penelitian | Status |
|---|---|---|
| Δt siklus | 6 s = 3 × probe_interval | siap |
| Aturan buruk | hilang ATAU RTT > median bergulir + 30 ms (subbab 1.2.1) | siap |
| Rasio asimetri awal | h↑ = 4 × h↓, disesuaikan headroom di loop lambat | siap |
| Kalibrasi | q₀ jendela normal, q₁ siklus berat, per jalur | siap |
| Urutan validasi | replay → **mode bayangan** → produksi aktif bertahap | berikutnya |
| **Item terbuka** | (a) konfirmasi pemetaan interface → jalur fisik (FO vs 2 Starlink); (b) label insiden cuaca/obstruksi untuk ground truth; (c) `connection_stock` untuk bobot λ/L & headroom hidup; (d) uji autokorelasi residual | **belum** |
| Batasan | satu lokasi, 3 jalur, M = 2 target publik, data observasional | melekat |

## 9. Reproduksi

```powershell
# 1) kumpulkan data (read-only)
Kolektor_Baseline\.venv\Scripts\python.exe Kolektor_Baseline\collector.py --once --no-probe
Kolektor_Baseline\.venv\Scripts\python.exe Kolektor_Baseline\collector.py --duration 7d

# 2) analisis baseline (RTT/loss/korelasi/episode/throughput)
python Kolektor_Baseline\analyze_baseline.py --data-dir Kolektor_Baseline\data

# 3) replay CUSUM dua arah (angka §5)
python pembahasan_cusum_kolektor_baseline\cusum_dua_arah.py `
  --data Kolektor_Baseline\data\baseline_rb1100ahx4_20261117_181759.jsonl `
  --calib 1500 --target-arl 720

# 4) figure proposal (Gambar 11 gaya artikel)
python build_gambar11_artikel.py
```

## 10. Peta berkas terkait

| Berkas | Peran dalam pra-penelitian |
|---|---|
| `Kolektor_Baseline/collector.py` | pengumpul JSONL read-only |
| `Kolektor_Baseline/analyze_baseline.py`, `analyze_periodicity.py`, `report_*.json` | analisis karakterisasi (§4) |
| `Kolektor_Baseline/data/*.jsonl` | data mentah (§3) |
| `pembahasan_cusum_kolektor_baseline/` | mesin replay + pembahasan metrik & provenansi figure (§5–§6) |
| `review_jurnal_2023_2026/` | telaah 50 paper → celah G1–G8 yang membingkai temuan ini |
| `Proposal_krm_shr_mekanisme_baru.docx` | proposal yang memakai angka §6 sebagai studi pendahuluan |