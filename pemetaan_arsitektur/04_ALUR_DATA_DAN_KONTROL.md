# 04. Alur Data dan Kontrol

> Urutan eksekusi, state machine, anggaran waktu, dan jalur galat. File ini
> menjawab "apa yang terjadi lebih dulu, dan apa yang terjadi jika sesuatu gagal".

---

## 1. Sekuens loop cepat (satu siklus)

```
Scheduler          Probe          Observation       CUSUM           Threshold
   │                 │                 │               │                │
   ├─ cycle_k ──────▶│                 │               │                │
   │                 ├─ M×probe/jalur ▶│               │                │
   │                 │                 ├─ y, llr ─────▶│                │
   │                 │                 │               ├─ S↓/S↑ ───────▶│
   │                 │                 │               │  (bandingkan) │
   │                 │                 │               │◀─ transisi? ──┤
   │                 │                 │               │                │
   ├─────────────────┴─────────────────┴───────────────┴────────────────┤
   │  bila transisi: ActionMapper → Quantizer → Safety → Actuator       │
   └────────────────────────────────────────────────────────────────────┘
```

Langkah bernomor:

| # | Langkah | Komponen | Keluaran | Gagal → |
|---|---|---|---|---|
| 1 | Bangun tiket siklus | C1 | `cycle_k`, `t_mono` | skip siklus, alarm |
| 2 | Probe tiap jalur | C2 | `probe_sample[]` | tandai `invalid` |
| 3 | Bentuk pola & LLR | C3 | `y`, `llr` | buang siklus |
| 4 | Perbarui CUSUM | C4 | `S↓/S↑`, `transition?` | pulihkan state |
| 5 | Bandingkan ambang | C4+C5 | transisi status | pakai ambang terakhir |
| 6 | Simpan sampel | C10 | baris `probe_sample` | bila gagal → tanpa tulis |
| 7 | Bila **tanpa transisi** | — | selesai | — |
| 8 | Hitung bobot | C6 | `w_target` | fail closed |
| 9 | Kuantisasi | C7 | `bucket_map`, `remap_count` | fail closed |
| 10 | Validasi | C8 | izin/tolak | tolak + alarm |
| 11 | Tulis/baca-balik | C9 | hasil + latensi | rollback |
| 12 | Catat keputusan | C10 | `decision_log` | hentikan tulis |

**Prinsip urutan:** *catat dulu, tulis kemudian.* Baris 6 dan 12 memastikan tidak
ada aksi yang tidak tercatat. Jika penyimpanan gagal, aktuator tidak dipanggil.

---

## 2. Diagram sekuens (Mermaid)

Lihat `diagram/alur_cepat.mmd`. Versi PNG:

![Sekuens loop cepat](diagram/03_alur_cepat.png)

Ringkasnya:

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant P as Probe runner
    participant O as Observation
    participant C as CUSUM
    participant A as Action/Quantizer
    participant F as Safety
    participant X as Actuator
    participant D as Store

    S->>P: cycle_k
    P->>P: probe M target per jalur
    P->>O: rtt/loss
    O->>C: pola y, LLR
    C->>D: simpan sampel + S
    alt tidak ada transisi
        C-->>S: selesai (0 tulis)
    else transisi status
        C->>A: status baru
        A->>F: bucket_map baru + remap_count
        F->>X: izin tulis
        X->>X: tulis + baca-balik
        X->>D: decision_log
        X-->>S: selesai
    end
```

---

## 3. State machine status jalur

![State machine jalur](diagram/04_state_jalur.png)

```mermaid
stateDiagram-v2
    [*] --> TIDAK_DIKETAHUI
    TIDAK_DIKETAHUI --> SEHAT: k siklus valid & S↓ < h↓
    TIDAK_DIKETAHUI --> DIEVAKUASI: S↓ >= h↓
    SEHAT --> DIEVAKUASI: S↓ >= h↓
    DIEVAKUASI --> SEHAT: S↑ >= h↑
    SEHAT --> TIDAK_DIKETAHUI: data invalid > K siklus
    DIEVAKUASI --> TIDAK_DIKETAHUI: data invalid > K siklus
```

| Status | Arti | Peta aksi | Writes? |
|---|---|---|---|
| `TIDAK_DIKETAHUI` | belum ada data valid (startup / alat ukur rusak) | diperlakukan SEHAT sementara, `provisional=true` | hanya bila perlu, ditandai |
| `SEHAT` | jalur boleh membawa beban normal | bobot nominal | tidak (kecuali transisi) |
| `DIEVAKUASI` | jalur buruk; koneksi baru dihindari | bobot 0, porsi dialihkan | ya |

**Aturan anti-flapping tambahan.** Setelah transisi, ada periode `hold_time`
(contoh 2× `Δt`) di mana transisi balik **tidak** diproses, meskipun ambang
terlampaui. Ini lapisan kedua di samping histeresis ambang; nilainya dicatat
sebagai bagian konfigurasi agar replay konsisten.

---

## 4. Loop lambat (setiap `T_slow`, contoh 60 s)

```
snapshot tabel koneksi ──▶ estimasi λ, L, G, H ──▶ hitung β(H) ──▶ h↓, h↑
                                                                       │
                     simpan threshold_history (versi baru) ◀───────────┘
                                                                       │
                     loop cepat berikutnya memakai versi ambang baru ◀──┘
```

Aturan:

- Loop lambat **tidak pernah** memperbarui status jalur; ia hanya memperbarui
  parameter.
- Ambang baru berlaku pada siklus berikutnya; sampel di siklus berjalan tetap
  memakai versi lamanya (dicatat di `probe_sample.threshold_version`).
- Jika estimasi gagal, versi ambang lama dipertahankan dengan `stale=true`.

---

## 5. Anggaran waktu (target)

| Tahap | Target p95 | Catatan |
|---|---|---|
| Probe M=2 × 3 jalur | ≤ 400 ms (dengan timeout 1 s bila gagal) | paralel per jalur |
| Hitung LLR + CUSUM | < 1 ms | hanya penjumlahan |
| Peta aksi + kuantisasi | < 5 ms | `N≤256` |
| Tulis router + baca-balik | ≤ 300 ms | REST LAN |
| **Total sampel → keputusan** | **≤ 250 ms** (tanpa tulis), ≤ 800 ms (dengan tulis) | `latency_ms` di log |

Jika probe jalan **seri** dan satu target timeout, satu siklus bisa melebihi
`Δt`. Karena itu probe per jalur dijalankan paralel, dan siklus yang terlambat
ditandai `late=true` (tidak dibatalkan, agar data tetap tercatat).

---

## 6. Jalur galat (error paths)

| Kondisi | Deteksi | Tindakan | Status sistem |
|---|---|---|---|
| Router tidak merespons | timeout REST | pakai peta terakhir, retry backoff | `DEGRADED` |
| Baca-balik ≠ yang ditulis | verifikasi | rollback ke last-known-good | `DEGRADED` |
| Store penuh / read-only | tulis gagal | hentikan penulisan router | `FROZEN` |
| Config tidak valid | validasi start | jangan jalankan loop cepat | `STOPPED` |
| Semua jalur DIEVAKUASI | C6 | bobot nominal, alarm | `NOMINAL_FALLBACK` |
| Data probe invalid > K | C2 | status `TIDAK_DIKETAHUI` | `BLIND` |
| Operator menekan Pause | C13 | actuator no-op | `PAUSED` |
| Jam mundur | C1 | abaikan waktu dinding | tetap jalan |

Setiap kondisi di atas menghasilkan baris `incident` dengan `severity` dan
`started_at`/`ended_at`, sehingga dapat dikorelasikan dengan metrik.

---

## 7. Alur replay (offline)

Replay adalah **mode pertama** pengujian dan alat debugging.

```
rekaman probe (CSV/SQLite)
        │
        ▼
  adapter "null" (tidak menulis router)
        │
        ▼
  loop cepat dijalankan dengan konfigurasi berversi
        │
        ▼
  deret keputusan + bucket_map per siklus
        │
        ▼
  bandingkan dengan hasil asli (harus identik untuk konfigurasi sama)
```

Kontrak replay: `replay(range, config_version, policy)` adalah **deterministik**.
Tidak ada panggilan jaringan nyata, tidak ada `random`, waktu berasal dari
timestamp rekaman.

---

## 8. Perbandingan kebijakan selama mode bayangan

```
                 ┌── R1 produksi ── kebijakan D (usulan) ──▶ pelanggan (mode aktif)
stream probe ────┤
    (M target)   └── kebijakan B/C/E dihitung ulang dari stream yang sama ──▶ log
```

- Kontroler menjalankan D pada loop cepatnya; kebijakan pembanding dihitung
  ulang (counterfactual) dari sampel probe yang sama, sehingga setiap kebijakan
  menghadapi masukan identik tanpa perangkat atau jalur terpisah.
- Hasil QoS klien produksi dibandingkan dengan hasil replay pada jendela waktu
  yang sama.
- Selama mode bayangan **tidak ada tulis** ke router (`write=0`); pembanding
  tidak memerlukan kredensial atau antarmuka tambahan.

---

## 9. Urutan startup dan shutdown

**Startup kontroler:**

1. Muat & validasi konfigurasi (C14). Gagal → berhenti.
2. Buka store, pulihkan `cusum_state` + `bucket_map` terakhir.
3. Jika state tidak ada → status `TIDAK_DIKETAHUI`, peta nominal.
4. Verifikasi konektivitas router (baca saja).
5. Jalankan loop lambat sekali untuk memastikan parameter tersedia.
6. Mulai loop cepat. Mode awal **selalu `shadow`** kecuali operator membuka
   `active` secara eksplisit.

**Shutdown:**

1. Hentikan siklus baru; tunggu siklus berjalan selesai.
2. Catat state terakhir + `shutdown_reason`.
3. Tinggalkan router pada peta terakhir (jangan menulis apa pun saat shutdown).

---

## Cek pemahaman

1. Mengapa urutannya "catat dulu, tulis kemudian"?
2. Apa yang terjadi jika satu target probe timeout pada siklus ini?
3. Mengapa loop lambat tidak boleh mengubah status jalur?
4. Apa fungsi `hold_time` di samping histeresis ambang?
5. Mengapa startup selalu dimulai dari `shadow`?
6. Apa yang menjamin replay menghasilkan keputusan identik?
