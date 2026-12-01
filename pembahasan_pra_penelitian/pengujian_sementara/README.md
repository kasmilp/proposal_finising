# Pengujian Sementara (pra-penelitian)

Program pengujian sementara = **smoke test berjenjang** yang memeriksa kesiapan
seluruh jalur pra-penelitian dalam satu perintah, **sebelum** penelitian utama
(mode bayangan → produksi) dimulai. Namanya "sementara" karena masa berlakunya
berakhir pada tahap berikutnya: saat mode bayangan aktif, uji ini digantikan
oleh gerbang `write=0` 100% (lihat `../06_TEMUAN_IMPLIKASI_BATASAN.md` §5).

## Berkas

| Berkas | Fungsi |
|---|---|
| `uji_singkat.py` | runner uji (stdlib + subproses ke mesin yang sudah ada) |
| `hasil_uji/` | laporan JSON per run (`laporan_<timestamp>.json`) — dibuat otomatis |

## Tier uji

| ID | Yang diperiksa | Bukti keberhasilan |
|---|---|---|
| **T1** | lingkungan: Python ≥ 3,11 · `docx`/`PIL` · venv + `librouteros` | paket ditemukan |
| **T2** | data mentah file 13 Nov: JSON utuh, jumlah record | > 10.000 record `probe`, ada `kind=meta` |
| **T3** | skema record probe (50 sampel) | field `interface/target/success/rtt_ms/packet_loss/ts_utc` + tipe aman (gotcha string/`null`) |
| **T4** | **pipeline replay penuh** `cusum_dua_arah.py --calib 300` | `E_A > E_D` · `F_B > F_D` · durasi > 0 · **SHA CSV = `363713DE…30B8682`** (determinisme) |
| **T5** | figure Gambar 11 (`build_gambar11_artikel.py`) | PNG 1818×2634 · rasio = extent docx · latar putih > 85% |
| **T6** | dokumen `Proposal_krm_shr_mekanisme_baru.docx` | RM baru ada · RM lama nol · "gateway uji" nol · caption "Gambar 11" ada |
| **T7** | koneksi kolektor (read-only) — **opsional** | `collector.py --once --no-probe` exit 0 + snapshot baru tertulis |

## Cara pakai

```powershell
# uji lengkap T1–T6 (±45–90 detik; T4 paling lama)
python pembahasan_pra_penelitian\pengujian_sementara\uji_singkat.py

# uji cepat: lewati T4 & T5 (±5 detik)
python pembahasan_pra_penelitian\pengujian_sementara\uji_singkat.py --cepat

# + uji koneksi ke router (butuh jaringan & akun read-only di .env)
python pembahasan_pra_penelitian\pengujian_sementara\uji_singkat.py --koneksi
```

Keluaran: tabel PASS/FAIL/SKIP per tier + `hasil_uji/laporan_<ts>.json`.
**Exit code:** 0 = tidak ada FAIL (SKIP boleh) · 1 = ada FAIL — siap dipakai
sebagai pemeriksa otomatis sebelum sesi kerja berikutnya.

## Catatan desain

- T4 menulis ke `hasil_uji/`, **bukan** ke `pembahasan_cusum_kolektor_baseline/hasil/`
  — laporan uji tidak pernah menimpa hasil analisis resmi.
- SHA pada T4 dikunci ke run `--calib 300` pada file 13 Nov; bila file data
  berubah (re-koleksi), T4 akan FAIL dan pesannya menyebut SHA melenceng —
  perbarui `SHA_KANONIK` setelah memang ulang determinisme (lihat
  `../05_REPLAY_CUSUM.md` §4).
- T7 default **SKIP** (jangan menyentuh jaringan tanpa perintah eksplisit);
  sifatnya read-only, tetap sesuai aturan keamanan kolektor.
- Uji ini **membaca** dokumen & data; tidak mengubah apa pun di luar
  `hasil_uji/` dan regenerasi figure (T5, output deterministik).

## Relasi

| Berkas | Peran |
|---|---|
| `../PRA_PENELITIAN.md` | laporan yang diuji (angka §4–§5 dicek `../cek_angka.py`) |
| `../cek_angka.py` | verifikasi kutipan angka (43 butir) — komplementer: cek_angka = konsistensi kutipan; uji_singkat = kesiapan program |
| `../../Kolektor_Baseline/` | sumber data + kolektor (T2/T3/T7) |
| `../../pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py` | mesin yang diuji T4 |
| `../../build_gambar11_artikel.py` | builder figure yang diuji T5 |