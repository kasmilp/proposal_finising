# 09. Keputusan Arsitektur (ADR)

> Catatan keputusan arsitektur yang **mahal untuk dibalik**. Format: konteks →
> keputusan → alternatif yang ditolak → konsekuensi. Nomor ADR stabil; pembaruan
> dicatat eksplisit dengan alasan dan rujukan ke `proposal_baru.docx`.

---

## ADR-01 — Kontroler di luar router (*out-of-band*)

**Konteks.** Keputusan pembagian beban berbasis CUSUM dua arah dan ambang
adaptif memerlukan pencatatan deret waktu panjang, komputasi statistik, dan
pengujian replay; router produksi kelas menengah memiliki keterbatasan ruang
penyimpanan serta lingkungan skrip.

**Keputusan.** Seluruh logika L2–L5 berjalan di Server Controller eksternal
(Ubuntu Server 22.04, Python 3.11.9); router MikroTik hanya mengeksekusi
pemetaan PCC dan `/ping` per antarmuka WAN.

**Alternatif ditolak.**
- *Skrip RouterOS di dalam router*: membebani CPU data plane, sulit diuji
  offline, terikat satu merek perangkat, dan tidak mampu menyimpan riwayat
  berbulan-bulan.
- *Kontroler terdistribusi / cluster HA*: berlebihan untuk satu RT/RW Net dan
  menambah kompleksitas kegagalan.

**Konsekuensi.**
- (+) Independen terhadap merek perangkat (terverifikasi lewat adapter PCC
  RouterOS dan Linux `nftables`), dapat diuji replay, dan jejak keputusan mudah
  diaudit.
- (−) Bergantung pada konektivitas LAN manajemen; dimitigasi oleh ADR-02.

---

## ADR-02 — Data plane mandiri (*fail-static*)

**Konteks.** Kontroler eksternal dapat mengalami crash, reboot, atau putus
koneksi manajemen.

**Keputusan.** Router menyimpan pemetaan PCC terakhir di data plane dan terus
meneruskan trafik pelanggan tanpa kehadiran kontroler. Kontroler tidak pernah
ditempatkan *inline* pada jalur paket pelanggan.

**Alternatif ditolak.** *Kontroler inline*: menambah titik gagal tunggal pada
jalur data, membatasi throughput, dan mengubah topologi pelanggan.

**Konsekuensi.**
- (+) Kegagalan kontroler tidak memutus layanan pelanggan.
- (−) Rasio pembagian bersifat statis selama kontroler mati; dimitigasi dengan
  alarm dan pemulihan otomatis `systemd`.

---

## ADR-03 — CUSUM dua arah, bukan skoring sesaat

**Konteks.** Metode skoring multi-kriteria (SAW/AHP/TOPSIS) hanya menilai
kondisi sesaat tanpa memori, sehingga transien periodik 15 detik pada Starlink
mudah memicu perpindahan rute berulang.

**Keputusan.** Memakai CUSUM dua arah (`S↓` untuk degradasi, `S↑` untuk
pemulihan, Pers. 4) berbasis LLR dua nilai (Pers. 2–3), dengan reset **kedua**
statistik ke nol saat terjadi transisi.

**Alternatif ditolak.**
- *Skoring multi-kriteria sesaat*: tidak mengakumulasi bukti lintas waktu.
- *Machine learning prediktif (ANN/RL)*: butuh data latih berlabel besar dan
  komputasi berat tanpa jaminan kestabilan transien.
- *Histeresis k-sampel berturut*: memiliki memori, tetapi tidak menimbang
  kekuatan bukti (perbedaan `q_0(11)` FO vs LEO).

**Konsekuensi.**
- (+) Ringan (penjumlahan & perbandingan), memiliki jaminan orde-pertama Lorden,
  dan ambangnya dapat diturunkan secara analitis.
- (−) Memerlukan kalibrasi berlabel `q_0` (Tabel 5–6) dan verifikasi empiris
  melalui replay akibat autokorelasi jaringan.

---

## ADR-04 — Ambang adaptif berbasis kondisi operasional, bukan tebakan

**Konteks.** Histeresis di literatur umumnya memakai ambang simetris atau
heuristik tetap yang tidak menyesuaikan kepadatan koneksi maupun kapasitas
cadangan (*headroom*).

**Keputusan.** Menurunkan pasangan ambang `(h↓*, h↑*)` per jalur dari fungsi
objektif konsekuensi keputusan per-koneksi (biaya keputusan salah dan biaya
penundaan dalam satuan koneksi-detik dan kapasitas-detik, Pers. 6–9) serta
*headroom* `H(t)` melalui `β(H) = β_0 / (H + ε_H)`, diperbarui di loop lambat
tiap 120 detik dengan estimasi `L = K / λ` (Hukum Little).

**Alternatif ditolak.** *Ambang tetap hasil coba-coba*: gagal menjaga titik
lutut kurva `E–U` ketika kondisi beralih antara episode panjang, episode singkat,
dan jam sibuk (*headroom* sempit).

**Konsekuensi.**
- (+) Asimetri otomatis menyempit saat kapasitas menipis dan melebar saat
  kapasitas longgar; dapat dibandingkan terhadap rasio tetap `×2/×4/×8`.
- (−) Membutuhkan pembacaan `connection_stock` dan counter mangle tiap 120 s;
  bila pembacaan gagal, ambang lama dipertahankan (`stale = true`).

---

## ADR-05 — Peta aksi sadar SRLG

**Konteks.** Studi pendahuluan (Subbab 1.1) membuktikan peluang `SL-B` ikut
buruk ketika `SL-A` buruk mencapai `0,57–0,78` (gabungan `0,64` atau `86×`
peluang dasar) karena berbagi cuaca dan konstelasi langit (`G_LEO`).

**Keputusan.** Porsi Starlink yang dievakuasi dialihkan ke `FO` (`G_FO`), bukan
ke Starlink lainnya; porsi `FO` yang dievakuasi dibagi proporsional ke Starlink
sehat; bila semua jalur dievakuasi, bobot dikembalikan ke nominal.

**Alternatif ditolak.** *Mengalihkan beban secara merata ke semua jalur sehat*:
memindahkan trafik dari satu Starlink ke Starlink lain yang berada dalam risiko
hujan/konstelasi yang sama tidak efektif menurunkan paparan `E`.

**Konsekuensi.**
- (+) Evakuasi benar-benar mengalihkan risiko ke media fisik berbeda.
- (−) Beban `FO` meningkat saat LEO terdegradasi; bila beban mendekati kapasitas
  `FO` (puncak teramati 82 Mbps), `H` menyusut dan ADR-04 otomatis menurunkan
  asimetri agar kapasitas LEO sehat cepat dipulihkan.

---

## ADR-06 — Kuantisasi hash perubahan minimal (`Q_N`)

**Konteks.** PCC hanya merealisasikan rasio dalam kelipatan `1/N`. Menulis ulang
seluruh pemetaan setiap transisi meningkatkan `F` dan mengalihkan kelompok
koneksi baru yang sebenarnya tidak terdampak.

**Keputusan.** Menghitung target kuota kelompok `n_i = Q_N(w_i)` (metode sisa
terbesar deterministik) lalu memilih pemetaan `m(t)` dengan jumlah kelompok
berpindah minimum (`N − Σ min(c_i, n_i)`, Pers. 10), dan hanya mengubah
`new-routing-mark` untuk kelompok dalam `bucket_delta`.

**Alternatif ditolak.** *Menulis ulang seluruh aturan mangle PCC tiap transisi*:
menambah penulisan API-SSL dan menggeser kelompok yang seharusnya stabil.

**Konsekuensi.**
- (+) `F` minimal, audit per kelompok jelas, koneksi lama tetap terjaga di
  conntrack.
- (−) Perubahan `N` tidak boleh dilakukan saat runtime tanpa jendela
  pemeliharaan.

---

## ADR-07 — Berkas JSONL append-only sebagai penyimpanan primer (+ indeks analitik opsional)

**Konteks.** Sistem memperluas `Kolektor_Baseline/collector.py` yang telah
terbukti stabil merekam 19 sesi (~106 jam efektif) dalam format JSONL bertanda
jenis (`probe`, `connection_stock`, `mangle`, `interface`, dll.), dan proposal
(Tabel 3, Subbab 2.5.2, Tabel 4) menetapkan berkas JSONL sebagai penyimpanan
utama.

**Keputusan.** Menyimpan seluruh observasi, statistik CUSUM, pembaruan ambang,
dan log keputusan ke **berkas JSONL append-only per sesi** (`mode='x'`, flush
tiap baris, dijaga `InstanceLock` pada `logs/collector.lock`), disertai
checkpoint state atomik (`state/runtime_state.json`) untuk pemulihan restart
serta **indeks analitik SQLite WAL / pandas opsional** untuk kueri dashboard
dan uji statistik.

**Alternatif ditolak.**
- *SQLite sebagai satu-satunya penyimpanan primer*: memutus kompatibilitas
  langsung dengan format dan skrip analisis `Kolektor_Baseline/` serta tidak
  selaras dengan Tabel 3 proposal.
- *InfluxDB / TimescaleDB*: menambah beban operasional layanan tambahan pada
  server kontroler mini-PC / Raspberry Pi.

**Konsekuensi.**
- (+) 100% kompatibel dengan `collector.py` dan `analyze_baseline.py`, sangat
  ringan (~25–35 MB/hari mentah, ~3–5 MB `.jsonl.gz`), mudah diarsip dan
  direplay deterministik.
- (−) Kueri agregasi SQL/dashboard memerlukan tahap pengindeksan ringan ke
  SQLite WAL / `pandas`.

---

## ADR-08 — `TIDAK_DIKETAHUI` diperlakukan `SEHAT` sementara

**Konteks.** Saat kontroler baru menyala atau jalur manajemen ke router sempat
putus (`> K` siklus), tidak ada sampel valid. Menganggap semua jalur
`DIEVAKUASI` akan memicu evakuasi palsu tanpa bukti.

**Keputusan.** Status `TIDAK_DIKETAHUI` diperlakukan sebagai `SEHAT` oleh peta
aksi (`provisional = true`) dan tidak memicu penulisan ke router sampai
terkumpul `k` siklus valid.

**Alternatif ditolak.** *Langsung mengevakuasi jalur saat probe hilang*: rawan
evakuasi massal akibat gangguan lokal pada koneksi manajemen.

**Konsekuensi.**
- (+) Mencegah evakuasi palsu akibat kegagalan alat ukur/manajemen.
- (−) Risiko membawa beban di jalur buruk selama masa buta; dimitigasi dengan
  alarm `BLIND` dan pemantauan koneksi API-SSL.

---

## ADR-09 — Penulisan berbasis kejadian (*event-driven*), bukan periodik

**Konteks.** Menulis konfigurasi mangle ke router setiap siklus `Δt ≈ 6 s`
meski pemetaan tidak berubah membebani router, menaikkan risiko galat API, dan
mengaburkan audit `F`.

**Keputusan.** Aktuator hanya memanggil `/ip/firewall/mangle/set` ketika
`bucket_delta` tidak kosong (terjadi perubahan pemetaan aktual).

**Alternatif ditolak.** *Sinkronisasi tulis periodik tiap siklus*: tidak perlu
dan mengaburkan sebab-akibat perubahan konfigurasi.

**Konsekuensi.**
- (+) 0 panggilan tulis pada operasi stabil; log `decision_log` bersih.
- (−) Membutuhkan rekonsiliasi baca saat startup atau setelah router reboot.

---

## ADR-10 — Satu penulis keputusan (*single writer*)

**Konteks.** Banyak modul membutuhkan akses baca ke router (C2 untuk `/ping`,
C11 untuk tabel koneksi/antarmuka), namun akses tulis harus terkendali ketat.

**Keputusan.** Kredensial `ctrl-ro` (read-only + `test`) dipisahkan dari
`ctrl-rw` (hak tulis terbatas mangle PCC). Hanya C9 (`Actuator adapter`) yang
memegang `ctrl-rw`, dan seluruh panggilan tulis wajib melewati validasi C8
(`Safety supervisor`).

**Alternatif ditolak.** *Satu akun admin bersama untuk semua modul*: melanggar
prinsip hak minimum dan tidak memiliki gerbang validasi tunggal.

**Konsekuensi.**
- (+) Invarian S1–S7, pembatasan laju tulis, dan rollback terpusat di C8–C9.
- (−) Pengelolaan dua pasangan kredensial pada `/etc/ctrl/ctrl.env`.

---

## ADR-11 — Modul kebijakan yang dapat dipertukarkan

**Konteks.** Desain eksperimen (Tabel 8) membandingkan skenario `A`, `B`, `C`,
`D`, dan `E` pada deret probe yang identik.

**Keputusan.** C4 dan C5 dirancang dengan antarmuka standar
`decide(state, sample, params) -> transition?` yang dipilih melalui
`scenario.name`, sedangkan mode bayangan dan replay menggunakan adapter `null`.

**Alternatif ditolak.** *Cabang kode terpisah per skenario*: rawan perbedaan
implementasi halus yang membuat perbandingan antar-kebijakan tidak adil.

**Konsekuensi.**
- (+) Perbedaan `E`, `U`, `F` murni berasal dari aturan keputusan.
- (−) Antarmuka C4–C5 harus dijaga stabil selama eksperimen.

---

## ADR-12 — Konfigurasi berversi, kredensial di environment

**Konteks.** Setiap hasil eksperimen harus dapat direproduksi ulang tanpa
membocorkan kata sandi router ke repositori kode.

**Keputusan.** Parameter sistem disimpan pada `config/site.yaml` berversi
(`config_version` + hash SHA-256 dicatat di JSONL), sedangkan `ROS_HOST`,
`ROS_RO_USER/PASS`, dan `ROS_RW_USER/PASS` hanya berada di `/etc/ctrl/ctrl.env`
(izin `600`).

**Alternatif ditolak.** *Menanamkan parameter atau kredensial di dalam kode*:
berisiko kebocoran rahasia dan menyulitkan audit konfigurasi historis.

**Konsekuensi.**
- (+) Setiap sesi pengujian tertelusur ke satu versi konfigurasi pasti.
- (−) Membutuhkan disiplin validasi skema pada C14.

---

## ADR-13 — RouterOS API-SSL (`librouteros`) & `/ping` dari router, bukan REST API / NIC probe terpisah

**Konteks.** Rancangan awal mempertimbangkan RouterOS REST API (`https :443`)
dan pengiriman probe ICMP dari NIC kedua kontroler (VLAN probe terpisah +
`SO_BINDTODEVICE`). Namun verifikasi pra-penelitian pada lokasi RT/RW Net
(Subbab 2.3.1, Tabel 3, Subbab 2.5.1, dan `Kolektor_Baseline/collector.py`)
membuktikan bahwa REST API tidak dapat diakses dari luar jaringan router,
sementara penambahan NIC/perangkat probe pada jalur data produksi menambah
kompleksitas topologi tanpa manfaat esensial.

**Keputusan.** Seluruh komunikasi baca, pemicu `/ping count=1 interface=<wan>`,
dan penulisan `new-routing-mark` dilakukan melalui **RouterOS API-SSL (port
8729)** memakai pustaka **`librouteros ≥ 3.2`** pada satu jalur manajemen.

**Alternatif ditolak.**
- *RouterOS REST API (`:443`)*: terbukti tidak dapat digunakan dari luar
  jaringan pada verifikasi pra-penelitian.
- *NIC probe kedua + VLAN 97 + policy routing khusus*: menambah perangkat/konfig
  pada jaringan produksi dan menyimpang dari kolektor baseline yang sudah
  teruji selama ~106 jam.

**Konsekuensi.**
- (+) Tanpa perangkat tambahan pada jalur data produksi; 100% konsisten dengan
  `collector.py` dan dataset pra-penelitian; parameter `interface=<wan>`
  menjamin probe keluar lewat antarmuka WAN yang tepat (`ether3-ISP-C`,
  `ether1-ISP-A`, `ether2-ISP-B`).
- (−) Eksekusi 6 `/ping` berurutan membatasi interval siklus efektif pada
  `Δt ≈ 6 s` dan menggunakan sedikit CPU router (dipantau via
  `/system/resource/print`).

---

## Ringkasan

| ADR | Keputusan | Alasan utama |
|---|---|---|
| 01 | Kontroler eksternal | independen merek, dapat diuji & diaudit |
| 02 | Data plane mandiri (*fail-static*) | ketersediaan layanan pelanggan |
| 03 | CUSUM dua arah (reset keduanya) | memori bukti + jaminan orde-pertama |
| 04 | Ambang adaptif operasional | adaptif terhadap komitmen koneksi & *headroom* |
| 05 | Peta aksi sadar SRLG | evakuasi Starlink → FO (terbukti korelasi `0,64`) |
| 06 | Kuantisasi minimal-remap | `F` rendah, perubahan PCC minimal |
| 07 | JSONL primer (+ indeks opsional) | selaras `collector.py` & Tabel 3/4 proposal |
| 08 | `TIDAK_DIKETAHUI` = `SEHAT` sementara | cegah evakuasi massal saat gagal manajemen |
| 09 | Penulisan berbasis kejadian | 0 tulis saat stabil, audit `F` bersih |
| 10 | Satu penulis (`ctrl-ro` vs `ctrl-rw`) | hak minimum, invarian S1–S7 & rollback terpusat |
| 11 | Modul kebijakan dapat dipertukarkan | perbandingan adil skenario `A`–`E` |
| 12 | Config berversi, kredensial di `.env` | reproduksibilitas & keamanan |
| 13 | API-SSL (`librouteros`) + router `/ping` | terverifikasi di lapangan, tanpa NIC probe tambahan |

---

## Cek pemahaman

1. Mengapa ADR-07 menetapkan berkas JSONL sebagai penyimpanan primer dan SQLite
   hanya sebagai indeks analitik opsional?
2. Fakta lapangan apa yang melatarbelakangi ADR-13?
3. Mengapa ADR-02 disebut *fail-static* dan bukan *fail-closed*?
4. Bagaimana ADR-04 dan ADR-05 saling melengkapi ketika kedua Starlink mengalami
   hujan bersamaan pada jam sibuk?
5. Mengapa ADR-10 memisahkan kredensial `ctrl-ro` dan `ctrl-rw`?
