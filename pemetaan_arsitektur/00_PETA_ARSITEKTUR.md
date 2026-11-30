# 00. Peta Arsitektur

> **Satu kalimat:** router tetap meneruskan paket; sebuah kontroler eksternal
> mengamati kualitas tiap WAN, mengakumulasi bukti dengan CUSUM, memutuskan
> status jalur memakai ambang yang diturunkan dari biaya, lalu menulis ulang
> **hanya kelompok hash yang berubah** ke router.

---

## 1. Konteks sistem (C4 level 1)

![Konteks sistem](diagram/01_konteks.png)

```
        ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
        │  IndiHome    │   │  Starlink A  │   │  Starlink B  │
        │  (FO, WAN1)  │   │  (LEO, WAN2) │   │  (LEO, WAN3) │
        └──────┬───────┘   └──────┬───────┘   └──────┬───────┘
               │                  │                  │
               └──────────┬───────┴──────────┬───────┘
                          ▼                  ▼
                  ┌───────────────────────────────────┐
                  │   Router MikroTik produksi        │
                  │   PCC + routing-mark (data plane) │
                  └───────┬───────────────────┬───────┘
                          │ LAN               │ REST API
                          ▼                   ▼
                  ┌───────────────┐   ┌──────────────────────┐
                  │ Pelanggan     │   │ Server Kontroler     │
                  │ RT/RW Net     │   │ probe · CUSUM ·      │
                  └───────────────┘   │ ambang · peta aksi · │
                                      │ kuantisasi · audit   │
                                      └──────────┬───────────┘
                                                 │ (opsional, pembanding)
                                                 ▼
                                      ┌──────────────────────┐
                                      │ Gateway uji paralel  │
                                      │ MikroTik ke-2 /      │
                                      │ mini-PC nftables     │
                                      └──────────────────────┘
```

**Aktor manusia:** operator jaringan (menyetujui go-live, membaca dashboard,
melakukan rollback) dan peneliti (menjalankan skenario A–E, menganalisis metrik).

---

## 2. Container / proses (C4 level 2)

![Container dan protokol](diagram/02_container.png)

```
┌─────────────────────────── SERVER KONTROLER (Ubuntu 22.04) ──────────────────────────┐
│                                                                                      │
│  ┌────────────┐   ┌──────────────┐   ┌─────────────┐   ┌──────────────────────────┐  │
│  │ Scheduler  │──▶│ Probe runner │──▶│ Observation │──▶│ CUSUM engine             │  │
│  │ (Δt, clock)│   │ (M target)   │   │ model (LLR) │   │ S↓ / S↑ per jalur        │  │
│  └────────────┘   └──────┬───────┘   └─────────────┘   └────────────┬─────────────┘  │
│                          │                                          ▼                │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Threshold policy         │ │
│                          │                              │ h↓ / h↑ ← biaya, H       │ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           ▼               │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Action mapper (SRLG)     │ │
│                          │                              │ status → bobot target    │ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           ▼               │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Quantizer Q_N            │ │
│                          │                              │ bobot → N bucket,        │ │
│                          │                              │ remap minimal            │ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           ▼               │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Safety supervisor        │ │
│                          │                              │ validasi + rollback      │ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           ▼               │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Actuator adapter         │ │
│                          │                              │ RouterOS REST / nftables │ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           │               │
│  ┌────────────┐   ┌──────▼───────┐   ┌─────────────┐   ┌─────────────▼────────────┐ │
│  │ Slow-loop  │   │ Store        │   │ Audit &     │   │ Ops API + dashboard      │ │
│  │ estimator  │◀──│ (SQLite WAL) │◀──│ metrics E/F │   │ (read-only, health)      │ │
│  │ λ,L,G,H    │   │              │   │             │   │                          │ │
│  └────────────┘   └──────────────┘   └─────────────┘   └──────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

Catatan penting:

- **Satu proses penulis keputusan.** Hanya `Actuator adapter` yang boleh menulis
  ke router. Tidak ada komponen lain yang memanggil API tulis.
- **Satu sumber kebenaran state.** `Store` menyimpan status jalur, statistik
  CUSUM, dan peta bucket terakhir. Restart kontroler memulihkan state dari sini.
- **Slow loop hanya menulis parameter**, tidak menyentuh router.

---

## 3. Lima lapisan arsitektur

| Lapisan | Isi | Waktu | Boleh menulis router? |
|---|---|---|---|
| **L1 Data plane** | PCC, mangle, routing-mark, NAT/conntrack, forwarding | per paket | — (dieksekusi router) |
| **L2 Sensing** | Probe runner, model observasi, agregasi sampel | detik (Δt) | tidak |
| **L3 Decision** | CUSUM, ambang, state machine, peta aksi, kuantisasi | detik | tidak |
| **L4 Actuation** | Safety supervisor, actuator adapter, verifikasi baca-balik | detik (event) | **ya, hanya di sini** |
| **L5 Observability** | Store, audit log, metrik E/U/F, dashboard, slow loop | menit–jam | tidak |

Aturan dependensi: **L1 tidak pernah bergantung pada L3** untuk meneruskan paket.
Jika kontroler mati, router tetap meneruskan trafik dengan peta terakhir.

---

## 4. Perjalanan satu keputusan (ringkas)

1. `Scheduler` membangunkan `Probe runner` setiap `Δt`.
2. `Probe runner` mengirim `M` probe per jalur (lewat jalur yang benar) dan
   mencatat `rtt_ms`, `loss`.
3. `Observation model` mengubah pola `y` menjadi satu nilai LLR (dua nilai:
   `ℓ(11)` atau `ℓ(lainnya)`).
4. `CUSUM engine` memperbarui `S↓` (saat SEHAT) atau `S↑` (saat DIEVAKUASI).
5. `Threshold policy` membandingkan dengan `h↓`/`h↑` yang aktif.
6. Jika tidak ada transisi → catat sampel, selesai (tidak ada tulis).
7. Jika transisi → `Action mapper` menghitung bobot target (SRLG-aware).
8. `Quantizer` mengubah bobot menjadi jumlah bucket dan memilih pemetaan dengan
   remap minimal terhadap peta sebelumnya.
9. `Safety supervisor` memvalidasi invarian (lihat bagian 6).
10. `Actuator adapter` mengirim diff ke router, membaca balik, dan mencatat
    `decision_log` beserta `latency_ms` dan `mode` (`shadow`/`active`).
11. `Store` menyimpan sampel, status, dan peta; `Audit` memperbarui E/U/F.

---

## 5. Pemisahan loop cepat dan lambat

![Dua loop dan jalur keputusan](diagram/06_dua_loop.png)

| | Loop cepat | Loop lambat |
|---|---|---|
| Pemicu | timer `Δt` | timer `T_slow` (contoh 60 s) |
| Masukan | RTT/loss probe | tabel koneksi, konfigurasi kapasitas |
| Keluaran | status jalur, peta bucket (bila berubah) | `λ, L, G, H, β(H)`, `h↓, h↑` |
| Biaya komputasi | penjumlahan + perbandingan | estimasi statistik |
| Dampak bila gagal | deteksi tertunda | ambang memakai nilai terakhir (aman) |

Detail sekuens: `04_ALUR_DATA_DAN_KONTROL.md`.

---

## 6. Sepuluh invarian arsitektur

Invarian adalah aturan yang **harus selalu benar**; setiap pelanggaran adalah bug.

1. **Tidak ada tulis tanpa transisi.** Router hanya disentuh bila peta bucket
   benar-benar berubah.
2. **Tidak ada keputusan tanpa jejak.** Setiap tulis punya baris `decision_log`
   dengan `cycle_k`, konfigurasi versi, dan diff bucket.
3. **Remap minimal.** Jumlah bucket yang berpindah = `N − Σ min(c_l, n_l)`.
4. **Tidak semua jalur dievakuasi.** Jika semua jalur berstatus DIEVAKUASI,
   bobot kembali nominal (tidak ada tujuan evakuasi yang lebih baik).
5. **SRLG dihormati.** Beban dari Starlink yang dievakuasi tidak dipindahkan ke
   Starlink lain.
6. **Data plane mandiri.** Kontroler mati ⇒ router memakai peta terakhir; tidak
   ada paket yang berhenti karena kontroler.
7. **Fail-safe ke nominal.** Peta tidak valid, API gagal berulang, atau state
   korup ⇒ kembalikan peta nominal dan tandai alarm.
8. **Satu penulis.** Hanya `Actuator adapter` yang memegang kredensial tulis.
9. **Waktu monotonik.** Urutan CUSUM memakai `cycle_k` dan jam monotonik; waktu
   dinding (UTC) hanya untuk pelaporan.
10. **Keputusan dapat diulang.** `replay(cycle range, config_version)` menghasilkan
    deret keputusan identik dengan eksekusi asli.

---

## 7. Ringkasan komponen

| ID | Komponen | Lapisan | Tanggung jawab singkat |
|---|---|---|---|
| C1 | Scheduler & clock | L2 | Membangunkan siklus, menjaga `Δt` dan urutan |
| C2 | Probe runner | L2 | Mengukur RTT/loss `M` target per jalur |
| C3 | Observation model | L2 | Pola `y` → LLR |
| C4 | CUSUM engine | L3 | Memperbarui `S↓`/`S↑`, mendeteksi pelanggaran ambang |
| C5 | Threshold policy | L3 | Menghitung `h↓`/`h↑` dari biaya & headroom |
| C6 | Action mapper | L3 | Status → bobot target (SRLG) |
| C7 | Quantizer | L3 | Bobot → `N` bucket, remap minimal |
| C8 | Safety supervisor | L4 | Validasi invarian, memutus tulis, rollback |
| C9 | Actuator adapter | L4 | Diff + tulis + baca-balik ke router |
| C10 | Store | L5 | State, sampel, log, peta (SQLite) |
| C11 | Slow-loop estimator | L5 | `λ, L, G, H` dari tabel koneksi |
| C12 | Audit & metrics | L5 | E, U, F, tunda, alarm palsu |
| C13 | Ops API & dashboard | L5 | Health, status, riwayat, kontrol manual |
| C14 | Config manager | semua | Konfigurasi berversi + validasi |

Rincian kontrak tiap komponen: `03_KOMPONEN_DAN_TANGGUNG_JAWAB.md`.

---

## 8. Yang **tidak** ada di arsitektur ini

- Tidak ada machine learning sebagai pengambil keputusan (hanya bisa menjadi
  pembanding di luar cakupan).
- Tidak ada penjadwalan ulang koneksi lama; keputusan hanya memengaruhi koneksi
  baru (komitmen per-koneksi).
- Tidak ada kontroler terdistribusi / cluster; fase penelitian memakai satu
  kontroler dengan fail-safe nominal.
- Tidak ada perubahan pada skema pengalamatan pelanggan.

---

## Cek pemahaman

1. Mengapa router tidak boleh bergantung pada kontroler untuk meneruskan paket?
2. Komponen mana yang satu-satunya boleh menulis ke router?
3. Apa yang terjadi pada peta bucket jika kontroler restart?
4. Mengapa invarian "tidak semua jalur dievakuasi" penting?
5. Apa beda loop cepat dan loop lambat dalam hal *apa yang ditulis*?
