# Kolektor Baseline Read-Only

Kolektor untuk pra-penelitian pada RouterOS dengan akun **read-only**. Skrip ini
hanya memanggil endpoint `/print` dan `/ping` (test); tidak ada operasi
`add`, `set`, `remove`, `disable`, atau `enable`.

## Berkas

| Berkas | Fungsi |
|---|---|
| `collector.py` | Kolektor JSONL: resource, interface, route, mangle, NAT, service, group, netwatch, probe, **stok koneksi** |
| `analyze_baseline.py` | Analisis: loss, RTT, jitter, periodisitas, korelasi, episode, throughput |
| `analyze_periodicity.py` | Analisis lanjutan: FFT periode dominan, ACF residual, korelasi dan tumpang tindih episode |
| `config.example.env` | Contoh konfigurasi; salin menjadi `.env` |
| `data/` | Output JSONL (di-ignore Git) |
| `logs/` | Log kolektor (di-ignore Git) |

## Instalasi

```bash
cd 11_Kolektor_Baseline
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install librouteros
```

Untuk analisis periodisitas lanjutan:

```bash
pip install numpy
```

Salin konfigurasi:

```bash
copy config.example.env .env      # Windows
cp config.example.env .env        # Linux/macOS
```

Isi `.env`:

```env
ROS_HOST=...
ROS_PORT=6187
ROS_USER=...
ROS_PASS=...
PROBE_INTERFACES=ether1-ISP-A,ether2-ISP-B,ether3-ISP-C
PROBE_TARGETS=1.1.1.1,8.8.8.8
DURATION=7d
```

**Jangan commit `.env`.** Folder `data/` dan `logs/` juga di-ignore.

## Uji Cepat

Cek koneksi saja (tanpa menulis data; berguna saat router tidak terjangkau):

```bash
python collector.py --check
```

Keluaran `OK terhubung ke <host>:<port> (identity: <nama>)` dan exit code 0,
atau pesan `GAGAL: router tidak dapat dihubungi` beserta langkah pemeriksaan
dan exit code 2.

Ambil satu snapshot tanpa ping:

```bash
python collector.py --once --no-probe
```

Dengan ping per WAN (dijalankan **di router** melalui `/ping interface=...`):

```bash
python collector.py --once
```

Dengan stok koneksi per *connection mark*:

```bash
python collector.py --once --connections
```

`--connections` menghasilkan record `connection_stock` berisi total koneksi dan
jumlah per *mark*. Ini dipakai untuk $S_i(t)$, ELS, dan time-to-rebalance.
Pada tabel besar (mis. 15.000 koneksi), pembacaan dapat memakan 1–2 menit;
gunakan interval ≥120 detik.

Jika berhasil, akan muncul path data dan log di akhir.

### Satu instance per folder

Setiap sesi menulis ke berkas baru
`data/<tag>_<router>_<stamp>_p<pid>.jsonl` (mode eksklusif, tidak append), dan
sebuah kunci `logs/collector.lock` mencegah dua kolektor berjalan bersamaan di
folder yang sama. Jika proses berhenti tidak wajar, kunci basi otomatis dibuang
pada run berikutnya. Dua proses sekaligus adalah penyebab baris JSON robek atau
duplikat pada rekaman lama.

### Exit code

| Kode | Arti |
|---:|---|
| 0 | Sukses |
| 2 | Koneksi/config gagal (router tidak terjangkau) |
| 3 | Kolektor lain masih berjalan di folder ini |

Saat start, kolektor mencoba koneksi beberapa kali dengan backoff
(`CONNECT_RETRIES`, default 5). Jika koneksi putus saat pengambilan data,
kolektor menulis rekaman `error` lalu menyambung ulang dengan backoff, tanpa
menghentikan sesi.

## Gabung Semua Data (Dataset Bertanggal)

Berkas `data/*.jsonl` menumpuk satu per sesi. `merge_dataset.py` menggabungkannya
menjadi **satu dataset bertanggal**, terurut global berdasarkan `ts_utc`, tanpa
mengubah satu baris pun dari data asli.

```bash
python merge_dataset.py           # gabung + verifikasi (exit 1 kalau gagal)
python merge_dataset.py --check   # verifikasi ulang, tidak menghitung ulang
```

Keluaran di `merged/`:

| Berkas | Isi |
|---|---|
| `baseline_merged.jsonl` | semua `kind`, terurut `ts_utc` |
| `probe_merged.csv` | hanya `kind=probe`, siap untuk deret waktu |
| `errors_merged.jsonl` | hanya `kind=error`, dipisah agar CSV tidak terkontaminasi |
| `manifest.json` | SHA-256 tiap berkas sumber, jumlah per tanggal, daftar berkas dibuang |

Tiap rekaman bertambah empat kolom: `date` (UTC, konsisten `ts_utc`),
`date_wib` (Asia/Jakarta), `session` (berkas asal), `seq` (urutan global).

Aturan masuk: berkas 0-byte dan berkas yang berisi satu rekaman `error` saja
dibuang; sisanya masuk apa adanya. Sort dilakukan secara eksternal (chunk 150 ribu
baris) sehingga 1 juta rekaman tidak dimuat ke RAM sekaligus.

Verifikasi wajib lulus sebelum keluaran disimpan: jumlah rekaman, probe, `error`,
dan probe per tanggal UTC harus persis sama dengan hitungan sumber. Kalau ada
selisih, file sementara dihapus dan exit code 1.

Pemakaian dataset gabungan:

```bash
python analyze_baseline.py --data-dir . --glob merged/baseline_merged.jsonl --out merged/report_merged.md
python analyze_periodicity.py merged/baseline_merged.jsonl --out merged/periodicity_merged.md
python cek_cakupan_harian.py --glob "merged/baseline_merged.jsonl"
python uji_independensi_segmen.py --glob "merged/baseline_merged.jsonl" --out merged/uji_independensi_AB_segmen.md
```

`cek_cakupan_harian.py` dan `uji_independensi_segmen.py` menerima `--glob`
opsional; **default tetap pola lama** `data/baseline_rb1100ahx4_2026111*.jsonl`
(juga `--out` untuk yang kedua), sehingga perilaku sebelumnya tidak berubah.
Catatan: pola lama hanya mencakup November; data 25 Nov–3 Des baru tercakup
ketika diarahkan ke dataset gabungan.

## Jalankan Baseline

```bash
python collector.py --duration 7d
```

Atau tanpa batas (hentikan dengan Ctrl+C):

```bash
python collector.py
```

Interval default:

| Data | Interval |
|---|---:|
| Resource | 10 s |
| Interface | 10 s |
| Route | 60 s |
| Mangle | 60 s |
| NAT | 300 s |
| Service/group | 3600 s |
| Probe | 2 s |

Ubah lewat `.env`.

## Analisis

```bash
python analyze_baseline.py
```

Atau pilih file/folder:

```bash
python analyze_baseline.py --data-dir data --glob "baseline_*.jsonl"
```

Ambang episode:

```bash
python analyze_baseline.py --rtt-threshold 100 --loss-threshold 1
```

Luaran:

- `report_<timestamp>.md`
- `report_<timestamp>.json`

### Analisis periodisitas lanjutan

```bash
python analyze_periodicity.py data/baseline_*.jsonl
```

Luaran: file `*.periodicity.md` di folder `data/`.

Isi: periode dominan (FFT), ACF residual lag 15 detik, autokorelasi indikator
buruk, korelasi antar-WAN, Jaccard episode, dan kecocokan episode ±2 detik.

Isi laporan:

1. ringkasan probe per WAN,
2. periodisitas (autokorelasi lag 1–60 detik),
3. korelasi antar-interface,
4. episode degradasi sederhana,
5. throughput dari delta counter interface,
6. snapshot route/mangle/service.

## Skema Data

Satu baris JSON per observasi:

```json
{
  "ts_utc": "2026-11-13T01:23:45+00:00",
  "site": "rt-rw-net-buru",
  "router": "rb1100ahx4",
  "kind": "probe",
  "data": {
    "interface": "ether1-ISP-A",
    "target": "1.1.1.1",
    "success": true,
    "rtt_ms": 45.793,
    "packet_loss": "0",
    "sent": 1,
    "received": 1
  }
}
```

`kind`: `meta`, `resource`, `identity`, `interface`, `ethernet`, `address`,
`route`, `mangle`, `nat`, `service`, `group`, `netwatch`, `probe`,
`connection_stock`, `error`.

## Keamanan

1. Gunakan akun **read-only** (`read` group, tanpa `write`/`policy`).
2. Jangan membuka API/REST ke WAN; gunakan VPN/tunnel.
3. Ganti password default; simpan di pengelola sandi.
4. Batasi `address` user ke IP kolektor.
5. API-SSL saat ini memakai cipher ADH tanpa sertifikat; sebaiknya pasang
   sertifikat valid atau akses melalui VPN.
6. Skrip ini tidak menangkap payload dan tidak menyimpan kredensial.

## Troubleshooting

| Gejala | Penyebab | Solusi |
|---|---|---|
| `GAGAL: router tidak dapat dihubungi` / `TimeoutError: timed out` | Port API tidak terjangkau: tunnel/VPN mati, port-forward dihapus, `api-ssl` dimatikan, atau `address` user dibatasi | Uji `python collector.py --check`; cek `/ip/service print` (api-ssl), NAT/port-forward, alamat di `/ip/firewall/address-list`, dan status tunnel. Port lain yang terbuka (mis. 443) tidak menjamin API terbuka |
| `handshake_failure` | Cipher ADH tidak didukung default | Skrip sudah memakai `ALL:@SECLEVEL=0` + `OP_LEGACY_SERVER_CONNECT` |
| `TimeoutError` | Koneksi/jaringan lambat | Naikkan `ROS_TIMEOUT`/timeout, atau cek tunnel |
| `TrapError unknown parameter` | Versi RouterOS berbeda | Gunakan parameter yang didukung; `/ping interface=` sudah diuji |
| Data probe kosong | `/ping` tidak diizinkan | Pastikan group punya policy `test` |
| Koneksi tabel timeout | Tabel conntrack besar | Biarkan `--connections` nonaktif |
| `Batal: Kolektor lain masih berjalan` | Ada proses lain di folder yang sama | Hentikan proses itu, atau hapus `logs/collector.lock` bila proses sudah mati |

## Batasan

- Episode dihitung dari sampel probe, bukan dari $Q_i(t)$ penuh.
- Periodisitas bergantung pada interval probe dan kualitas timestamp.
- Korelasi Pearson mengasumsikan hubungan linier.
- Data ini observasional; tidak ada klaim kausal.
