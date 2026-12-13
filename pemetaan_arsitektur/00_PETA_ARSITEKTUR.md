# 00. Peta Arsitektur

> **Satu kalimat:** router tetap meneruskan paket; sebuah kontroler eksternal
> memerintahkan router menjalankan `/ping` per antarmuka WAN via RouterOS
> API-SSL, mengakumulasi bukti dengan CUSUM dua arah, memutuskan status jalur
> memakai ambang adaptif berbasis kondisi operasional, lalu menulis ulang
> **hanya kelompok hash yang berubah** ke router.

---

## 1. Konteks sistem (C4 level 1)

![Konteks sistem](diagram/01_konteks.png)

```
        ┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
        │   IndiHome (FO)  │   │  Starlink A (LEO)│   │  Starlink B (LEO)│
        │ WAN1 · ether3-   │   │ WAN2 · ether1-   │   │ WAN3 · ether2-   │
        │      ISP-C       │   │      ISP-A       │   │      ISP-B       │
        └────────┬─────────┘   └────────┬─────────┘   └────────┬─────────┘
                 │ /ping M=2            │ /ping M=2            │ /ping M=2
                 └──────────┬───────────┴──────────┬───────────┘
                            ▼                      ▼
                  ┌──────────────────────────────────────────┐
                  │   Router MikroTik RB1100AHx4 (produksi)  │
                  │   PCC + mangle routing-mark (data plane) │
                  └───────┬──────────────────────────┬───────┘
                          │ LAN                      │ RouterOS API-SSL
                          ▼                          │ (port 8729, librouteros)
                  ┌───────────────┐                  ▼
                  │ Switch Client │        ┌──────────────────────────┐
                  │ + Pelanggan   │        │ Server Kontroler         │
                  │   RT/RW Net   │        │ /ping · CUSUM · ambang   │
                  └───────┬───────┘        │ adaptif · peta aksi SRLG │
                          │ Switch uji     │ · kuantisasi · audit     │
                          ▼                │ · pembanding (shadow)    │
                  ┌───────────────┐        └──────────────────────────┘
                  │ Klien uji QoS │
                  └───────────────┘
```

**Aktor manusia:** operator jaringan (menyetujui go-live, membaca dashboard,
melakukan rollback) dan peneliti (menjalankan skenario A–E, menganalisis metrik
`E`, `U`, `F`, dan QoS).

---

## 2. Container / proses (C4 level 2)

![Container dan protokol](diagram/02_container.png)

```
┌─────────────────────────── SERVER KONTROLER (Ubuntu 22.04) ──────────────────────────┐
│                                                                                      │
│  ┌────────────┐   ┌──────────────┐   ┌─────────────┐   ┌──────────────────────────┐  │
│  │ Scheduler  │──▶│ Probe runner │──▶│ Observation │──▶│ CUSUM engine             │  │
│  │ (Δt≈6 s)   │   │ (/ping API)  │   │ model (LLR) │   │ S↓ / S↑ per jalur        │  │
│  └────────────┘   └──────┬───────┘   └─────────────┘   └────────────┬─────────────┘  │
│                          │                                          ▼                │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Threshold policy         │ │
│                          │                              │ h↓ / h↑ ← operasional, H │ │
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
│                          │                              │ validasi S1–S7 + rollback│ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           ▼               │
│                          │                              ┌──────────────────────────┐ │
│                          │                              │ Actuator adapter         │ │
│                          │                              │ API-SSL / nftables / null│ │
│                          │                              └────────────┬─────────────┘ │
│                          │                                           │               │
│  ┌────────────┐   ┌──────▼───────┐   ┌─────────────┐   ┌─────────────▼────────────┐ │
│  │ Slow-loop  │   │ Store        │   │ Audit &     │   │ Ops API + dashboard      │ │
│  │ estimator  │◀──│ JSONL primer │◀──│ metrics     │   │ (read-only, health,      │ │
│  │ λ,L=K/λ,H  │   │ (+indeks ops)│   │ E / U / F   │   │  pause, rollback)        │ │
│  └────────────┘   └──────────────┘   └─────────────┘   └──────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

Catatan penting:

- **Satu proses penulis keputusan.** Hanya `Actuator adapter` yang boleh menulis
  ke router (memperbarui `new-routing-mark` pada aturan mangle PCC via RouterOS
  API-SSL). Tidak ada komponen lain yang memegang kredensial tulis.
- **Satu sumber kebenaran rekaman.** `Store` menyimpan seluruh deret waktu dalam
  berkas **JSONL append-only** (melanjutkan format `collector.py` pada studi
  pendahuluan), didampingi snapshot state ringan (atau indeks analitik SQLite
  opsional) agar restart kontroler memulihkan state tanpa kehilangan jejak.
- **Satu proses aktif per direktori kerja.** Dijaga oleh lock proses tunggal
  (`logs/collector.lock`, pola `InstanceLock` pada `collector.py`) agar baris
  JSONL tidak terpotong atau ganda.
- **Slow loop hanya memperbarui parameter ambang (`h↓`, `h↑`)**, tidak menyentuh
  status jalur maupun menulis langsung ke router. `q0` tidak diperbarui di loop
  lambat, melainkan hanya melalui kalibrasi berlabel (Subbab 2.5.6).

---

## 3. Lima lapisan arsitektur

| Lapisan | Isi | Skala waktu | Boleh menulis router? |
|---|---|---|---|
| **L1 Data plane** | PCC, mangle (`connection-mark` / `routing-mark`), NAT/conntrack, forwarding | per paket | — (dieksekusi router) |
| **L2 Sensing** | Scheduler, probe runner (`/ping` per WAN via API-SSL), model observasi & LLR | detik (`Δt ≈ 6 s`) | tidak |
| **L3 Decision** | CUSUM dua arah, ambang adaptif, state machine, peta aksi SRLG, kuantisasi `Q_N` | detik | tidak |
| **L4 Actuation** | Safety supervisor, actuator adapter (`librouteros` API-SSL / `nftables`), verifikasi baca-balik | detik (berbasis kejadian) | **ya, hanya di sini** |
| **L5 Observability** | Store JSONL (+ indeks analitik opsional), audit log, metrik `E/U/F`, dashboard, slow loop (`120 s`) | menit–jam | tidak |

Aturan dependensi: **L1 tidak pernah bergantung pada L3** untuk meneruskan paket.
Jika kontroler mati, router tetap meneruskan trafik memakai pemetaan kelompok
terakhir.

---

## 4. Perjalanan satu keputusan (ringkas)

1. `Scheduler` membangunkan `Probe runner` setiap siklus `Δt ≈ 6 s`.
2. `Probe runner` memerintahkan router (via API-SSL `/ping count=1`) menguji
   `M = 2` target (`1.1.1.1`, `8.8.8.8`) pada setiap antarmuka WAN
   (`ether3-ISP-C`, `ether1-ISP-A`, `ether2-ISP-B`) dan mencatat `rtt_ms`,
   `success`, serta `bad` (`success = false` atau `RTT > med_W(RTT) + 30 ms`,
   `W = 900 s`).
3. `Observation model` membentuk pola `y_k ∈ {00, 10, 01, 11}` dan memetakannya
   menjadi LLR `ℓ(y_k)` (model dua nilai pada Pers. 3; varian Bernoulli per-bit
   tersedia sebagai pembanding implementasi).
4. `CUSUM engine` memperbarui statistik `S↓` dan `S↑` (Pers. 4) per jalur.
5. `Threshold policy` menyediakan ambang aktif `(h↓, h↑)` hasil loop lambat.
   Jika `S↓ ≥ h↓` (saat `SEHAT`) → transisi ke `DIEVAKUASI`; jika `S↑ ≥ h↑`
   (saat `DIEVAKUASI`) → transisi ke `SEHAT`. Pada setiap transisi, **kedua**
   statistik `S↓` dan `S↑` direset ke `0`.
6. Jika tidak ada transisi → simpan record ke JSONL, selesai (**0 tulis**).
7. Jika transisi → `Action mapper` menghitung bobot target `w_target` (sadar SRLG).
8. `Quantizer` menguantisasi `w_target` menjadi `N` kelompok hash dan memilih
   pemetaan dengan remap minimal (Pers. 10) terhadap peta sebelumnya.
9. `Safety supervisor` memvalidasi invarian S1–S7 (lihat bagian 6 dan `03` §9).
10. `Actuator adapter` mengirim perubahan `new-routing-mark` hanya untuk kelompok
    yang berpindah via API-SSL (`/ip/firewall/mangle/set`), membaca balik untuk
    verifikasi, dan mencatat record `decision_log` beserta `latency_ms` dan `mode`
    (`shadow`/`active`).
11. `Store` menulis record secara append-only ke JSONL; `Audit` menghitung
    `E`, `U`, `F`, tunda deteksi, dan alarm palsu.

---

## 5. Pemisahan loop cepat dan lambat

![Dua loop dan jalur keputusan](diagram/06_dua_loop.png)

| Aspek | Loop cepat | Loop lambat |
|---|---|---|
| Pemicu | timer `Δt ≈ 6 s` | timer `T_slow = 120 s` (2 menit) |
| Masukan | hasil `/ping` per antarmuka WAN (`M = 2`) | `connection_stock` (`K`), penghitung mangle `connection-state=new` (`λ`), trafik antarmuka, kapasitas |
| Keluaran | status jalur, peta bucket (bila berubah) | `λ`, `L = K/λ` (Hukum Little), `G`, `H(t)`, `β(H)`, ambang `h↓`, `h↑` |
| Komputasi | penjumlahan + perbandingan (ringan) | estimasi parameter operasional & pembaruan ambang (Pers. 7–9) |
| Pembaruan `q0` | tidak | **tidak** (`q0` hanya diperbarui melalui kalibrasi berlabel) |
| Dampak bila gagal | deteksi tertunda | ambang memakai nilai terakhir yang sah (`stale = true`, aman) |

Detail sekuens: `04_ALUR_DATA_DAN_KONTROL.md`.

---

## 6. Sepuluh invarian arsitektur

Invarian adalah aturan yang **harus selalu benar**; setiap pelanggaran adalah bug.

1. **Tidak ada tulis tanpa transisi (atau perubahan peta).** Router hanya
   disentuh bila `bucket_map` benar-benar berubah.
2. **Tidak ada keputusan tanpa jejak.** Setiap tulis punya record `decision_log`
   di JSONL dengan `siklus_k`, `config_version`, `threshold_version`, dan diff
   bucket.
3. **Remap minimal (Pers. 10).** Jumlah kelompok yang berpindah =
   `N − Σ min(c_i, n_i)`.
4. **Tidak semua jalur dievakuasi.** Jika semua jalur berstatus `DIEVAKUASI`,
   bobot kembali nominal karena tidak ada alternatif yang lebih baik.
5. **SRLG dihormati.** Beban dari Starlink yang dievakuasi dialihkan ke FO, bukan
   ke Starlink lain pada grup risiko `G_LEO` yang sama.
6. **Data plane mandiri.** Kontroler mati ⇒ router tetap meneruskan trafik
   dengan peta terakhir; tidak ada paket yang berhenti karena kontroler.
7. **Fail-safe ke nominal / last-known-good.** Peta tidak valid, galat API
   berulang, atau state korup ⇒ tolak tulis / pulihkan ke peta aman dan tandai
   alarm.
8. **Satu penulis.** Hanya `Actuator adapter` yang memegang akun tulis
   (`ctrl-rw`, dibatasi ke aturan mangle PCC).
9. **Waktu monotonik.** Urutan CUSUM memakai `siklus_k` dan jam monotonik; waktu
   dinding UTC (`ts_utc`) untuk rekaman dan pelaporan.
10. **Keputusan dapat diulang.** `replay(rentang rekaman JSONL, config_version)`
    menghasilkan deret status dan keputusan yang identik dengan eksekusi asli.

---

## 7. Ringkasan komponen

| ID | Komponen | Lapisan | Tanggung jawab singkat |
|---|---|---|---|
| C1 | Scheduler & clock | L2 | Membangunkan siklus (`Δt ≈ 6 s`), menjaga `siklus_k` monotonik |
| C2 | Probe runner | L2 | Memicu `/ping` per antarmuka WAN (`M = 2`) via API-SSL, menandai `bad` |
| C3 | Observation model | L2 | Pola `y_k` → LLR `ℓ(y_k)` (Pers. 2–3) |
| C4 | CUSUM engine | L3 | Memperbarui `S↓`/`S↑`, reset keduanya saat transisi (Pers. 4) |
| C5 | Threshold policy | L3 | Menghitung `h↓`/`h↑` adaptif dari fungsi objektif & headroom (Pers. 6–9) |
| C6 | Action mapper | L3 | Status jalur → bobot target sadar SRLG (Subbab 2.5.5) |
| C7 | Quantizer | L3 | Bobot → `N` bucket dengan remap minimal (Pers. 10) |
| C8 | Safety supervisor | L4 | Validasi invarian S1–S7, menahan tulis, memicu rollback |
| C9 | Actuator adapter | L4 | Diff + tulis `new-routing-mark` + baca-balik (`librouteros` API-SSL / `nftables` / `null`) |
| C10 | Store | L5 | Berkas JSONL primer (`collector.py`) + snapshot state / indeks analitik opsional |
| C11 | Slow-loop estimator | L5 | Estimasi `λ`, `L = K/λ` (Hukum Little), `G`, `H(t)`, `β(H)` tiap 120 s |
| C12 | Audit & metrics | L5 | Menghitung `E`, `U`, `F`, tunda evakuasi/pemulihan, alarm palsu |
| C13 | Ops API & dashboard | L5 | Health, status jalur, riwayat, tombol pause & rollback |
| C14 | Config manager | semua | Memuat, memvalidasi, dan memberi versi konfigurasi |

Rincian kontrak tiap komponen: `03_KOMPONEN_DAN_TANGGUNG_JAWAB.md`.

---

## 8. Yang **tidak** ada di arsitektur ini

- Tidak ada machine learning sebagai pengambil keputusan utama.
- Tidak ada penjadwalan ulang koneksi lama; keputusan hanya memengaruhi koneksi
  baru (komitmen per-koneksi lewat NAT/conntrack).
- Tidak ada perubahan data plane atau penambahan NIC/perangkat di antara modem
  ISP dan router produksi; seluruh pengamatan dan aktuasi lewat port manajemen
  (RouterOS API-SSL).
- Tidak ada pembacaan telemetri internal terminal Starlink (dish gRPC) maupun
  modem ONT.
- Tidak ada kontroler terdistribusi / cluster HA aktif-aktif; fase penelitian
  memakai satu kontroler dengan fail-static data plane dan fail-safe nominal.

---

## Cek pemahaman

1. Mengapa router tidak boleh bergantung pada kontroler untuk meneruskan paket?
2. Mengapa komunikasi kontroler ↔ router memakai RouterOS API-SSL (`librouteros`),
   bukan REST API?
3. Komponen mana yang satu-satunya boleh menulis ke router?
4. Mengapa loop lambat memperbarui `h↓/h↑` setiap 120 detik tetapi tidak boleh
   memperbarui `q0` secara otomatis?
5. Apa yang terjadi pada statistik `S↓` dan `S↑` tepat setelah terjadi transisi
   status jalur?
