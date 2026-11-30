# Pemetaan Arsitektur Sistem Usulan

Folder ini adalah **cetak biru teknis** dari sistem yang diusulkan di proposal:
PCC adaptif untuk tiga jalur WAN (1 Fiber Optic + 2 Starlink LEO) dengan
**kontroler eksternal**, deteksi perubahan **CUSUM dua arah**, **ambang asimetris
sadar biaya keputusan**, **peta aksi SRLG**, dan **kuantisasi hash minimal-remap**.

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
| `02_TOPOLOGI_FISIK_DAN_JALUR.md` | Perangkat, WAN, pengalamatan, grup SRLG, titik injeksi gangguan | "Dipasang di mana dan ke apa?" |
| `03_KOMPONEN_DAN_TANGGUNG_JAWAB.md` | 14 komponen: input, proses, output, state, mode gagal | "Siapa melakukan apa?" |
| `04_ALUR_DATA_DAN_KONTROL.md` | Sekuens loop cepat/lambat, state machine, anggaran waktu, jalur galat | "Urutannya bagaimana?" |
| `05_MODEL_DATA_DAN_SKEMA.md` | Skema SQLite, retensi, indeks, rumus E/U/F dari data | "Data apa yang disimpan?" |
| `06_KONTRAK_API_DAN_INTERFACE.md` | Endpoint RouterOS REST, API kontroler, skema konfigurasi, model galat | "Bagaimana komponen saling bicara?" |
| `07_DEPLOYMENT_OPERASIONAL_DAN_KEAMANAN.md` | Topologi deploy, service, rollout shadow→aktif, rollback, keamanan, runbook | "Bagaimana menjalankannya dengan aman?" |
| `08_PEMETAAN_KE_PROPOSAL.md` | Matriks ketertelusuran subbab proposal → file → diagram → metrik | "Klaim di proposal dibuktikan di mana?" |
| `09_KEPUTUSAN_ARSITEKTUR_ADR.md` | 12 keputusan arsitektur (konteks, alternatif, konsekuensi) | "Mengapa dipilih begini, bukan begitu?" |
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
- **Nilai contoh** ditandai "contoh": `Δt ≈ 2,3 s`, `M = 2`, `N = 12`, rasio
  nominal `1:1:1`. Nilai ini bisa diubah lewat konfigurasi tanpa mengubah kode.
- **`<...>`** berarti nilai yang harus diisi saat deployment (IP, kredensial).
- **"Kontroler"** selalu berarti server eksternal, bukan router.
- **"Aktuator"** berarti router (PCC RouterOS) atau host Linux (nftables).

> **Sumber kebenaran.** Bila ada pertentangan, proposal (`proposal_baru.docx`,
> `Proposal_krm_shr_mekanisme_baru.docx`) yang menang; folder ini harus
> disesuaikan. Ringkasan naratif ada di
> `../pembelajaran_proposal/08_ARSITEKTUR_SISTEM.md`.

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
(matplotlib + PyMuPDF); `.mmd`/`.svg` adalah sumber kebenaran. Detail ada di
`diagram/README.md`.

### Pratinjau cepat

**Konteks sistem** — aktor, batas, dan tiga jalur WAN:

![Konteks sistem](diagram/01_konteks.png)

**Container** — komponen dalam kontroler dan protokolnya:

![Container](diagram/02_container.png)

**Arsitektur dua loop** (rujukan) — loop cepat + loop lambat:

![Arsitektur dua loop](diagram/arsitektur_sistem.png)
