# Pemetaan Arsitektur Sistem Usulan

Folder ini adalah **cetak biru teknis** dari sistem yang diusulkan di proposal
(`proposal_baru.docx`): PCC adaptif untuk tiga jalur WAN (1 Fiber Optic +
2 Starlink LEO) dengan **kontroler eksternal**, deteksi perubahan **CUSUM dua
arah**, **ambang adaptif berbasis kondisi operasional**, **peta aksi SRLG**, dan
**kuantisasi hash minimal-remap**.

Isinya bukan teori (itu ada di `../pembelajaran_proposal/`), melainkan **pemetaan**:
komponen apa saja, di mana letaknya, bagaimana mereka terhubung, data apa yang
mengalir, dan bagaimana sistem dipasang serta dioperasikan.

---

## 1. Untuk siapa folder ini

| Pembaca | Mulai dari |
|---|---|
| Ingin gambaran 5 menit | `00_PETA_ARSITEKTUR.md` bagian 1–2 |
| Ingin membangun prototipe | `03_KOMPONEN_DAN_TANGGUNG_JAWAB.md` → `04_ALUR_DATA_DAN_KONTROL.md` → `06_KONTRAK_API_DAN_INTERFACE.md` |
| Ingin menyiapkan laboratorium | `02_TOPOLOGI_FISIK_DAN_JALUR.md` → `07_DEPLOYMENT_OPERASIONAL_DAN_KEAMANAN.md` |
| Ingin mengolah data & metrik | `05_MODEL_DATA_DAN_SKEMA.md` |
| Penguji / pembimbing | `08_PEMETAAN_KE_PROPOSAL.md` → `09_KEPUTUSAN_ARSITEKTUR_ADR.md` |
| Ingin mengecek kesiapan | `10_CHECKLIST_DAN_RISIKO.md` |

---

## 2. Peta file

| File | Isi | Pertanyaan yang dijawab |
|---|---|---|
| `00_PETA_ARSITEKTUR.md` | Cetak biru menyeluruh (C4 konteks & container), lima lapisan, invarian arsitektur | "Sistem ini bentuknya seperti apa?" |
| `01_BATAS_SISTEM_DAN_AKTOR.md` | Ruang lingkup, aktor, asumsi, batasan, target kualitas | "Apa yang termasuk dan tidak termasuk?" |
| `02_TOPOLOGI_FISIK_DAN_JALUR.md` | Perangkat, WAN (`ether1–3`), pengalamatan, grup SRLG, titik injeksi gangguan | "Dipasang di mana dan ke apa?" |
| `03_KOMPONEN_DAN_TANGGUNG_JAWAB.md` | 14 komponen (C1–C14): input, proses, output, state, mode gagal | "Siapa melakukan apa?" |
| `04_ALUR_DATA_DAN_KONTROL.md` | Sekuens loop cepat (`Δt ≈ 6 s`) / lambat (`120 s`), state machine, anggaran waktu, jalur galat | "Urutannya bagaimana?" |
| `05_MODEL_DATA_DAN_SKEMA.md` | Skema berkas JSONL primer (format `collector.py`), indeks analitik opsional, retensi, rumus E/U/F | "Data apa yang disimpan?" |
| `06_KONTRAK_API_DAN_INTERFACE.md` | Kontrak RouterOS API-SSL (`librouteros`), perintah `/ping` & mangle, API kontroler, skema konfigurasi | "Bagaimana komponen saling bicara?" |
| `07_DEPLOYMENT_OPERASIONAL_DAN_KEAMANAN.md` | Topologi deploy, service systemd, rollout replay→shadow→aktif, rollback, keamanan, runbook | "Bagaimana menjalankannya dengan aman?" |
| `08_PEMETAAN_KE_PROPOSAL.md` | Matriks ketertelusuran subbab & Persamaan `(1)`–`(10)` proposal → file → diagram → metrik | "Klaim di proposal dibuktikan di mana?" |
| `09_KEPUTUSAN_ARSITEKTUR_ADR.md` | 13 keputusan arsitektur (konteks, alternatif, konsekuensi) | "Mengapa dipilih begini, bukan begitu?" |
| `10_CHECKLIST_DAN_RISIKO.md` | Checklist pra-deploy, gerbang go-live, daftar risiko, pertanyaan terbuka | "Apa lagi yang harus disiapkan?" |
| `peta_komponen.csv` | Tabel komponen versi mesin (bisa difilter/diimpor) | "Beri saya daftar komponen." |
| `diagram/` | Diagram Mermaid (`.mmd`), SVG rujukan, PNG hasil render, skrip `render_png.py` | "Tunjukkan gambarnya." |

---

## 3. Tiga jalur membaca

**Jalur cepat (30 menit).**
`00` → `03` (tabel master saja) → `04` (bagian 1–4) → `08`.

**Jalur implementasi (2–3 jam).**
`02` → `03` → `04` → `05` → `06` → `07`, sambil membuka `diagram/`.

**Jalur audit (untuk penguji).**
`01` → `08` → `09` → `10`; setiap klaim arsitektur punya ADR dan bukti uji.

---

## 4. Konvensi penulisan

- **Status jalur:** `SEHAT`, `DIEVAKUASI`, dan `TIDAK_DIKETAHUI` (khusus sebelum
  probe pertama / saat data kedaluwarsa).
- **Identitas jalur (konsisten dengan proposal & `Kolektor_Baseline/collector.py`):**
  `FO` (`WAN1`, antarmuka `ether3-ISP-C`), `SL-A` (`WAN2`, `ether1-ISP-A`), dan
  `SL-B` (`WAN3`, `ether2-ISP-B`).
- **Parameter acuan proposal:** `Δt ≈ 6 s` (6 `/ping` berurutan per siklus via
  RouterOS API-SSL), `T_slow = 120 s` (2 menit), `M = 2` target (`1.1.1.1` dan
  `8.8.8.8`), jendela median bergulir `W = 900 s` (~150 siklus), margin buruk
  `+30 ms`, rasio nominal eksisting `1:1:1` (`N = 3` pada PCC eksisting; dapat
  diperhalus mis. `N = 12` lewat konfigurasi tanpa mengubah kode).
- **`<...>`** berarti nilai yang harus diisi saat deployment (IP, kredensial).
- **"Kontroler"** selalu berarti server eksternal, bukan router.
- **"Aktuator"** berarti router produksi (PCC RouterOS via API-SSL) atau host
  Linux (`nftables` pada mode bayangan/uji terkendali).

> **Sumber kebenaran.** Bila ada pertentangan, dokumen proposal final
> (`proposal_baru.docx`) dan implementasi kolektor baseline
> (`Kolektor_Baseline/collector.py`) yang menang; folder ini harus disesuaikan.
> Istilah baku mengacu pada `../daftar_istilah_baku.md`.

---

## 5. Diagram

| Diagram | Sumber | PNG siap lihat |
|---|---|---|
| Konteks sistem | `diagram/c4_konteks.mmd` (C4 level 1) | `diagram/01_konteks.png` |
| Container / proses | `diagram/c4_container.mmd` (C4 level 2) | `diagram/02_container.png` |
| Sekuens loop cepat | `diagram/alur_cepat.mmd` (sequence) | `diagram/03_alur_cepat.png` |
| State machine jalur | `diagram/state_jalur.mmd` (state) | `diagram/04_state_jalur.png` |
| Deployment | `diagram/deployment.mmd` (deployment) | `diagram/05_deployment.png` |
| Dua loop & jalur keputusan | — | `diagram/06_dua_loop.png` |
| Arsitektur dua loop (rujukan) | `diagram/arsitektur_sistem.svg` | `diagram/arsitektur_sistem.png` |
| Alur algoritma (rujukan) | `diagram/alur_algoritma.svg` | `diagram/alur_algoritma.png` |

Semua PNG dirender deterministik dengan `python diagram/render_png.py`
(matplotlib; plus PyMuPDF bila mengonversi SVG rujukan); `.mmd`/`.svg` adalah
sumber kebenaran. Detail ada di `diagram/README.md`.

### Pratinjau cepat

**Konteks sistem** — aktor, batas, dan tiga jalur WAN:

![Konteks sistem](diagram/01_konteks.png)

**Container** — komponen dalam kontroler dan protokolnya:

![Container](diagram/02_container.png)

**Dua skala waktu** — loop cepat (`Δt ≈ 6 s`) + loop lambat (`120 s`):

![Dua loop](diagram/06_dua_loop.png)
