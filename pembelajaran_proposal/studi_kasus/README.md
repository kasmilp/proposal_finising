# Studi Kasus: Metrik Terukur ↔ Rumus Proposal

Folder ini berisi **studi kasus nyata** dari rekaman kolektor baseline: metrik sudah
diambil dari data mentah, dipetakan ke rumus di `pembelajaran_proposal/03–06`, lalu
diberi **tahapan pembahasan** supaya nanti tinggal mengikuti urutan saat menulis
naskah (pembahasan rumus × data sudah terstruktur).

> **Sumber data:** `pembahasan_cusum_kolektor_baseline/hasil/` (3 run rekaman probe
> MikroTik rb1100AHx4, 3 ISP: ether1-ISP-A, ether2-ISP-B, ether3-ISP-C).
> **Sumber rumus:** `pembelajaran_proposal/03_DETEKSI_PERUBAHAN.md`,
> `04_HISTERESIS.md`, `05_ALGORITMA_DIKEMBANGKAN.md`, `06_METRIK_EVALUASI.md`.

---

## Daftar isi

| No | File | Isi |
|---|---|---|
| 01 | `01_METRIK_TERUKUR.md` | Metrik yang sudah diambil: parameter run, E/U/F per kebijakan A–D, ambang & LLR per jalur |
| 02 | `02_RUMUS_vs_DATA.md` | Pemetaan tiap rumus → field data → verifikasi angka (R1–R10) |
| 03 | `03_TAHAPAN_PEMBAHASAN.md` | Tahapan T1–T7: urutan pembahasan rumus dengan data terukur |
| 04 | `04_CEK_SELARAS_PROPOSAL.md` | Cek selaras `proposal_baru.docx` ↔ folder ini: 7 elemen identik, 6 catatan, 8 titik perlu diselaraskan (S1–S8) + urutan perbaikan |
| — | `ambil_metrik.py` | Ekstraktor + verifikator: JSON ringkasan + CSV per siklus → 3 CSV + cek silang |
| — | `metrik_terukur.csv` | Metrik agregat per run × kebijakan (12 baris) |
| — | `metrik_per_jalur.csv` | Ambang, LLR, bobot per jalur (9 baris) |
| — | `verifikasi_rumus.csv` | 386 cek silang rumus↔data — **386/386 COCOK** |

---

## Alur kerja singkat

```
T1 kunci data     → T2 baca rumus   → T3 verifikasi rumus internal
                                        (V1–V4, dari CSV per siklus)
     ↓
T4 verifikasi metrik (V5–V8, E/U/F hitung ulang dari mentah)
     ↓
T5 perbandingan kebijakan A–D → T6 kaitkan ke hipotesis H1/H2 + batasan
     ↓
T7 tulis naskah pakai template [rumus → angka → interpretasi → batasan]
```

Detail tiap tahap: `03_TAHAPAN_PEMBAHASAN.md`.

---

## Regenerasi

```powershell
python pembelajaran_proposal/studi_kasus/ambil_metrik.py
```

Keluaran: 3 CSV di folder ini; exit code 0 = semua cek COCOK (386 saat ini).
Skrip ini **hanya membaca** file di `pembahasan_cusum_kolektor_baseline/hasil/`,
tidak mengubah data sumber.

---

## Catatan jujur (batasan data ini)

- Ini **replay offline** dari rekaman probe — bukan pengujian produksi aktif.
- Kebijakan E (acuan batas FO) tidak ada di dataset ini; hanya A–D.
- QoS sisi klien (delay/jitter/loss/throughput) **belum** ada di run ini — H2
  (QoS) belum bisa dibuktikan dari data folder ini.
- Run `20261113` memakai `target_arl_cycles=1440`, dua run lain `720` —
  jangan digabung mentah-mentah tanpa catatan.
- Semua angka dikutip apa adanya dari JSON; perbedaan pembulatan input
  (`durasi_jam` 2 desimal, `q` 4 desimal, bobot 4 desimal) ditangani dengan
  toleransi yang disebut eksplisit di `02_RUMUS_vs_DATA.md`.