# 10. Checklist dan Risiko

> Daftar periksa sebelum memasang, sebelum go-live, dan selama operasi; ditutup
> dengan daftar risiko dan pertanyaan terbuka yang harus dijawab sebelum sidang.

---

## 1. Checklist pra-instalasi

- [ ] Router produksi RB1100AHx4, RouterOS ≥ 7.x, REST API aktif dan diuji.
- [ ] Tiga WAN terhubung dan masing-masing dapat di-ping dari kontroler.
- [ ] VLAN manajemen terpisah; REST hanya menerima dari subnet manajemen.
- [ ] Server kontroler: Ubuntu 22.04, Python 3.11.9, NTP aktif.
- [ ] Dua NIC kontroler: mgmt + probe; `SO_BINDTODEVICE`/policy routing diuji.
- [ ] Target probe dipilih dan stabil (bukan target yang ikut diblokir ISP).
- [ ] Konfigurasi `site.yaml` lengkap: kapasitas, SRLG, bobot nominal, `N`.
- [ ] `Σ nominal_weight == 1`, `Σ bucket == N`.
- [ ] Kredensial tulis di `/etc/ctrl/ctrl.env` (izin 600), tidak di repo.
- [ ] Store dibuat, WAL aktif, backup harian terpasang.

---

## 2. Checklist validasi arsitektur (sebelum go-live)

- [ ] Replay 10 jam menghasilkan keputusan identik dengan hasil asli.
- [ ] Uji cabut kontroler: forwarding tetap jalan; alarm muncul.
- [ ] Uji router menolak tulis (401/400/5xx): rollback terjadi, tidak ada loop.
- [ ] Uji baca-balik tidak cocok: rollback + `VERIFY_MISMATCH`.
- [ ] Uji semua jalur DIEVAKUASI: bobot nominal, alarm `NOMINAL_FALLBACK`.
- [ ] Uji `remap_count` melampaui batas: tulis ditunda/pecah, bukan dipaksa.
- [ ] Uji `frozen` (pause): tidak ada tulis, status tetap dihitung.
- [ ] Uji restart di tengah siklus: `cusum_state` pulih, tidak ada lompatan.
- [ ] Uji store penuh: penulisan router berhenti (bukan jalan tanpa jejak).
- [ ] Uji mode bayangan: pembanding B/C/E dihitung dari stream probe yang sama, `write=0`, tanpa gangguan ke klien.

---

## 3. Checklist gerbang go-live

| Gerbang | Kriteria | Penanggung jawab |
|---|---|---|
| G1 Replay | keputusan identik; E/U/F wajar | peneliti |
| G2 Bayangan awal | pembanding B/C/E berpasangan terhitung dari stream sama; QoS replay sebanding | peneliti + operator |
| G3 Shadow | `write=0` 100% selama ≥ 24 jam; prediksi transisi masuk akal | operator |
| G4 Aktif terbatas | `write_rate` rendah; tidak ada lonjakan loss/QoS | operator |
| G5 Aktif penuh | stabil ≥ 72 jam; semua invarian bertahan | operator |

**Aturan:** tidak ada gerbang yang boleh dilewati, dan setiap gerbang dicatat
dengan waktu, konfigurasi, dan tanda tangan persetujuan.

---

## 4. Checklist operasi harian/mingguan

**Harian**
- [ ] `GET /status`: mode, status jalur, `last_write`.
- [ ] `write_count` 24 jam wajar (bandingkan dengan F historis).
- [ ] `incident` baru ditinjau; tidak ada `BLIND`/`DEGRADED` yang berlarut.
- [ ] Disk < 70%; sertifikat/token valid.
- [ ] `coverage` metrik kemarin ≥ ambang yang disepakati.

**Mingguan**
- [ ] Backup store diuji pulih di mesin bersih (rotasi).
- [ ] Tinjau `threshold_history`: apakah asimetri bergerak masuk akal dengan `H`?
- [ ] Tinjau `bucket_map_history`: apakah ada bucket yang "berkedip"?
- [ ] Rotasi kredensial sesuai kebijakan.

---

## 5. Daftar risiko

Skala: **D**ampak (1–5), **K**emungkinan (1–5), **R**isiko = D×K.

| # | Risiko | D | K | R | Mitigasi | Pemilik |
|---|---|---|---|---|---|---|
| R1 | Kontroler/API gagal saat transisi | 4 | 3 | 12 | fail-static, rollback, alarm | operator |
| R2 | Kalibrasi LLR/ambang bergeser | 3 | 4 | 12 | versi ambang, replay berkala, monitor alarm palsu | peneliti |
| R3 | Probe tidak mewakili jalur | 4 | 3 | 12 | uji validasi per jalur, `invalid` flag | peneliti |
| R4 | SRLG salah (Starlink tidak sekorelasi) | 3 | 2 | 6 | hitung korelasi `bad` WAN2/WAN3 | peneliti |
| R5 | Badai tulis (F melonjak) | 3 | 3 | 9 | `remap_max`, `write_rate_limit`, `hold_time` | operator |
| R6 | Store penuh/korup | 4 | 2 | 8 | retensi, agregasi, backup + uji pulih | operator |
| R7 | Kredensial bocor | 5 | 2 | 10 | hak minimum, batas IP, rotasi | operator |
| R8 | FO jadi bottleneck saat LEO buruk | 3 | 4 | 12 | dinyatakan sebagai trade-off; monitor `U` | peneliti |
| R9 | Konfigurasi berubah diam-diam saat eksperimen | 4 | 2 | 8 | `config_version` + `approved_by`; insiden | peneliti |
| R10 | Cakupan terbatas (3 WAN, 1 lokasi) | 3 | 5 | 15 | nyatakan batas generalisasi; uji ulang di lokasi lain | peneliti |

**Risiko tertinggi:** R10 (cakupan). Ini bukan risiko teknis yang bisa "diperbaiki"
di arsitektur; ia harus dinyatakan sebagai batas klaim dan dijawab dengan desain
penelitian (stratifikasi, uji berpasangan).

---

## 6. Pertanyaan terbuka

| # | Pertanyaan | Mengapa penting | Cara menjawab |
|---|---|---|---|
| Q1 | Berapa `N` yang tepat untuk 3 jalur? | memengaruhi halusnya rasio & F | uji `N = 8, 12, 24` di replay |
| Q2 | Apakah `bad_rtt_margin_ms = 30` cocok untuk FO dan LEO sekaligus? | mungkin perlu per-jalur | analisis distribusi RTT per media |
| Q3 | Berapa `hold_time` minimum agar flapping turun tanpa menunda pemulihan? | trade-off langsung | sapuan parameter di replay |
| Q4 | Apakah SRLG dua Starlink tetap valid saat cuaca ekstrem? | peta aksi bergantung padanya | korelasi empiris per kondisi |
| Q5 | Apakah `β(H)` linear atau perlu bentuk lain? | menentukan besarnya asimetri | analisis sensitivitas |
| Q6 | Bagaimana menangani `TIDAK_DIKETAHUI` berkepanjangan? | risiko membawa beban di jalur buruk | batas `K` + alarm + prosedur manual |
| Q7 | Apakah QoS klien cukup untuk klaim H2? | H2 menyebut QoS | definisikan metrik QoS primer & ambang |

---

## 7. Definisi "selesai" untuk arsitektur ini

Arsitektur dianggap **siap diuji**, bukan selesai:

1. Semua komponen C1–C14 punya implementasi atau stub yang dapat diuji.
2. Semua invarian `00` §6 punya uji otomatis.
3. Replay deterministik lulus pada tiga konfigurasi berbeda.
4. Semua gerbang G1–G3 lulus dan terdokumentasi.
5. Setiap klaim di `08` §6 punya pemilik dan rencana penutupan.

---

## Cek pemahaman

1. Mengapa uji "kontroler dicabut" masuk checklist sebelum go-live?
2. Mengapa `write_rate_limit` lebih penting daripada `remap_max` saja?
3. Risiko mana yang tidak bisa dihilangkan oleh arsitektur, dan mengapa?
4. Mengapa Q1 (`N`) harus dijawab dengan eksperimen, bukan intuisi?
5. Apa arti "siap diuji" berbeda dari "selesai"?
