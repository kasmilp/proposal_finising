# 01. Konfigurasi dan Cara Pengukuran

> **Sumber:** `Kolektor_Baseline/collector.py`, `Kolektor_Baseline/README.md`
> **Peta ke proposal:** subbab 2.4 (perangkat), 2.5.1 (perancangan sistem)

## 1. Lokasi dan topologi

Pra-penelitian berjalan di satu lokasi nyata: **RT/RW Net komersial di Kabupaten
Buru** (kepulauan, backbone terestrial terbatas — tipikal Indonesia timur).

```
IndiHome FO ──ether1──┐
Starlink A  ──ether2──┼── MikroTik RB1100AHx4 (RouterOS 7.22.2) ── LAN ── pelanggan
Starlink B  ──ether3──┘        data plane: PCC + mangle + NAT (tetap statis)
                                    └── REST API ── Server Controller (eksternal)
```

Tiga nama interface yang muncul di data: `ether1-ISP-A`, `ether2-ISP-B`,
`ether3-ISP-C`. **Pemetaan nama ini ke jalur fisik (FO vs dua Starlink) belum
tercatat eksplisit** — lihat item terbuka di `03_KARAKTERISASI_JALUR.md` §4.

## 2. Kolektor: read-only, tanpa risiko ke produksi

| Sifat                   | Detail terukur                                                                                                                                                                    |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Endpoint yang dipanggil | `/print` (semua jenis) dan `/ping` (test) — **tidak ada** `add/set/remove/disable/enable`                                                                            |
| Akun                    | grup `read` saja (tanpa `write`/`policy`), `address` dibatasi ke IP kolektor                                                                                              |
| Library                 | `librouteros 4.2.2` di `.venv` folder (Python 3.11.9)                                                                                                                         |
| Transport               | API-SSL port 6187; cipher ADH ditangani `ALL:@SECLEVEL=0`                                                                                                                       |
| Keluaran                | JSONL satu berkas per sesi `<tag>_<router>_<waktu>_p<pid>.jsonl` (mode eksklusif) + file log `logs/collector_*.log`; hanya satu instance per folder (`logs/collector.lock`) |

Uji jalur yang dilakukan (dari riwayat sesi): `collector.py --once --no-probe`
berhasil terhubung `id-23.hostddns.us:6187` dan menulis snapshot
`baseline_rb1100ahx4_20261201_052540.jsonl`.

## 3. Interval dan bentuk record

| Data                      |      Interval | Peran dalam pra-penelitian                                 |
| ------------------------- | ------------: | ---------------------------------------------------------- |
| **probe**           | **2 s** | satu-satunya bahan keputusan CUSUM (RTT + loss per target) |
| interface (counter rx/tx) |          10 s | bobot pangsa byte untuk E/U                                |
| route / mangle / netwatch |          60 s | verifikasi bahwa PCC masih statis (konteks)                |
| NAT                       |         300 s | konteks tambatan koneksi                                   |
| service / group           |        3600 s | inventaris layanan                                         |

Satu baris = satu JSON:

```json
{"ts_utc": "2026-11-17T10:18:00.454510+00:00", "site": "rt-rw-net-buru",
 "router": "rb1100ahx4", "kind": "probe",
 "data": {"interface": "ether1-ISP-A", "target": "1.1.1.1",
          "success": true, "rtt_ms": 45.793, "packet_loss": "0",
          "sent": 1, "received": 1}}
```

Dua gotcha yang wajib diketahui pemroses:

1. `packet_loss` bertipe **string** (`"0"`, `"100"`) — harus konversi aman.
2. `rtt_ms` bisa `null` walau `success=true` — jangan dianggap buruk.

## 4. Probe: kenapa 2 detik dan M = 2

- `meta.probe_interval = 2.0` → tiap target diukur tiap 2 detik; dengan M = 2
  target (`1.1.1.1`, `8.8.8.8`) tiap jalur menerima ±6 sampel/6 detik.
- Dua target dipakai agar **pola biner per siklus** punya 2 bit (format
  `ℓ(y_κ)` di Gambar 11) — satu target gagal ≠ jalur buruk.
- Probe dikirim **berurutan** antar interface (bukan serentak) → agregasi siklus
  Δt ≥ 3 × interval mencegah bias urutan (keputusan: **Δt = 6 s**).

## 5. Kenapa read-only penting bagi pra-penelitian

Pra-penelitian hanya **mengamati**; semua keputusan diuji lewat replay pada
rekaman (bukan ditulis ke router). Dengan begitu:

- risiko terhadap pelanggan = nol;
- semua kebijakan (A/B/C/D) menerima masukan identik → dasar klaim H1/H2;
- tahap berikutnya (mode bayangan → aktif) adalah **penelitian utama**,
  bukan bagian pra-penelitian.

## Cek pemahaman

1. Mengapa kolektor memakai akun `read` saja, dan apa konsekuensinya pada fitur
   `--connections` (stok koneksi)?
2. Dua gotcha `packet_loss`/`rtt_ms` — apa yang terjadi bila diabaikan?
3. Mengapa siklus 6 detik dipilih, bukan 2 detik (interval probe)?
