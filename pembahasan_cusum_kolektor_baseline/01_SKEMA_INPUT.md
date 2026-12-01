# 01. Skema Input — Apa yang Diambil dari JSONL Kolektor

> **Sumber:** `Kolektor_Baseline/collector.py` · `Kolektor_Baseline/README.md`
> **Subbab proposal:** 2.4 (perangkat & perangkat lunak), 2.5 (perancangan)

## 1. Bentuk satu baris

Kolektor menulis **satu JSON per baris** (`kind` adalah penanda isi):

```json
{"ts_utc": "2026-11-17T10:18:00.454510+00:00", "site": "rt-rw-net-buru",
 "router": "rb1100ahx4", "kind": "probe",
 "data": {"interface": "ether1-ISP-A", "target": "1.1.1.1",
          "success": true, "rtt_ms": 45.793, "packet_loss": "0",
          "sent": 1, "received": 1}}
```

Field yang dipakai pengolahan CUSUM:

| Field | Dipakai untuk | Catatan terukur |
|---|---|---|
| `ts_utc` | penempatan sampel ke siklus | format ISO offset; `Z` dinormalisasi |
| `data.interface` | kunci jalur (per-antarmuka) | `ether1-ISP-A`, `ether2-ISP-B`, `ether3-ISP-C` |
| `data.target` | kunci M target (M = 2) | `1.1.1.1`, `8.8.8.8` (dari meta) |
| `data.success` | basis "hilang paket" | boolean |
| `data.packet_loss` | penanda berat | **string** `"0"`/`"100"` — harus `float()` aman |
| `data.rtt_ms` | aturan buruk & median | bisa `null` walau `success=true` |

## 2. Interval (dari record `meta`, default kolektor)

| Data | Interval | Peran di pengolahan |
|---|---:|---|
| `probe` | 2 s | **satu-satunya sumber keputusan** — 6 pasang (3 interface × 2 target) per 2 s |
| `interface` | 10 s | `rx-byte`/`tx-byte` → bobot nominal w_l untuk E/U |
| `resource`, `route`, `mangle`, `nat`, `netwatch` | 10–3600 s | **tidak dipakai** di mesin CUSUM; konteks verifikasi (PCC tetap statis, dsb.) |
| `connection_stock` | opsional | bila tersedia, menjadi alternatif bobot λ/L (proposal 1.2.9) — saat ini mati karena pembacaan tabel conntrack 1–2 menit |

## 3. Berkas nyata di `Kolektor_Baseline/data/` (20 file)

| Berkas | Ukuran | Keterangan |
|---|---:|---|
| `baseline_rb1100ahx4_20261117_181759.jsonl` | 143 MB | **run kanonik** — 19,89 jam, 174.352 probe |
| `baseline_rb1100ahx4_20261126_003135.jsonl` | 78 MB | malam panjang |
| `baseline_rb1100ahx4_20261130_185345.jsonl` | 49 MB | 7,11 jam (data terbaru) |
| `baseline_rb1100ahx4_20261113_050431.jsonl` | 15 MB | 2,21 jam — uji cepat |

## 4. Strategi pemuatan (mengapa streaming)

`analyze_baseline.py` memuat seluruh record ke list; untuk 143 MB itu ±500 MB
memori. Mesin CUSUM memakai **parser per baris** dan hanya menyimpan:

1. `probe` → struktur siklus (≈35 ribu siklus × 2 target pada run kanonik),
2. baris pertama & terakhir tiap `interface` → delta byte (bobot),
3. jumlah `probe` untuk audit (`terbaca` vs `terpakai`).

Konsekuensi: boleh menggabungkan banyak file (`--data folder`) tanpa batas
memori; keluaran CSV tumbuh baris-demi-siklus, bukan baris-demi-probe.

```python
# pola inti (lihat cusum_dua_arah.py → collect_cycles)
for line in fh:                       # streaming
    rec = json.loads(line)
    if rec["kind"] == "probe":        # hanya probe masuk memori
        ...
```

## 5. Filter

- `--interfaces ether1-ISP-A,ether2-ISP-B` membatasi jalur yang diolah
  (berguna bila hanya ingin dua Starlink / satu FO).
- Bobot E/U **hanya dihitung untuk antarmuka yang menjadi objek probe**
  (jalur WAN), ternormalisasi ke 1,0 — interface LAN/bridge/hotspot di luar
  perhitungan (pada run kanonik: 0,3216 / 0,3004 / 0,378).

## 6. Yang tidak bisa dijawab dari data ini

| Kebutuhan proposal | Status di kolektor baseline |
|---|---|
| Label degradasi nyata (ground truth) | **tidak ada** → episode didefinisikan operasional (lihat 05) |
| Headroom H per siklus | tidak ada `connection_stock` → bobot pakai pangsa byte konstan |
| Payload/throughput per koneksi | di luar lingkup read-only |
| Waktu kejadian hujan/obstruksi | tidak ada → stratifikasi cuaca harus ditambah manual |

## Cek pemahaman

1. Mengapa `packet_loss` harus dikonversi dulu sebelum dibandingkan angka?
2. Record `route`/`mangle` tidak masuk mesin CUSUM — apakah berarti tidak
   berguna? Jelaskan perannya yang sebenarnya.
3. Jelaskan mengapa delta `rx-byte` bisa negatif dan apa dampaknya ke bobot.