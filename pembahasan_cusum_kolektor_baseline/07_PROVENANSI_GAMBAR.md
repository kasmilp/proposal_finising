# 07. Provenansi Gambar "Probe → CUSUM Dua Arah → Tiga Aturan"

> Menjawab: *"Apakah gambar ini didapatkan dari data yang sudah pernah diuji,
> atau bagaimana?"*

**Jawaban singkat: YA — gambar itu berasal dari data rekaman yang sama persis
dengan yang ada di repo** (`baseline_rb1100ahx4_20261113_050431.jsonl`), bukan
data sintetis, dan bukan dari run kanonik yang dibahas di 05. **Tetapi angka
klaimnya (44 / 20 / 2 perubahan) tidak sepenuhnya dapat direproduksi dengan
parameter mesin kita** — artinya gambar dihasilkan oleh varian pipeline lama
dengan parameter berbeda yang scriptnya tidak ada di repo ini.

---

## 1. Bukti metadata — semuanya cocok ke satu file

| Aspek pada gambar | Data nyata | Cocok? |
|---|---|---|
| Sumbu x: *"waktu sejak awal rekaman 13 November 2026, 05:04 WITA"* | `ts_utc` pertama file = `2026-11-12T21:04:41Z` → **05:04:41 WITA 13 Nov** (WITA = UTC+8); nama file `…_20261113_050431` = jam lokal 05:04:31 | ✓ persis |
| Sumbu x berakhir ≈ 130 menit | durasi file = 2,21 jam = **132,6 menit** | ✓ |
| Jalur "Starlink A" | `ether1-ISP-A` (probe interface file ini) | ✓ |
| Panel (a) *"Sampel probe buruk — keduanya buruk / salah satu"* (M = 2) | M = 2 target (`1.1.1.1`, `8.8.8.8`); dari 3.397 slot 2 detik: **183 slot dua-buruk + 170 slot satu-buruk** — pola strip hitam/abu di gambar | ✓ |
| Probe 2 detik | `meta.probe_interval = 2.0` | ✓ |
| Tiga aturan: k-berurutan / CUSUM simetris / CUSUM asimetris **4×** (h↑=98 = 4 × 24,5) | skema pembanding B/C/D proposal; studi pendahuluan memakai rasio 4× | ✓ keluarga eksperimen sama |

Kecocokan jam mulai + durasi + jalur + M + cadence **tidak mungkin kebetulan**:
satu-satunya file di repo yang memuat rentang ini adalah `…050431.jsonl`.

## 2. Bagaimana gambar itu dihasilkan (mekanisme)

Pipeline keluarganya identik dengan mesin kita (02–04):

```
probe 2 s → buruk = hilang ATAU RTT > median bergulir + 30 ms
   → panel (a): strip per slot (hitam = 2 target buruk, abu = 1)
   → LLR ℓ(b) dari kalibrasi q0/q1
   → panel (b): S↓ (solid, SEHAT) dengan ambang h↓ = 24,5
                S↑ (titik-titik, DIEVAKUASI) dengan ambang h↑ = 98
   → panel (c): tiga deret status + jumlah perubahan (44 / 20 / 2)
```

Dua perbedaan nyata dengan mesin utama `cusum_dua_arah.py`:

1. **Ambang ditulis eksplisit di gambar** (24,5 / 98 / k=5), bukan hasil
   sapuan ARL otomatis (run kanonik memakai h↓ = 16,5 / 10 / 6 per jalur).
2. **Kalibrasi LLR-nya bukan jendela 300 siklus awal file ini** — lihat §3.

## 3. Uji reproduksi numerik (script: `eksperimen_akumulasi.py`)

Klaim gambar: **k=5 → 44** · **simetris 24,5 → 20** · **asimetris 24,5/98 → 2**.

| Varian pipeline | k=5 | simetris | asimetris |
|---|---:|---:|---:|
| **klaim gambar** | **44** | **20** | **2** |
| slot 2 s, tabel kalibrasi file ini (q0=0,1541) | 58 | 2 | **2 ✓** |
| siklus 6 s (mayoritas, mesin utama), tabel file ini | 18 | 0 | 0 |
| siklus 6 s (max), **tabel kalibrasi bersih (q0=0,0147)** | — | **20 ✓** | 6 |
| slot 2 s, tabel kalibrasi bersih | — | 56 | 30 |
| grid k pada slot: k=3 / b≥2 | **46** (dekat) | — | — |
| grid k pada slot: k=4 / b≥2 · k=5 / b≥2 | 34 · 22 | — | — |

Temuan:

1. **`simetris = 20` terreproduksi PERSIS** pada siklus 6 s dengan tabel
   kalibrasi bersih (q0 ≈ 0,0147) — kuat menunjukkan jendela kalibrasi asli
   gambar bebas degradasi (bukan 300 siklus awal file yang memuat episode
   pembuka), dan tingkat akumulasinya per siklus seperti mesin kita.
2. **`asimetris = 2` terreproduksi PERSIS** pada slot 2 s dengan tabel file —
   artinya angka asimetris konsisten dengan skala akumulasi yang lebih halus.
3. **`k = 44` tidak cocok di varian mana pun** (58 / 46 / 34 / 22 / 18);
   terdekat 46 (slot, k=3, syarat dua-target-buruk).
4. **Tidak ada satu kombinasi parameter yang menyetujui ketiga angka sekaligus**
   → script asli memakai detail definisi berbeda (mis. cara k dihitung, atau
   jendela kalibrasi campuran) dan **script itu tidak ada di repo ini**
   (pencarian `k-berurutan` / `24,5` hanya menemukan file yang baru kita buat).

## 4. Dua replika visual (PNG di folder ini)

| Berkas | Tabel LLR | Tampilan |
|---|---|---|
| `gambar_replika_kalibrasi_file.png` | q0=0,1541 / q1=0,4643 (jendela 300 siklus) | puncak S↓ hanya ≈ 16 — **tidak** pernah menembus 24,5; panel (c) nyaris kosong |
| `gambar_replika_kalibrasi_bersih.png` | q0=0,0147 / q1=0,4457 (jendela bersih) | **mirip gambar asli**: S↓ berulang menembus 24,5, S↑ naik ke 98, ada periode evakuasi di panel (c) · simetris 18 (klaim 20), asimetris 6 (klaim 2) |

Ini sekaligus menjelaskan bentuk panel (b) gambar asli: fluktuasi yang jelas
melewati garis 24,5 **hanya mungkin** bila ℓ besar (kalibrasi q0 kecil) —
bukti tambahan bahwa jendela kalibrasi asli bebas degradasi.

```bash
python pembahasan_cusum_kolektor_baseline/replika_gambar_probe_cusum.py --tabel bersih
python pembahasan_cusum_kolektor_baseline/eksperimen_akumulasi.py
```

## 5. Tiga keluarga angka — jangan dicampur

| Sumber | k-sampel | CUSUM simetris | CUSUM asimetris |
|---|---:|---:|---:|
| Proposal 1.1 (studi pendahuluan, "per jam") | 38/jam | 12,8/jam | 1,6/jam |
| **Gambar ini** (per 132,6 menit → /jam) | 19,9/jam | 9,0/jam | 0,9/jam |
| Run kanonik folder ini (file 17 Nov, k=3, h↓ otomatis) | 2,11/jam | 1,56/jam | 1,56/jam |

Ketiganya **data berbeda / parameter berbeda**, semuanya sah untuk konteksnya:

- angka proposal = studi pendahuluan atas rekaman 13 Nov (parameter sendiri),
- angka gambar = pengaturan k=5, h=24,5 atas **file yang sama** dengan kita,
- angka run kanonik = file 17 Nov + kalibrasi ARL otomatis + k=3.

Saat mengutip di proposal/sidang: **sebutkan file + parameter bersamanya**,
jangan menggabungkan angka dari baris berbeda di tabel ini.

## 6. Apa yang tidak bisa dipastikan

1. Script pembuat gambar asli — tidak ditemukan di repo ini (kemungkinan ada di
   sesi/repo lain, mis. `proposal_loadbalancing`).
2. Definisi persis "perubahan" pada klaim 44/20/2 (total transisi vs jumlah
   evakuasi; per slot vs per siklus) — grid di §3 tidak menemukan padanan
   eksak untuk `k=44`.
3. Jendela kalibrasi persis — hanya dapat disimpulkan "bersih/tanpa degradasi
   pembuka" dari kecocokan `simetris = 20`.

Status bukti: metadata **terkonfirmasi kuat**; parameter pipeline **sebagian
terkonfirmasi** (simetris ✓ eksak, asimetris ✓ eksak di varian lain, k ✗).

## Cek pemahaman

1. Bukti apa yang membuat kesimpulan "file yang sama" sulit disangkal?
2. Mengapa panel (b) gambar asli bisa menembus h↓ = 24,5 sedangkan replika
   kalibrasi-file tidak?
3. Mengapa angka gambar (19,9/9,0/0,9 per jam) tidak boleh disandingkan
   langsung dengan angka run kanonik (2,11/1,56/1,56 per jam)?