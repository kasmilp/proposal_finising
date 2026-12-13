# 04. Alur Data dan Kontrol

> Urutan eksekusi, state machine, anggaran waktu untuk 6 `/ping` berurutan via
> RouterOS API-SSL (`Δt ≈ 6 s`), loop lambat (`T_slow = 120 s`), dan jalur
> galat. File ini menjawab "apa yang terjadi lebih dulu, dan apa yang terjadi
> jika sesuatu gagal".

---

## 1. Sekuens loop cepat (satu siklus `Δt ≈ 6 s`)

```
Scheduler          Probe (API-SSL)     Observation      CUSUM           Threshold
   │                     │                  │             │                 │
   ├─ siklus_k ─────────▶│                  │             │                 │
   │                     ├─ 6× /ping WAN ──▶│             │                 │
   │                     │  (3 WAN × M=2)   │             │                 │
   │                     │                  ├─ y_k, ℓ(y) ▶│                 │
   │                     │                  │             ├─ S↓/S↑ vs h↓/h↑▶│
   │                     │                  │             │◀── transisi? ───┤
   │                     │                  │             │                 │
   ├─────────────────────┴──────────────────┴─────────────┴─────────────────┤
   │  bila transisi (reset S↓=0 & S↑=0):                                    │
   │  ActionMapper (SRLG) → Quantizer Q_N → Safety (S1–S7) → Actuator API   │
   └────────────────────────────────────────────────────────────────────────┘
```

Langkah bernomor:

| # | Langkah | Komponen | Keluaran | Gagal → |
|---|---|---|---|---|
| 1 | Bangun tiket siklus | C1 | `siklus_k`, `t_mono` | tandai `late`, jangan tumpuk paralel |
| 2 | Eksekusi `/ping` via API-SSL | C2 | 6 record `probe` (`rtt_ms`, `success`, `bad`) | catat `error`, backoff reconnect, siklus `invalid` |
| 3 | Bentuk pola `y_k` & LLR | C3 | `pola_y`, `llr` (Pers. 2–3) | buang siklus bila input tak valid |
| 4 | Perbarui CUSUM dua arah | C4 | `S_down`, `S_up` (Pers. 4) | pulihkan state dari checkpoint |
| 5 | Bandingkan dengan ambang aktif | C4+C5 | transisi status? (reset `S↓ = 0` & `S↑ = 0`) | pakai ambang terakhir (`stale = true`) |
| 6 | Simpan sampel & state ke JSONL | C10 | record `probe` + `cusum_sample` | bila disk penuh → `FROZEN`, 0 tulis router |
| 7 | Bila **tanpa transisi** | — | selesai (**0 tulis ke router**) | — |
| 8 | Hitung bobot sadar SRLG | C6 | `w_target` (Subbab 2.5.5) | fail closed ke peta lama |
| 9 | Kuantisasi minimal-remap | C7 | `bucket_map`, `remap_count`, `bucket_delta` (Pers. 10) | fail closed |
| 10 | Validasi invarian S1–S7 | C8 | izin / tolak | tolak + alarm |
| 11 | Tulis `new-routing-mark` + baca-balik | C9 | hasil API-SSL + `latency_ms` + `verify_ok` | retry 3× → rollback *last-known-good* |
| 12 | Catat log keputusan ke JSONL | C10 | record `decision_log` + `bucket_map_event` | hentikan tulis berikutnya (`FROZEN`) |

**Prinsip urutan:** *catat dulu, tulis kemudian.* Langkah 6 dan 12 memastikan
tidak ada penulisan ke router yang tidak berjejak. Jika penulisan JSONL gagal,
aktuator tidak dipanggil.

---

## 2. Diagram sekuens (Mermaid)

Lihat `diagram/alur_cepat.mmd`. Versi PNG:

![Sekuens loop cepat](diagram/03_alur_cepat.png)

```mermaid
sequenceDiagram
    participant S as Scheduler (C1)
    participant P as Probe runner (C2)
    participant O as Observation (C3)
    participant C as CUSUM (C4)
    participant A as Action/Quantizer (C6-C7)
    participant F as Safety (C8)
    participant X as Actuator (C9)
    participant D as Store JSONL (C10)

    S->>P: siklus_k, t_mono
    P->>P: /ping API-SSL (3 WAN × M=2 target)
    P->>O: rtt_ms, success, bad (W=900 s)
    O->>C: pola_y, llr
    C->>C: perbarui S↓ & S↑ (Pers. 4)
    C->>D: simpan probe + cusum_sample (JSONL)
    alt tidak ada transisi
        C-->>S: selesai (0 tulis ke router)
    else transisi status (reset S↓=0 & S↑=0)
        C->>A: status[] baru
        A->>F: bucket_map baru + remap_count
        F->>X: izin tulis (S1–S7)
        X->>X: /mangle/set + baca-balik (API-SSL)
        X->>D: simpan decision_log (JSONL)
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
    TIDAK_DIKETAHUI --> DIEVAKUASI: S↓ >= h↓ (reset S↓, S↑)
    SEHAT --> DIEVAKUASI: S↓ >= h↓ (reset S↓, S↑)
    DIEVAKUASI --> SEHAT: S↑ >= h↑ (reset S↓, S↑)
    SEHAT --> TIDAK_DIKETAHUI: galat manajemen > K siklus
    DIEVAKUASI --> TIDAK_DIKETAHUI: galat manajemen > K siklus
```

| Status | Arti | Peta aksi (C6) | Tulis router? |
|---|---|---|---|
| `TIDAK_DIKETAHUI` | startup / jalur manajemen terputus > `K` siklus | diperlakukan `SEHAT` sementara (`provisional = true`) | tidak sampai `k` siklus valid |
| `SEHAT` | jalur normal, membawa beban nominal | bobot nominal (plus limpahan jika jalur lain dievakuasi) | hanya saat transisi |
| `DIEVAKUASI` | jalur terdegradasi; koneksi baru dihindari | bobot 0; porsi dialihkan sesuai SRLG | ya (bila `bucket_map` berubah) |

**Catatan tentang reset dan anti-flapping:**
Lapisan utama peredam osilasi adalah akumulasi bukti LLR pada `S↓/S↑`, reset
**kedua** statistik ke nol saat transisi, serta asimetri ambang `h↑ > h↓` saat
*headroom* longgar. Apabila operator mengaktifkan `hold_time` opsional (mis.
`0` pada replay murni proposal atau `1–2 × Δt` sebagai pengaman produksi),
nilainya wajib dicatat pada `config_version` agar replay tetap identik.

---

## 4. Loop lambat (setiap `T_slow = 120 s` / 2 menit)

```
API-SSL: /ip/firewall/connection/print (K: total, by_mark)
       + /ip/firewall/mangle/print     (λ: Δcounter connection-state=new)
       + /interface/print              (B(t): trafik WAN sehat)
                    │
                    ▼
    estimasi λ, L = K/λ (Hukum Little), G, H(t), β(H)   [Pers. 7]
                    │
                    ▼
    hitung h↓*(i), h↑*(i) per jalur & clamp [h_min, h_max]  [Pers. 8–9]
                    │
                    ▼
    simpan record threshold_update ke JSONL (threshold_version baru)
                    │
                    ▼
    siklus loop cepat berikutnya memakai pasangan (h↓, h↑) baru
```

Aturan penting (selaras Subbab 2.5.6):

- Loop lambat **tidak pernah** mengubah status jalur dan **tidak pernah**
  menulis langsung ke router.
- Distribusi pola normal **`q_0` tidak diperbarui di loop lambat**; `q_0` hanya
  diperbarui melalui proses kalibrasi berlabel offline.
- Ambang baru berlaku mulai siklus loop cepat berikutnya; setiap record
  `cusum_sample` menyimpan `threshold_version` yang dipakai saat evaluasi.
- Jika pembacaan `/ip/firewall/connection/print` gagal atau timeout, versi
  ambang terakhir dipertahankan dengan tanda `stale = true`.

---

## 5. Anggaran waktu (selaras `collector.py` & Subbab 2.5.3)

| Tahap | Waktu teramati / target | Catatan |
|---|---|---|
| 6× `/ping count=1` (3 WAN × `M = 2`) via API-SSL | ~0,4–1,5 s (normal); hingga ~6 s saat ada timeout target | dieksekusi berurutan pada satu sesi `librouteros` (seperti `collector.py`), jeda siklus efektif `Δt ≈ 6 s` |
| Hitung `bad` (`W = 900 s`), `pola_y`, LLR, CUSUM | < 2 ms | murni aritmetika memori |
| Peta aksi SRLG + kuantisasi `Q_N` + validasi S1–S7 | < 5 ms | `N = 3` hingga `N ≤ 64` |
| Tulis `/ip/firewall/mangle/set` + baca-balik API-SSL | ≤ 300 ms (p95 LAN manajemen) | hanya terjadi saat ada transisi & diff ≠ kosong |
| **Latensi keputusan (setelah sampel lengkap)** | **≤ 250 ms** (tanpa tulis), **≤ 800 ms** (dengan tulis) | dicatat pada `decision_log.latency_ms` |

Karena 6 panggilan `/ping` dijalankan berurutan melalui satu koneksi API-SSL
router, interval siklus aktual pada studi pendahuluan berada sedikit di atas
6 detik (`Δt ≈ 6 s`). Siklus yang melebihi batas target dicatat dengan
`late = true` tanpa menggugurkan data pengamatan.

---

## 6. Jalur galat (error paths)

| Kondisi | Deteksi | Tindakan | Status sistem |
|---|---|---|---|
| Router API-SSL tidak merespons | timeout / socket error `librouteros` | pertahankan peta terakhir; reconnect backoff 2 s → 60 s; tekan banjir log error | `DEGRADED` |
| Baca-balik mangle ≠ target | verifikasi C9 | rollback ke peta sebelumnya + alarm `VERIFY_MISMATCH` | `DEGRADED` |
| Disk penuh / gagal tulis JSONL | exception I/O C10 | hentikan seluruh penulisan router | `FROZEN` |
| Config `site.yaml` tidak valid | validasi C14 saat start | batalkan start loop cepat (*fail closed*) | `STOPPED` |
| Semua jalur `DIEVAKUASI` | C6 | kembalikan bobot nominal `w_0` + alarm | `NOMINAL_FALLBACK` |
| Galat koneksi manajemen > `K` siklus | C2 | status jalur → `TIDAK_DIKETAHUI` | `BLIND` |
| Operator menekan Pause | C13 | `frozen = true`; actuator no-op, sensing tetap mencatat | `PAUSED` |
| Jam dinding NTP melonjak | C1 | pakai `siklus_k` & `time.monotonic()` | tetap jalan |

Setiap kejadian di atas menulis record `incident` ke JSONL lengkap dengan
`severity`, `t_start`, dan `t_end` agar dapat disandingkan pada analisis data.

---

## 7. Alur replay offline (tahap *Simulation Prototyping*)

Replay dijalankan terlebih dahulu atas **rekaman baseline 19 sesi (~106 jam
efektif)** dan rekaman sesi pengujian utama sebelum menyentuh router produksi.

```
berkas rekaman JSONL (record probe, connection_stock, mangle, interface)
        │
        ▼
  kalibrasi q_0 pada jendela berlabel (Tabel 5 & 6)
        │
        ▼
  adapter "null" (tidak membuka koneksi API-SSL)
        │
        ▼
  jalankan skenario A, B, C, D, E pada urutan siklus yang IDENTIK
        │
        ▼
  keluaran: deret status, bucket_map, E, U, F, kurva pertukaran E–U
```

Kontrak replay: `replay(berkas_jsonl, config_version, policy)` bersifat
**100% deterministik** (tanpa panggilan jaringan, tanpa angka acak, urutan murni
mengikuti record JSONL).

---

## 8. Perbandingan kebijakan pada mode bayangan & fase aktif

```
                  ┌── Mode aktif (blok seimbang A vs D) ──▶ Router R1 ──▶ Pelanggan & Klien Uji QoS
stream /ping ─────┤
(API-SSL, Δt≈6 s) └── Mode bayangan serentak (B, C, D, E counterfactual) ──▶ JSONL audit
```

- Selama **mode bayangan** (*shadow mode*), kontroler menggunakan akun
  read-only (`ctrl-ro`), menghitung seluruh kebijakan pembanding (`A`–`E`)
  serentak dari stream probe yang sama (`write = 0`), dan mencatat pemetaan yang
  *seharusnya* ditulis ke JSONL.
- Pada **fase aktif produksi** (Subbab 2.6.2), karena hanya satu kebijakan yang
  dapat mengendalikan pelanggan pada satu waktu, skenario **A** (PCC statis
  1:1:1) dan **D** (usulan) dijalankan bergantian dalam **blok waktu seimbang**
  (setara jam sibuk/normal), sementara skenario lain tetap dievaluasi dalam mode
  bayangan pada masukan probe yang sama.

---

## 9. Urutan startup dan shutdown

**Startup kontroler:**

1. Akuisisi `InstanceLock` (`logs/collector.lock`). Jika proses lain masih aktif
   → berhenti dengan kode keluar `3` (seperti `collector.py`).
2. Muat & validasi `config/site.yaml` (C14). Gagal → berhenti.
3. Buka berkas JSONL sesi baru (mode eksklusif `x`), tulis record `meta` dan
   `config_version`.
4. Pulihkan `cusum_state` + `bucket_map` terakhir dari checkpoint (jika ada);
   bila tidak ada, mulai `TIDAK_DIKETAHUI` + peta nominal.
5. Verifikasi konektivitas RouterOS API-SSL (read-only: `/system/identity/print`
   dan `/ip/firewall/mangle/print` untuk rekonsiliasi peta aktual router).
6. Jalankan satu siklus loop lambat untuk menyiapkan ambang awal `(h↓, h↑)`.
7. Mulai loop cepat. Mode awal **selalu `shadow`** kecuali operator mengaktifkan
   `active` secara eksplisit setelah gerbang rollout lulus.

**Shutdown kontroler:**

1. Tangkap `SIGINT`/`SIGTERM`, tunggu siklus berjalan selesai dengan bersih.
2. Simpan checkpoint state terakhir + catat `incident` (`shutdown_reason`) lalu
   flush & tutup berkas JSONL dan lepas `collector.lock`.
3. Biarkan router tetap pada pemetaan terakhir (jangan mengirim perintah tulis
   saat shutdown).

---

## Cek pemahaman

1. Mengapa interval siklus efektif `Δt ≈ 6 s` dan bukan sub-detik pada sistem
   ini?
2. Mengapa urutannya "simpan ke JSONL terlebih dahulu, baru tulis ke router"?
3. Apa saja tiga hal yang **tidak boleh** dilakukan oleh loop lambat?
4. Bagaimana cara membandingkan skenario A dan D secara adil di jaringan
   produksi ketika hanya satu kebijakan yang bisa aktif pada satu waktu?
5. Mengapa startup kontroler selalu dimulai dari mode `shadow`?
