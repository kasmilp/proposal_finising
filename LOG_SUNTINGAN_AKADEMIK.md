# Log Suntingan Academic-Humanizer — Proposal Tesis

Artefak: `Proposal_krm_shr_mekanisme_baru.docx`
SHA-256 hasil: `af030fd955df66fa8697ea187d63bf14e2b7df3daf7f739baeabd1598f1fec2c`
Cakupan: seluruh prosa BAB I–BAB II (41 paragraf, 56 suntingan). Tabel, gambar, rumus (55 objek math), dan sitasi (91 bidang CSL Zotero) tidak tersentuh.

## 1. Pola yang dihapus (per jenis)

**Diksi tidak baku / kesalahan bentuk**
- `meningkatnya ketergantungan` → `peningkatan ketergantungan`
- `paling tereksplisitkan` → `paling terlihat`
- `terobservasi` → `teramati`
- `kebururukan probe` → `keburukan probe`
- `kenetralan-vendor mekanisme` → `netralitas vendor dari mekanisme yang diusulkan`
- `batasan-batasan berikut` → `batasan masalah sebagai berikut`
- `didasari tiga pertimbangan` → `didasari oleh tiga pertimbangan`

**Kalimat panjang bertumpuk (Lapisan 2.11) — dipecah:**
- Tujuan umum (`…dengan beberapa tujuan khusus di antaranya.`) dipecah menjadi kalimat pernyataan + daftar tujuan khusus.
- Tahapan NDLC (`…dijabarkan berikut ke dalam enam tahap yang saling berurutan namun dengan sejumlah tahap yang berjalan iteratif.`) dipecah menjadi dua kalimat.
- Pengarang ≠ pelaku (`data plane: ia mengirim probe`) → `data plane. Kontroler tersebut mengirim probe`.
- Anak kalimat panjang 1.2.9 (`…menahan kapasitas jalur sehat, yang kerugiannya kecil…`) → dua kalimat (`…jalur sehat. Kerugian dari kedua jenis kesalahan ini kecil…`).
- `di mana` sebagai pembuka anak kalimat (2.1) → `dalam hal ini`.

**Pengisi dan kopula**
- `adopsi arsitektur multi-ISP telah menjadi` → `arsitektur multi-ISP telah menjadi`
- `Penelitian ini diharapkan memberikan manfaat sebagai berikut.` → `Manfaat yang diharapkan dari penelitian ini adalah sebagai berikut.`
- `luaran utamanya adalah` → `luaran utamanya berupa`
- `Histeresis adalah` → `Histeresis merupakan`; `penyaring keputusan` → `penyaringan keputusan`
- `dipergunakan` → `digunakan`; `seketika` → `secara seketika`; `diukur presisi` → `diukur secara presisi`
- `diacu pada standar` → `mengacu pada standar`
- `Yang menjadikan RouterOS relevan…` → `Faktor yang menjadikan RouterOS relevan…`
- `Dua sifat tambahan penting bagi…` (frasa setengah kalimat) → `Terdapat dua sifat tambahan yang penting bagi…` (berlaku untuk 1.2.2 dan 1.2.4)
- `Kontribusi penelitian terletak pada tiga hal:` → `…tiga hal, yaitu` (konstruksi daftar baku)
- `derivasi asimetri ambang dari biaya alih-alih` → `…dari biaya sebagai pengganti`

**Konjungsi (Lapisan 2.6)**
- `namun secara empiris` / `namun jaringan harus` / `namun rentan` / `namun menahan diri` → `tetapi` / `tetapi` / `tetapi` / `tetapi`
- `sementara Nth` → `sedangkan Nth` (paralelisme `sedangkan` yang sudah dipakai di kalimat itu)
- `tetapi ambang… tetap merupakan` → `akan tetapi ambang… masih merupakan` (menghindari tumpang tindih kata `tetapi`–`tetap`)
- `maupun pengatur waktu tetap` → `dan pengatur waktu tetap`
- `mengingat signifikansi…` → `karena signifikansi…` (akhir kalimat)

**Klaim berlebihan / kata kerja lebih kuat dari buktinya (Lapisan 2.1 + Lapisan 4)**
- `terbukti mampu menggabungkan dua layanan ISP` (sitasi Putra, 2024) → `dilaporkan mampu menggabungkan`
- `Asimetri jelas bermanfaat, tetapi besarnya tidak boleh ditebak; ia harus diturunkan` → `Asimetri tersebut terbukti bermanfaat, tetapi besarnya tidak ditetapkan secara heuristik; besaran tersebut harus diturunkan`
- `dapat diturunkan dan dijelaskan, bukan ditebak` (Manfaat Teoritis) → `…dapat diturunkan dan dijelaskan secara analitis, bukan ditetapkan secara heuristik`
- `Sejauh penelusuran literatur` (formulaik) → `Berdasarkan penelusuran literatur yang telah dilakukan` (2 tempat)

**Pertanyaan rumusan masalah (Lapisan 6.3, metode-sebagai-tujuan)**
- Dibaca ulang sebagai satu pertanyaan yang utuh: `…agar adaptif terhadap degradasi dan pemulihan jalur melalui ambang asimetris, dengan mempertimbangkan risiko antarjalur dan kapasitas cadangan, sehingga dihasilkan rasio PCC…`

**Pola minor lain**
- `kini dipandang` → `dipandang`; `kompleksitas teknis tersendiri` → `kompleksitas teknis`
- `berdasarkan hash` / `statistik-deterministik` → `statis dan deterministik`
- `diakui di literatur` → `diakui dalam literatur`
- `bila pemetaan` → `apabila pemetaan` (mengikuti kebiasaan `apabila` di seluruh naskah)
- `untuk analisis stratifikasi` → `dalam analisis stratifikasi`
- `Jika data berdistribusi normal` → `Apabila data berdistribusi normal` (konsistensi)
- `hasil belum tentu tergeneralisasi` → `hasil belum tentu dapat digeneralisasi`
- `tidak dibahas mendalam` → `tidak dibahas secara mendalam`
- `Skenario E ditambahkan sebagai acuan batas yang mengorbankan…` → `…sebagai acuan batas, yaitu skenario yang mengorbankan…`
- `besarnya asimetri…` penekanan ulang subjek pada strata 2.7.5 dipertahankan; hanya `sedangkan strata cuaca…` → kalimat mandiri agar rentang dua poin tetap paralel.

## 2. Klaim yang dilunakkan atau diberi penunjuk bukti
- Klaim RouterOS (Putra, 2024): `terbukti mampu` → `dilaporkan mampu`.
- Klaim histeresis asimetris pada 1.1: `jelas bermanfaat` → `terbukti bermanfaat` (mengacu pada angka studi pendahuluan di paragraf yang sama).
- Semua angka studi pendahuluan (6,52%; 5,94%; 2,39%; 0,26%; 4,6%; 17,8%; 0,70–0,78; 76%; 12,8; 1,6; 38; 137→90 Mbps; 15 detik; dst.) dipertahankan apa adanya beserta sitasinya.

## 3. Catatan suara/venue
- Register skripsi/tesis Indonesia (EYD, orang-pertama jamak tidak diubah, kalimat pasif dipertahankan).
- Hedging berbasis bukti (`menunjukkan`, `dilaporkan`, `diperkirakan`, `dapat`) dipertahankan, tidak diperkeras.
- Istilah teknis Inggris (*load balancing*, *baseline*, *throughput*, *headroom*, *shadow mode*) dipertahankan; istilah baku (*netral vendor* tetap sebagai istilah, bentuk `kenetralan-vendor` dibetulkan).
- Tidak ada em-dash, emoji, atau simbol dekoratif yang ditambahkan; simbol ilmiah (α, Δt, λ, ±, →, ≈) verbatim.

## 4. Konfirmasi integritas
- **Tidak ada angka, persamaan, atau sitasi yang diubah, ditambah, atau dihapus.**
  Verifikasi otomatis: 55 `m:oMath` identik; 91 bidang `ADDIN CSL_CITATION` identik; 564 `w:fldChar` (TOC/PAGEREF) identik; 11 tabel identik; 363 paragraf identik jumlahnya; daftar angka per paragraf sebelum–sesudah identik (selisih ∅).
- Gambar (13 media), relasi, dan style DOCX tidak berubah; file ditulis ulang dari ZIP sumber dengan anggota identik.
- Pratinjau akhir: buka DOCX lalu tekan Ctrl+A → F9 untuk memperbarui TOC bila nomor halaman bergeser.

---

# Laporan Kedua — `proposal_baru.docx` + Perbaikan Cacat Format Draf Saudara

Artefak:
- `proposal_baru.docx` — SHA-256: `02d60dfa090f2aecc6a61616684f9d90a0bae3ed5e2419da1a18bb8034585733`
- `Proposal_krm_shr_mekanisme_baru.docx` (diperbaiki) — SHA-256: `db46fc3823dfd8f1008aeb6b7ceaa580841fbc28d2375202491f43e8bea02e90`

## A. Reparasi struktural `proposal_baru.docx`
1. **Teks prose 1.1 dipulihkan (5 span)** di sekeliling field sitasi Zotero yang terhapus: `yang berkelanjutan`, `. Untuk mengantisipasi kegagalan tunggal (`, `) kini dipandang sebagai prasyarat…tinggi `, `. Namun, penggabungan dua atau lebih jalur transmisi `, `menghadirkan kompleksitas teknis tersendiri…mendasar `. Sumber: draf saudara pada git HEAD (kalimat pembuka identik antar-draf). Sitasi tidak dipindah.
2. **Entri Daftar Pustaka Akella et al. (2008) ditambahkan** (sebelum Alhabo), dip format plain sesuai entri lain: `Akella, A., Maggs, B., Seshan, S., Shaikh, A., & Sitaraman, R. (2008). On the performance benefits of multihoming route control. *IEEE/ACM Transactions on Networking*, *16*(1), 91–104. https://doi.org/10.1109/TNET.2007.899068` — sebelumnya disitasi di 1.2.5 tanpa entri.
3. **Spasi ganda**: `single point  of failure` (1.1) dan judul `2.3.4  Implementation` — keduanya diperbaiki. Caption `Tabel  N` sengaja tidak disentuh (terkait field).

## B. Suntingan gaya (97 edit, 49 paragraf) — sesuai audit
- **Kalimat panjang dipecah (L2.11):** 124, 125 (×4), 126 (×2), 128 (×4), 129 (×2), 136, 144, 156/158 (×3), 160 (× CRIT split + hapus pembuka `Selain itu`), 164 (×3), 202, 204, 217, 221, 223, 275 (×3), 287 (×2), 315. Titik potong dipilih di batas klausa di luar run italic/rumus/sitasi.
- **Kata kerja klaim diturunkan (L2.1/L4):** `terbukti mampu`→`dilaporkan mampu` (Putra, 2024); `Asimetri jelas bermanfaat`→`Asimetri tersebut terbukti bermanfaat`; gap claim 1.2.7 diberi penunjuk `berdasarkan tinjauan pustaka pada subbab 1.2`; `Sejauh penelusuran literatur`→`Berdasarkan penelusuran literatur yang telah dilakukan` (×1 di draf ini).
- **Besaran samar (L4):** `perbaikan kinerja yang berarti`→`perbaikan kinerja` (Akella tetap disitasi); `banyak digunakan`→`digunakan secara luas`; `sangat ringan`→`ringan`; `outage yang relatif sering`→`outage yang lebih sering dibanding jaringan terestrial`.
- **Kopula/pengisi/konjungsi (48 frasa inventaris lama):** `tereksplisitkan`→`terlihat`, `terobservasi`→`teramati`, `statis-deterministik`→`statis dan deterministik`, `diakui di literatur mutakhir`→`dalam literatur`, `diacu`→`mengacu`, `Yang menjadikan`→`Faktor yang menjadikan`, `Histeresis adalah`→`Histeresis merupakan`, `batasan-batasan`→`batasan masalah`, `bukan ditebak`→`bukan ditetapkan secara heuristik` (×2), `namun`→`tetapi`, `sementara Nth`→`sedangkan Nth`, `bila`→`apabila`, `Jika`→`Apabila`, `mengingat`→`karena`, pembuka `Selain itu` dihapus, `di mana`→`dalam hal ini`, `kenetralan-vendor`→`netralitas vendor`, `kebururukan`→`keburukan`, dll.
- **Register internal (B7):** `Mengikuti format kolektor baseline`→`Mengikuti format rekaman yang digunakan pada studi pendahuluan`.
- **Rumusan masalah (1.3)** dibaca ulang sebagai satu pertanyaan sebab-akibat utuh.
- Sitasi bertumpuk 3 sumber (1.2.6, 1.2.7, 1.2.5) sengaja **tidak** dipecah (register tesis, ketiganya menopang temuan berbeda).

## C. Perbaikan cacat suntingan draf saudara (`Proposal_krm_shr_mekanisme_baru.docx`)
Suntingan putaran pertama ternyata melintasi run italic dan objek rumus pada 12 titik (span digabung ke run pertama → italic rata, posisi rumus bergeser). Diperbaiki:
- **11 paragraf**: italic dipulihkan — `high availability`, `Quality of Service (QoS)`, `ISP`, `LEO`, `GEO` (1.1); `PCC`, `failover` (1.2.3); `overhead` (1.2.5); `load balancing` (1.6.1); `enterprise` (1.7); `data plane` (2.3.2 & 2.5.1); `rollback` (2.3.4); `probe` (2.5.1); `Starlink` (2.6.2); `headroom` (2.7.2 ×2).
- **2.5.5**: posisi rumus dikembalikan → `menjadi bobot target` *w* `dari bobot nominal` *w*⁰ ` (misalnya…)` (sebelumnya kedua rumus berpindah setelah `nominal`).
- Verifikasi: detektor format vs git HEAD → **0 isu**; angka/sitasi/math/tabel identik.

## D. Konfirmasi integritas putaran kedua
- `proposal_baru.docx`: XML well-formed; 56 `m:oMath`, 57 bidang CSL, 10 tabel identik; jumlah paragraf 364→365 (+Akella); seluruh angka data identik — satu-satunya selisih numerik adalah penambahan silang-referensi `subbab 1.2` pada 1.2.7 (usulan) dan angka pada entri pustaka Akella yang ditambahkan.
- Seluruh italic prosa tubuh: **0 kehilangan** (guard skrip memaksa span tidak melintasi run dengan rPr berbeda).
- Sitasi↔pustaka: tidak ada sitasi tanpa entri (selain artefak parser untuk `Duliades Mirsal`, entri memang ada); tidak ada entri menganggur.
- Pratinjau akhir: buka DOCX → Ctrl+A → F9 untuk TOC; periksa visual 1.1 dan 2.5.5 (rumus) sekali.

---

# Laporan Ketiga — Revisi Terminologi (hilangkan *sadar-biaya* / *biaya keputusan* sebagai identitas metode)

Artefak: `proposal_baru.docx` — SHA-256: `570e6792b93661b637def6a5c6781df4a766fb0dbc46fae67a59248965812ad3`
Rujukan: rekomendasi penelaah struktur (istilah utama → *ambang adaptif berbasis kondisi operasional*).

## A. Diganti (label/judul identitas — 19 titik, 14 paragraf)
| Sebelum | Sesudah | Lokasi |
|---|---|---|
| Komitmen Per-Koneksi **dan Biaya Keputusan** | Komitmen Per-Koneksi **dalam Keputusan Pembagian Beban** | judul + TOC 1.2.9 |
| Integrasi CUSUM Dua Arah dan **Ambang Sadar-Biaya** | …dan **Penentuan Ambang Adaptif** | judul + TOC 1.2.10 |
| Perancangan Ambang Histeresis Asimetris **Sadar-Biaya** | **Penentuan** Ambang Histeresis Asimetris **secara Adaptif** | judul + TOC 2.5.4 |
| Diagram integrasi lapisan keputusan **sadar-biaya** | …lapisan keputusan **dengan ambang adaptif** | caption + TOC Gbr 5 |
| …histeresis asimetris sekuensial **sadar-biaya** (×3) | …sekuensial **dengan ambang adaptif** (di 1.1 memakai nama lengkap *…dengan ambang adaptif berbasis kondisi operasional*) | 1.1 usulan, 1.5, 2.1 |
| **ambang sadar-biaya** (×3) | **ambang adaptif** | 2.5.3 rujukan, 2.5.4 narasi (†), Tabel 1 |
| ambang asimetris **sadar-biaya** (×3) | ambang asimetris **adaptif** | Tabel 7, Tabel 8 (skenario D), Tabel 9 (ringkasan H1) |
| harus diturunkan **dari biaya keputusan dan** ketersediaan kapasitas | harus diturunkan **dari ketepatan deteksi, keterlambatan keputusan, dan** ketersediaan kapasitas | 1.1 |
| menyesuaikan asimetri **sesuai biaya keputusan** | menyesuaikan asimetri **menurut kondisi operasional dan kapasitas jalur** | 2.5.3 |
(†) 2.5.4: `…secara otomatis dari biaya dan headroom` → `…secara otomatis dari fungsi objektif dan headroom` — tetap merujuk rumus tanpa label biaya.

## B. Dipertahankan (konteks matematis / gap literatur — batasan 4)
- 2.5.4: definisi fungsi objektif (`biaya harapan per siklus = biaya keputusan salah × laju alarm palsu + biaya penundaan × tunda deteksi`), definisi simbol (ν, C_m, C_d), dan dua paragraf `Biaya keputusan salahnya adalah…`.
- Daftar derivasi yang langsung merujuk rumus: `menurunkan ambang…dari biaya keputusan salah, biaya penundaan, dan headroom` (1.1 kontribusi, 1.2.10, tujuan-2 di 1.5).
- H1 di 1.4 (batasan 3: hipotesis tidak diubah) — ringkasan H1 di Tabel 9 hanya menyesuaikan kata sifat agar konsisten dengan skenario D.
- Kritik literatur `tanpa dikaitkan dengan biaya keputusan yang sesungguhnya` (1.1) dan 2 sel gap di Lampiran — deskripsi karya terdahulu, bukan nama metode.
- Kata `penalti`: tidak ditemukan di naskah (0 kemunculan).

## C. Batasan yang dipenuhi
1. Arsitektur/alur/algoritma/komponen: tidak ada perubahan (teks perubahan hanya label, kata sifat, dan dua kalimat framing).
2. CUSUM dua arah, histeresis asimetris, komitmen per-koneksi, λ, umur koneksi, headroom, peta aksi, SRLG, kuantisasi hash, PCC MikroTik, nftables: seluruhnya utuh.
3. Rumus, variabel, parameter, hasil ukur, hipotesis, skenario: identik — verifikasi otomatis: 56 objek `m:oMath`, 57 sitasi CSL, 231 `w:fldChar`, 10 tabel; selisih angka per paragraf **∅**; italic prosa **0 kehilangan**; 14 paragraf berubah.
4. Dasar matematis tetap; biaya hanya tersisa pada konteks matematis dan gap literatur (10 kemunculan, semuanya terdaftar di B).
5. Selarasan: judul subbab + TOC + caption Gbr 5 + Tabel 1/7/8/9 + narasi 1.1/1.5/2.1/2.5.3/2.5.4 semua ikut berubah.
6. Judul utama sampul tidak mengandung *sadar-biaya* dan tidak disentuh.
7. Novelty tetap pada penentuan ambang histeresis asimetris adaptif berdasarkan dinamika operasional dan komitmen per-koneksi (framing 1.1 dan 1.2.10 mempertahankan seluruh rantai mekanisme).

---

# Laporan Keempat — Contoh Narasi Penelaah Diterapkan (subbab 1.2.10 & 2.5.4)

Artefak: `proposal_baru.docx` — SHA-256: `fa113c6007d668372b5463e528312763cb7cb31b66c318d8935f06a49661430c`
5 suntingan framing (3 paragraf berubah); seluruh batasan Laporan Ketiga berlaku tanpa perubahan.

## Perubahan
| # | Lokasi | Sebelum → Sesudah | Alasan akademik |
|---|---|---|---|
| 1 | 1.2.10 kalimat pembuka | `menyatukan mekanisme pada subbab sebelumnya` → `mengintegrasikan deteksi perubahan sekuensial menggunakan CUSUM dua arah dengan mekanisme penentuan ambang histeresis secara adaptif` | pembuka subbab kini menyebut dua komponen inti sekaligus (sesuai contoh penelaah) |
| 2 | 1.2.10 kalimat ambang | `menurunkan ambang…dari biaya keputusan salah, biaya penundaan, divergensi informasi, dan headroom` → `Penentuan ambang…dilakukan secara terpisah dengan mempertimbangkan karakteristik komitmen per-koneksi, laju kedatangan koneksi baru, umur koneksi, divergensi informasi, serta headroom yang diperbarui pada loop lambat` | contoh narasi penelaah; istilah biaya beralih ke rumus 2.5.4 (batasan 4) |
| 3 | 1.2.10 kalimat payoff (baru) | — → `Perbedaan kondisi tersebut menentukan tingkat ketelitian…ambang tidak ditetapkan sebagai nilai tetap, melainkan disesuaikan dengan dinamika operasional jaringan.` | kalimat pengikat novelty: ambang dinamis, bukan tetap |
| 4 | 2.5.4 kalimat pembuka | `meminimalkan biaya harapan per siklus, yaitu biaya keputusan salah dikalikan laju alarm palsu…` → `fungsi objektif yang mempertimbangkan keseimbangan antara ketepatan deteksi perubahan jalur, keterlambatan pengambilan keputusan, dan pemanfaatan kapasitas jaringan` | framing kualitatif objektif; **rumus, definisi simbol ν/C_m/C_d, dan definisi biaya per arah tetap utuh di paragraf sesudahnya** |
| 5 | 2.5.4 pengantar dua ambang | `Kedua arah memiliki struktur biaya yang berlawanan sehingga menghasilkan ambang yang berbeda:` → `Kedua arah transisi memiliki karakteristik operasional yang berlawanan, sehingga masing-masing memperoleh ambang tersendiri:` | framing operasional; definisi `Biaya keputusan salahnya adalah…` per arah tidak diubah |

## Sisa istilah (8 kemunculan `biaya keputusan` + `biaya satu keputusan salah`) — semua kelas retensi
1.1 prior-art (`tanpa dikaitkan dengan biaya keputusan yang sesungguhnya`); 1.1 kontribusi & tujuan-2 (`menurunkan ambang…dari biaya keputusan salah, biaya penundaan, dan headroom` — daftar istilah rumus); H1 di 1.4 (hipotesis); 2.5.4 simbol & dua definisi per arah (matematis); 2 sel gap Lampiran (karya terdahulu).

## Verifikasi
- 56 `m:oMath`, 57 sitasi CSL, 231 `w:fldChar`, 10 tabel, 365 paragraf: identik; selisih angka per paragraf **∅**; italic prosa **0 kehilangan**; XML well-formed; `sadar-biaya` = 0.
- Probe M target, LLR, CUSUM dua arah, peta aksi, SRLG, kuantisasi hash, aktuator, λ, umur koneksi, headroom, definisi biaya per arah: seluruhnya dipertahankan.

---

# Laporan Kelima — Penyeragaman Istilah Utama (satu istilah baku per konsep)

Artefak: `proposal_baru.docx` — SHA-256: `be721671c2f4594b3048312e16b52ffd6111efde9a4ee70c574a93f8d931e131`
18 penerapan (14 paragraf) atas 15 suntingan penyeragaman.

## A. Daftar istilah baku
| Istilah baku | Definisi | Penggunaan wajib |
|---|---|---|
| **Histeresis Asimetris Sekuensial dengan Ambang Adaptif Berbasis Kondisi Operasional** | nama lengkap metode usulan: deteksi sekuensial (CUSUM dua arah) + histeresis asimetris yang ambangnya diturunkan dari kondisi operasional jaringan | kalimat usulan 1.1, rumusan 1.3, tujuan umum 1.5, luaran 2.1 |
| **ambang adaptif berbasis kondisi operasional** | bentuk baku konsep ambang (tanpa kata *biaya* sebagai identitas) | H1 di 1.4, judul + TOC 1.2.10 & 2.5.4, caption + TOC Gbr 5, narasi 1.2.10 & 2.5.4, Tabel 7/8/9 |
| **ambang adaptif** | bentuk ringkas baku — hanya untuk rujukan intra-subbab setelah istilah penuh didefinisikan | narasi 2.5.3 & 2.5.4, Tabel 1 |
| **histeresis asimetris sekuensial** | nama mekanisme inti (konsisten dengan judul tesis) | judul tesis, 1.1/1.5/2.1 |
| **CUSUM dua arah · histeresis asimetris · komitmen per-koneksi · kapasitas cadangan (*headroom*) · peta aksi · SRLG (*Shared Risk Link Group*) · kuantisasi hash · penyesuaian rasio PCC** | istilah teknis (pertahanan sesuai ketentuan 3) | konsisten di seluruh bab |
| **fungsi objektif · biaya keputusan salah · biaya penundaan** | istilah matematis — hanya di rumus/definisi 2.5.4, daftar derivasi yang merujuk rumus, landasan teoretis H1, dan gap literatur | 8 sisa `biaya keputusan` + `biaya komitmen` (2) + `dari biaya` (4) — semuanya kelas retensi |

## B. Varian yang dihapus (18 penerapan)
- `ambang asimetris` (5×) → baku: rumusan 1.3 (jadi nama lengkap metode), H1 (kata benda saja; klaim/variabel/pembanding tak berubah), Tabel 7/8/9.
- `ambang histeresis … secara adaptif` (4×) → baku: judul + TOC 2.5.4 (`Penentuan Ambang Adaptif Berbasis Kondisi Operasional`), narasi 1.2.10, pembuka 2.5.4.
- `secara adaptif` sebagai label judul (3×) → dihapus sebagai varian.
- Bentuk pendek tidak baku di 1.5 & 2.1 → nama lengkap metode.
- Kontribusi: `derivasi asimetri ambang dari biaya` → `dari fungsi objektif`.
- Novelty 1.2.10: `dari biaya komitmen per-koneksi dan headroom` → `dari dinamika operasional jalur, komitmen per-koneksi, dan headroom` (selaras target novelty: dinamika operasional + komitmen per-koneksi).
- Manfaat praktis: `ambang yang dapat dijelaskan dari biaya` → `ambang yang diturunkan dari kondisi operasional jalur`.
- `sadar-biaya`, `berbasis biaya keputusan`, `penalti`: 0 kemunculan.

## C. Catatan ketentuan
- **H1**: hanya kata benda diseragamkan (`Ambang asimetris` → `Ambang adaptif berbasis kondisi operasional`); klaim, variabel E/U/F, pembanding, dan dasar derivasi (`diturunkan dari biaya keputusan` = landasan teoretis, ketentuan 7) tidak berubah; Tabel 9 diselaraskan dengan H1.
- Rumus, simbol, parameter, hasil, skenario, arsitektur: tidak tersentuh — verifikasi: 56 `m:oMath`, 57 sitasi CSL, 231 `w:fldChar`, 10 tabel identik; selisih angka per paragraf **∅**; italic **0 kehilangan**; tidak ada duplikasi frasa hasil suntingan; XML well-formed.

---

# Laporan Keenam — Perbaikan Keterangan Gambar & Tabel (label + nomor + nama + kalimat penjelas)

Artefak: `proposal_baru.docx` — SHA-256: `a10f77756e69ead501e0c1d475150bcdefd2c56c34dbb2ccf9ddadbccbd9d70e`
20 caption diperbaiki + 9 entri Daftar Tabel dirapikan (29 paragraf berubah).

## A. Temuan (defek sudah ada sejak HEAD — bukan akibat suntingan sebelumnya)
1. **Caption gambar (11)** hanya berisi `SEQ` + `. Nama` — kata label `Gambar` tidak pernah diketik (tampil: `1. Flowchart PCC`).
2. **Caption tabel (9)** hanya berisi angka `SEQ` saja (tampil: `1`) — label `Tabel` **dan nama tidak ada sama sekali**.
3. Tidak ada penjelasan kalimat pada caption mana pun.
4. Daftar Isi/Tabel/Gambar **di-flatten menjadi teks statis** (231 `fldChar` = 20 SEQ + 171 sitasi; nol field TOC/PAGEREF) — perubahan caption tidak akan ter-update otomatis lewat F9 pada bagian daftar; spasi ganda `Tabel  1.` pada 9 entri daftar.

## B. Perubahan diterapkan
- **20 caption** kini berformat `Label + nomor (SEQ) + nama + kalimat penjelas.`
  - 11 gambar: `Gambar N. Nama. <kalimat penjelas>` — label `Gambar ` diketik sebelum field SEQ; kalimat di-append dengan format (bold) yang sama dengan nama.
  - 9 tabel: `Tabel N. Nama. <kalimat penjelas>` — label `Tabel ` + nama dipulihkan (nama diambil verbatim dari entri Daftar Tabel yang ada), lalu kalimat penjelas.
- **Kalimat penjelas** seluruhnya berbasis fakta naskah (tanpa angka hasil baru): alur PCC, pemilihan metode, langkah CUSUM, perbandingan aturan histeresis, rantai integrasi, NDLC, lokasi, arsitektur, ERD/JSONL, kurva E–U (sesi 13 & 25 November), loop cepat–lambat; jadwal NDLC 3 bulan, spesifikasi alat, skema kolom, kalibrasi q₀, LLR/tunda deteksi, variabel penelitian, lima skenario, uji hipotesis.
- **9 entri Daftar Tabel** `Tabel  N.` → `Tabel N.` (spasi ganda dinormalkan). Entri daftar tetap **nomor + nama** (ringkas, sesuai konvensi); kalimat penjelas berada pada keterangan badan.

## C. Verifikasi
- XML well-formed; 56 `m:oMath`, 57 sitasi CSL, **231 `w:fldChar` identik** (tambahan caption murni teks biasa, nol field baru), 10 tabel, 365 paragraf identik.
- Label ketik: `Gambar ` ×11, `Tabel ` ×9; sisa spasi ganda `Tabel  ` = 0.
- Selisih angka pada paragraf caption = digit yang memang sudah ada di naskah (nama caption `3 bulan`, `q₀`; kalimat `sesi 13/25 November`, `H1/H2`) — **tidak ada angka hasil yang diubah**.
- Italic prosa **0 kehilangan**; anggota ZIP identik.
- Catatan: teks Daftar Isi/Tabel/Gambar statis — bila naskah diedit di Word, perbarui entri daftar secara manual (F9 hanya me-nomori ulang field SEQ caption).

---

# Laporan Ketujuh — Format Keterangan Dinormalisasi: `Gambar N. Nama.` / `Tabel N. Nama.`

Artefak: `proposal_baru.docx` — SHA-256: `6f6c5e936c1e4e9133149db46435e1c231b7fb1da99af465eef56a815a9f96eb`
20 caption dinormalisasi: kalimat penjelas dihapus, yang tersisa **label + nomor SEQ + nama + titik**.
- Contoh hasil: `Gambar 1. Flowchart PCC.` … `Gambar 11. Main flowchart sistem (loop cepat dan loop lambat).`; `Tabel 1. Jadwal penelitian selama 3 bulan mengikuti tahapan NDLC.` … `Tabel 9. Uji Hipotesis.`
- Label `Gambar ` (×11) dan `Tabel ` (×9) tetap teks ketik di depan field SEQ; penomoran tetap otomatis.
- Verifikasi: XML well-formed; 56 `m:oMath`, 57 sitasi CSL, 231 `w:fldChar`, 10 tabel, 365 paragraf identik; 20 paragraf berubah (hanya caption); italic **0 kehilangan**; digit yang terhapus (`13`, `25`, `H1`, `H2`) berasal dari kalimat yang memang dihapus — tidak ada angka hasil yang diubah.

---

# Laporan Kedelapan — Penyelarasan Rumus Proposal dengan Data Terukur (`studi_kasus/`)

Artefak: `proposal_baru.docx` — SHA-256: `341cc06c633efa4f9cf4d9c7a69fce27bdf93307b56fed3cade5c09123a9df7d`
Backup sebelum patch: `proposal_baru.pre_selaras.bak.docx` — SHA-256: `6f6c5e936c1e4e9133149db46435e1c231b7fb1da99af465eef56a815a9f96eb` (= artefak Laporan Ketujuh, utuh).
Basis audit: `pembelajaran_proposal/studi_kasus/04_CEK_SELARAS_PROPOSAL.md`.

## A. Verdict audit
Inti CUSUM **identik** dengan implementasi acuan (`pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py`): 7 elemen sesuai (statistik dua arah, batas bawah nol, ambang asimetris, aturan transisi, reset, LLR, tunda Lorden). Ditemukan 8 titik yang perlu diselaraskan (S1–S8); semuanya diperbaiki **dengan teks**, tanpa mengubah satu pun rumus, angka tabel, atau sitasi.

## B. Perubahan (8 titik, 19 blok diff teks)
| # | Lokasi | Sebelum → Sesudah | Alasan |
|---|---|---|---|
| **S1a** | 2.5.3 pembuka | `Δt ≈ 2,3 detik` → `Δt ≈ 6 detik pada kolektor baseline` | laju siklus kolektor nyata |
| **S1b+S2** | 2.5.3 definisi sampel buruk | `interval efektif sedikit di atas 2 detik`; `median 30 sampel terakhir` → `…di atas 6 detik`; `median bergulir 900 detik terakhir (sekitar 150 siklus pada Δt = 6 detik)` | jendela median aktual 900 s |
| **S1c** | pengantar Tabel 6 | — → catatan bahwa tunda tabel dihitung dengan Δt = 2,3 s dan karena sebanding Δt, nilai absolutnya dihitung ulang pada Simulation Prototyping | mencegah tunda dibaca sebagai nilai final |
| **S3** | 2.5.3 asal p1 | — → `p1 diestimasi secara empiris dari laju bit buruk pada siklus berat (kehilangan ≥ 50% atau RTT > median + 100 ms); p1 = 0,25 pada Tabel 6 berkedudukan sebagai nilai model awal` | prosedur estimator q1 aktual |
| **S4** | 2.5.3 LLR | — → varian per pola memberi tiga nilai untuk M = 2, `ℓ(b) = b·ln(q1/q0) + (M−b)·ln((1−q1)/(1−q0))`, b = 0,1,2; varian dua nilai tetap tersedia dan mode dicatat | mode LLR kolektor |
| **S5** | 2.5.3 aturan reset (2 tempat) | `(lalu S↑ di-reset)` / `(lalu S↓ di-reset)` → `(lalu kedua statistik S↓ dan S↑ di-reset)` | reset aktual membersihkan kedua statistik |
| **S6** | Tabel variabel terikat | `Paparan E (porsi beban pada jalur terdegradasi)` → `Paparan E (porsi koneksi baru pada jalur terdegradasi; pada replay dihitung per siklus probe sebagai padanannya)` | definisi E pada metrik |
| **S7** | 2.7.4 | — → `F pada replay adalah transisi status per jam (padanan satu perubahan pemetaan); pada fase aktif F juga mencakup remap kelompok dari loop lambat, keduanya dilaporkan terpisah` | membedakan F replay vs fase aktif |
| **S8** | 2.5.3 kalibrasi q₀ | — → `angka tabel adalah sebaran pola, kolektor mengagregasi q0 per bit target (q0,b); kedua basis dilaporkan terpisah dan disatukan pada Simulation Prototyping` | perbedaan basis q₀ pola vs per bit |

## C. Konfirmasi integritas
- **Angka, persamaan, sitasi tidak berubah.** Diff teks backup→patch = 19 blok, seluruhnya sisipan/penggantian kata di atas; **nol penghapusan**.
- `m:oMath` 42 → 44: dua penambahan adalah simbol `S↓`/`S↑` pada kalimat reset (S5); seluruh 42 formula lama identik.
- Tabel: 10 tabel, 76 baris, 76 sel — **hanya 1 sel prosa** berubah (S6); seluruh sel angka Tabel 5/6 identik.
- `zip test` OK (38 entri), semua XML/RELS well-formed, `<m:oMath>` seimbang, `<w:r>` seimbang (2196/2196).
- Uji Word COM: dokumen terbuka normal (41 halaman), disimpan ulang tanpa galat; 8 kata kunci hasil patch ditemukan di teks Word.

## D. Catatan
- Satu-satunya em-dash di `word/document.xml` berada di `w:instrText` sitasi CSL — tidak disentuh sesuai ketentuan.
- Tidak ada perubahan pada `Proposal_krm_shr_mekanisme_baru.docx`.

---

# Laporan Kesembilan — Perbaikan Penomoran Halaman dan Keterangan yang Terpisah

Artefak: `proposal_baru.docx` — SHA-256: `9f0beb8d92dc41e7d5f7be1517ecf683a368b4ed754837a4e07e60dc0aa28fe1`
Titik awal: artefak Laporan Kedelapan (`341cc06c…`), tersimpan di riwayat git (commit `925c951`).

## A. Temuan
1. **Nomor halaman tidak sesuai daftar.** Header mencetak `ii–vi` untuk bagian awal dan `8–41` untuk badan, sedangkan Daftar Isi menunjuk `1–33`. Penyebab: tidak ada `pgNumType` sehingga penomoran berjalan terus dari sampul.
2. **Halaman pertama tiap bab tanpa nomor** karena `titlePg` dipasang pada ketiga section badan (BAB I, Daftar Pustaka, Lampiran) dengan header halaman pertama kosong.
3. **Nomor daftar basi.** 57 entri Daftar Isi/Tabel/Gambar tidak cocok dengan posisi sebenarnya (mis. `1.2.7` tertulis 8, seharusnya 7).
4. **Tujuh keterangan terpisah dari objeknya** akibat terpotong pergantian halaman: Gambar 7, 8, 9, 11 dan Tabel 2, 3, 9.

## B. Perbaikan
- **Penomoran**: section bagian awal diberi `pgNumType fmt="lowerRoman" start="1"` (sampul tetap tanpa nomor); section badan diberi `pgNumType fmt="decimal" start="1"`; `titlePg` dihapus dari tiga section badan sehingga nomor tampil di halaman pertama bab.
- **Sinkronisasi daftar**: 57 nomor diperbarui pada putaran pertama; setelah caption dirapikan (halaman bertambah 41 → 42), 20 nomor dihitung ulang dari tata letak final.
- **Caption menempel**: `w:keepNext` pada 8 paragraf — paragraf gambar (Gambar 7, 8, 9, 11, termasuk satu paragraf kosong di antaranya) dan paragraf caption tabel (Tabel 2, 3, 9).

## C. Verifikasi
- PDF ekspor: **42 halaman**; sampul tanpa nomor; `i–v` (hlm. 2–6); `1–36` berurutan pada badan (hlm. 7–42), termasuk halaman pertama BAB I (`1`), BAB II (`13`), Daftar Pustaka (`30`), dan Lampiran (`33`).
- Daftar Isi: **60/60 entri cocok** dengan halaman heading; Daftar Tabel/Gambar: **20/20 cocok**.
- Caption: **0 dari 10** caption gambar terpisah; **0 dari 9** caption tabel terpisah dari baris pertama tabel.
- Integritas: 44 `m:oMath`, 57 sitasi CSL, 10 tabel/76 baris, 13 gambar — tidak berubah; seluruh sel tabel identik dengan versi sebelum perbaikan halaman; paragraf 736 → 736.
- Teks isi tidak disentuh: satu-satunya perubahan teks adalah angka pada baris Daftar Isi/Tabel/Gambar.

---

# Laporan Kepuluh — Penyelarasan Istilah pada Lima Gambar, Tiga Suntingan Teks, dan Sinkronisasi Halaman `.bak`

Artefak: `proposal_baru.pre_selaras.bak.docx` — SHA-256: `642fe813d78c070db2817ad66d150809e44b9ab819cf908be3bc9f90663576a9`
Titik awal: `.bak` pra-selaras (`1dc543c7…`) + isi Laporan Kedelapan–Kesembilan dari `proposal_baru.docx` (`9f0beb8d…`, tidak berubah).
Berkas pendamping: `daftar_istilah_baku.md`.

## A. Tiga suntingan teks (paragraf 126, 129, 160)
| # | Lokasi | Sebelum → Sesudah | Alasan |
|---|---|---|---|
| T1 | 1.2 (tinjauan pustaka) | `alokasi yang sadar-kondisi … dalam literatur mutakhir` → `menyesuaikan alokasi dengan kondisi jalur … dalam literatur terbaru` | istilah bukan baku + catatan gaya [L1] |
| T2 | 1.1 (pemakaian pertama `headroom`) | `… biaya penundaan, dan headroom kapasitas.` → `… biaya penundaan, dan kapasitas cadangan (headroom).` | gloss pada pemakaian pertama |
| T3 | 1.2.9 | `kapasitas cadangan (headroom) besar` → `kapasitas cadangan headroom besar` | hapus gloss ganda |

## B. Lima gambar (edit piksel; skrip render sumber tidak tersedia di repo)
| Gambar | Media | Sebelum → Sesudah | Metode & bukti |
|---|---|---|---|
| G2 | image4 | `– histeresis asimetris sadar-biaya` → `– histeresis asimetris sekuensial` | fit Georgia 14 (skor 2 vs target 205×14), baseline anchor, isi kotak putih |
| G5 | image7 | judul box `Ambang sadar-biaya` → `Ambang adaptif` | fit Calibri 41 (skor 2 vs 336×35), baris rumus `h↓, h↑ = f(C…)` di bawah tidak tersentuh |
| G6 | image8 | `3. Prototyping` → dua baris `3. Simulation` / `Prototyping`; `Uji algoritma ALQI` → `Uji lapisan keputusan` | DejaVuSans-Bold 15 + Calibri 13; baseline [58,8 · 75,2 · 91,8 · 108,2] (pitch 16,5); erasing per baris menghindari busur lingkaran & ujung panah |
| G8 | image10 | `CUSUM dua arah · ambang sadar-biaya` → `… ambang adaptif` | strip hitam: ink abu (40–200) vs bg (<25); kata terukur x612–706 (w95, h19); fit Tahoma 19 (skor 1); hapus dgn hitam |
| G11 | image13 | `Readroom H` → `Headroom H` | fit Georgia Italic 15 (w74); ditempatkan agar jarak ke `H` berikutnya 7 px |

- Gambar lain (G1, G3, G4, G7, G9, G10) terverifikasi bersih — tanpa perubahan.
- Insiden G8: kesalahan polaritas awal (bg hitam hitung sbg teks) sempat menghapus kata `API-SSL` pada baris di atasnya; dipulihkan dari sumber orisinal (`figs/image10.png`) dan diulang dgn polaritas benar. Verifikasi kolom pascapersiapan: residu nol.

## C. Halaman (sinkronisasi)
- Pembangunan ulang `.bak` memakai `word/document.xml` basis `proposal_baru.docx`, sehingga perbaikan `pgNumType`, `titlePg`, dan `keepNext` Laporan Kesembilan ikut terbawa.
- Buka–simpan via Word COM (Word 16.0): 157 field terbaca; **PAGES = 42**; sampul tanpa nomor; badan `1–36` (hlm. 7–42).
- Sinkronisasi daftar vs posisi aktual dari Word: Daftar Isi **56/56 cocok (selisih 0)**; Daftar Tabel **9/9**; Daftar Gambar **11/11**.
- `TablesOfContents.Count = 0`: Daftar Isi berupa teks statis dengan field `PAGEREF`, jadi sinkronisasi diverifikasi langsung terhadap posisi heading/caption, bukan lewat `.Update()` TOC.

## D. Verifikasi integritas
- Struktur: 771 `w:p`, 58 `m:oMath`, 462 `w:fldChar`, 10 tabel, 154 `w:instrText`, 20 field `SEQ`, 449 run italic — identik dgn basis. Run 2196 → 2194 = penggabungan/pemisahan run berformat sama oleh Word (paragraf 173, 399, 451, 457); teks & format tidak berubah.
- Teks: `sadar-kondisi` 0, `literatur mutakhir` 0, gloss `(headroom)` tepat 1, `cadanganheadroom` 0 (spasi dipulihkan dgn `xml:space="preserve"` dan lolos uji simpan ulang Word).
- Media: 5 gambar hasil edit SHA cocok dgn berkas kerja (`0525eb5d…`, `5f41068d…`, `bad525ac…`, `9ca5989d…`, `f235a6d2…`); 8 gambar lain identik dgn basis.
- `zip test` OK; seluruh XML well-formed; pemeriksaan visual komposit `after_final.png`.

## E. Catatan
- `proposal_baru.docx` tidak disentuh pada putaran ini; `.bak` terlacak git (versi asli tersedia di riwayat).
- Masih terbuka saat laporan ini ditulis: (1) opsi memuat laporan ke dalam dokumen (keputusan B2); (2) string `sadar biaya` pada skrip render/PPT repo (`build_review.py`, `build_ppt_novelty.py`, `render_png.py` ×2, `build_ppt_arsitektur.py`). Keduanya kemudian dieksekusi — lihat **Catatan Penutup — Pemutakhiran B2** di bagian akhir log.

---

# Catatan Penutup — Pemutakhiran B2 (Laporan 8–10 Masuk Dokumen + Pembersihan Skrip)

Artefak: `proposal_baru.pre_selaras.bak.docx` — SHA-256: `cb1ab1409ea18911609b42f806408f7de8a42ebc865b5eb294ae53e9535f6425` (3.819.902 byte)
SHA sebelumnya: `642fe813…` (Laporan Kepuluh, pra-B2). Salinan Laporan 8–10 di dalam dokumen diambil dari log ini sebelum catatan ini ditulis (kutipan di dalamnya memuat status pada saat pengambilan).

## A. Laporan 8–10 ke dalam dokumen
- Sumber: seksi `# Laporan Kedelapan` … `# Laporan Kepuluh` pada log ini → 55 paragraf prosa + 3 tabel Word baru (memakai `tblPr` + total lebar grid dokumen), judul memakai `pPr` paragraf `LAMPIRAN` / `Lampiran 1. State of the Art`, satu putus halaman eksplisit sebelum judul `LAPORAN PENYUNTINGAN NASKAH (LAPORAN 8–10)`.
- Posisi: di belakang Lampiran → seluruh nomor halaman lama tak bergeser.
- Delta vs `proposal_baru.docx`: paragraf 771 → 911 (+140), run 2196 → 2376, tabel 10 → 13 (+3); elemen `m:oMath` 44, `fldChar` 231, `instrText` 77 — identik.
- Verifikasi Word 16.0 setelah simpan: **PAGES 42 → 49** (+7 halaman laporan); Daftar Isi **56/56 (selisih 0)**; Daftar Tabel **9/9**; Daftar Gambar **11/11** — seluruh nomor lama utuh; 20 caption tetap di halaman yang sama.
- Kutipan dalam salinan laporan memuat frasa lama (`sadar-kondisi`, `literatur mutakhir`, `cadanganheadroom`) sebagai kolom "Sebelum → Sesudah" dan butir verifikasi — kutipan catatan perubahan, bukan pemakaian; badan naskah tetap 0/0/0 (paragraf 126/129/160 diperiksa ulang).

## B. Pembersihan string skrip & berkas sumber — 52 penggantian di 20 berkas
- Mekanisme sendiri → `ambang adaptif` / `histeresis asimetris sekuensial` (label slide, diagram, catatan); prior-art → `berbasis biaya` (`SD-WAN berbasis biaya`, HARP `load balancing berbasis biaya`); sifat prior-art → `tidak mempertimbangkan biaya`; kuadran pemetaan → `berbasis biaya` / `mempertimbangkan biaya`; pertanyaan ujian → merujuk istilah asing `"cost-aware"`.
- Rincian: `build_review.py` 9 · `presentasi_ppt/build_ppt_proposal.py` 9 · `presentasi_ppt/build_ppt_arsitektur.py` 8 · `presentasi_ppt/build_ppt_novelty.py` 4 · `pemetaan_novelty/diagram/render_png.py` 4 · `pemetaan_arsitektur/diagram/render_png.py` 1 · `review_jurnal_2023_2026/*` (7 berkas) 9 · `pembelajaran_proposal/*` (4 berkas) 5 · `pemetaan_arsitektur/*.md` (2 berkas) 2 · `02_DAFTAR_JURNAL.csv` 1.
- Seluruh `.py` lolos `py_compile`; sisa `sadar biaya` di repo hanya log ini (12) dan `daftar_istilah_baku.md` (1) — catatan perubahan yang disengaja dipertahankan.
- PPTX/PNG keluaran lama masih memuat teks lama sampai skrip dijalankan ulang (tidak dirender ulang pada putaran ini).

## C. Pemutakhiran berkas
- `daftar_istilah_baku.md`: baris SHA rujukan diperbarui ke SHA final di atas.
- Sifat rekursif: catatan ini (memuat SHA final) mustahil ikut ter-salin ke dalam artefak yang SHA-nya disebutkannya; karena itu salinan di dalam dokumen = versi log sebelum catatan ini.

---

# Laporan Kesebelas — Rumusan H1 dan H2 Sesuai Masukan Penulis

Artefak: `proposal_baru.pre_selaras.bak.docx` — SHA-256: `c2d47718d21b2fcb274b1e88f377a161e77682a327089a5e2b816604bb5508b6` (3.819.882 byte)
Sebelum: `cb1ab140…` (pasca-B2).

## A. Perubahan (4 titik, 1.4 + turunannya)
| # | Lokasi | Sesudah |
|---|---|---|
| H1 | 1.4 par. 169 | `H1 — Kinerja Ambang Adaptif:` ambang adaptif berbasis kondisi operasional pada histeresis asimetris sekuensial yang mempertimbangkan komitmen per-koneksi dan kapasitas cadangan → E dan F lebih rendah daripada histeresis k-sampel-berturut dan CUSUM simetris pada U setara |
| H2 | 1.4 par. 170 | `H2 — Kinerja Pembagian Beban Adaptif:` lapisan keputusan usulan → E lebih rendah dan QoS sisi klien (delay, jitter, packet loss) lebih baik daripada PCC rasio statis, tanpa meningkatkan U secara signifikan |
| T9 | Tabel 9 baris H2 | ringkasan `menurunkan E, memperbaiki QoS klien, dan tidak menaikkan U`; kolom variabel `E, U, dan QoS klien per jam: Skenario D vs A` |
| K | 2.7.3 par. 545 | kriteria arah: `E lebih rendah, QoS lebih baik, dan U tidak meningkat secara signifikan pada H2` |

- Judul hipotesis memakai pemisah em-dash pada label (`H1 — …`), mengikuti masukan penulis; badan kalimat memakai istilah baku (tanpa *sadar-biaya*/*penyesuaian*).
- Verifikasi rumusan: frasa "tidak sadar" tidak dipakai; `histeresis k-sampel-berturut` dan `CUSUM simetris` (pembanding H1) konsisten dgn 2.7.3 dan Tabel 9; `PCC rasio statis` (pembanding H2) konsisten dgn Skenario A.
- Paragraf pengantar (par. 168) dan H0 (par. 171) tidak berubah — keduanya sudah netral terhadap rumusan baru.

## B. Verifikasi
- Struktur identik: paragraf 911, tabel 13, `m:oMath` 44, `fldChar` 231, `instrText` 77; run 2376 (susunan ulang 2 paragraf hipotesis + 1 sel tabel + 1 paragraf kriteria).
- Italic: istilah asing (`QoS`, `delay`, `jitter`, `packet loss`, `PCC`) tetap italic; total run italic 448.
- Halaman (Word 16.0): **PAGES 49**; Daftar Isi **56/56 (selisih 0)**; Daftar Tabel **9/9**; Daftar Gambar **11/11**.
- Satu nomor bergeser akibat H1/H2 bertambah panjang: `2.7.4 Analisis Frekuensi Flapping` 28 → 29 (diperbarui). Saat memperbarui, pencocokan longgar sempat membuat `BAB II` tertulis 1; dipulihkan ke 13 dan verifikasi diubah menjadi **eksak untuk entri BAB** + batas kata untuk subbab → 0 entri bermasalah.
- `zip test` OK, XML well-formed, 20 caption tetap pada halamannya.


---

# Laporan Keduabelas — Penetapan Satuan Biaya dan Penggantian Istilah pada Prosa

Artefak: `proposal_baru.docx` — SHA-256: `f1dbcc01d161fcfdcaf2f8c651647d374e5f683a050e0d04d7ecc9d10bcb4fb1` (3.784.417 byte)
Prasyarat (keadaan sebelum suntingan): SHA-256 `9f0beb8d92dc41e7d5f7be1517ecf683a368b4ed754837a4e07e60dc0aa28fe1`, 338 paragraf.

## A. Masalah yang diselesaikan
Kata `biaya` dipakai pada dua peran sekaligus: sebagai nama besaran matematis (sah) dan
sebagai bahasa prosa (menyesatkan). Pada peran kedua, pembaca Indonesia membacanya sebagai
biaya uang sehingga muncul pertanyaan "biaya apa?". Selain itu, ambang hanya bergantung pada
**rasio** `C_salah/C_tunda`, sehingga tidak diperlukan nilai absolut — hal ini belum dinyatakan
di naskah.

## B. Perubahan
| # | Lokasi | Sebelum → Sesudah |
|---|---|---|
| 1 | 2.5.4 setelah par. 240 | **paragraf baru**: biaya dinyatakan dalam koneksi-detik dan kapasitas-detik, bukan uang; ambang hanya bergantung pada rasio sehingga skala absolut saling membatalkan di dalam logaritma |
| 2 | 1.1 par. 98 | `tanpa dikaitkan dengan biaya keputusan yang sesungguhnya` → `tanpa dikaitkan dengan konsekuensi keputusan bagi koneksi yang sedang berjalan` |
| 3 | 1.1 par. 99 | `dari biaya komitmen per-koneksi tersebut` → `dari komitmen per-koneksi tersebut` (sesuai kalimat celah 1.2.8) |
| 4 | 1.1 par. 101 | `dari biaya keputusan salah, biaya penundaan, dan headroom kapasitas` → `dari konsekuensi keputusan per-koneksi dan headroom kapasitas` |
| 5 | 1.2.5 par. 117 | `tidak diturunkan dari model biaya` → `tidak diturunkan dari model konsekuensi keputusan` |
| 6 | 1.2.6 par. 122 | `dapat dikaitkan langsung dengan biaya` → `dapat dikaitkan langsung dengan konsekuensi keputusan` |
| 7 | 1.2.6 par. 126 | `sebelum asimetri biaya ditambahkan` → `sebelum asimetri konsekuensi ditambahkan` |
| 8 | 1.2.9 par. 132 | `Struktur biaya ini menjelaskan` → `Struktur konsekuensi ini menjelaskan` |
| 9 | 1.2.10 par. 136 | `estimasi biaya yang lebih mahal` → `estimasi parameter keputusan yang lebih mahal` |
| 10 | 1.4 par. 141 (H1) | `yang diturunkan dari biaya keputusan` → `yang diturunkan dari konsekuensi keputusan per-koneksi` |
| 11 | 1.5 par. 147 | `dari biaya keputusan salah, biaya penundaan, dan headroom kapasitas` → `dari konsekuensi keputusan per-koneksi dan headroom kapasitas` |
| 12 | 1.6 par. 153 | `dengan biaya komitmen per-koneksi` → `dengan komitmen per-koneksi` |
| 13 | 1.7 par. 163 | `dari model biaya orde-pertama` → `dari model konsekuensi keputusan orde-pertama` |
| 14 | 2.3 par. 187 | `untuk estimasi biaya dan pembaruan ambang` → `untuk estimasi parameter keputusan dan pembaruan ambang` |
| 15 | 2.3 par. 195 | `parameter kalibrasi  dan model biaya` → `parameter kalibrasi dan model konsekuensi keputusan` (spasi ganda dirapikan) |
| 16 | Tabel 9 (6 sel) | `biaya keputusan` / `asimetri biaya` → `konsekuensi keputusan` / `asimetri konsekuensi`; dua sel `biaya komitmen` → `komitmen per-koneksi` |

**Dikecualikan (sengaja dipertahankan):** `hemat biaya` (par. 94), `rasio biaya-manfaat`
(par. 108), `biaya (cost) setara` ECMP (par. 116), `biaya perangkat` (par. 157), dan
`biaya pensinyalan` pada sel tabel sitasi (Stevens-Navarro et al., 2008).
Seluruh §2.5.4 (`biaya satu keputusan salah`, `biaya setiap siklus penundaan`, dua definisi
per arah) tetap utuh sebagai istilah matematis.

## C. Verifikasi
- Struktur: paragraf 338 → **339** (satu paragraf sisipan); tabel tetap **10**.
- `m:oMath` **58** dan `m:oMathPara` **14** identik dengan prasyarat → tidak ada rumus rusak.
- `w:fldChar` **462**, `w:hyperlink` **80** identik → sitasi dan caption aman.
- Seluruh part XML lolos parse; `zip test` OK; 318 bookmark tanpa ID/nama duplikat.
- Diff paragraf: **15 paragraf berubah + 1 paragraf baru**, sisanya identik; sel tabel berubah **6**.
- `biaya` pada prosa turun dari **44 → 12** (11 kata berdiri sendiri + 1 `berbiaya`).
  Rinciannya: 5 retensi idiomatis/teknis (`hemat biaya`, `rasio biaya-manfaat`,
  `biaya (cost) setara`, `biaya peralihan`, `biaya perangkat`) dan 7 definisi
  matematis di §2.5.4. `konsekuensi` = **10**.
- Paragraf sisipan memakai gaya `Normal` dengan indentasi baris pertama 426 twip dan
  perataan justify, sama dengan paragraf body 2.5.4 lainnya.
- Paginasi: lihat §F. Ringkasnya 42 halaman, 0 pergeseran nomor halaman, dan seluruh
  daftar (isi/tabel/gambar) konsisten dengan isi.

## D. Berkas pendukung yang diselaraskan
- `daftar_istilah_baku.md`: baris #13 diberi satuan dan aturan tiga tingkat; tabel varian
  ditambah dua baris (`biaya keputusan`/`biaya komitmen` → `konsekuensi keputusan per-koneksi`,
  `model biaya` → `model konsekuensi keputusan`); catatan penggunaan `biaya` diperluas.
- `pembelajaran_proposal/novelty/01_RESEARCH_GAP.md`: G2, G7, rantai gap, §1.4, §1.5, §1.6,
  ringkasan, dan kunci ringkas diselaraskan; ditambah bagian **"Jawaban siap pakai: biaya
  komitmen itu apa?"** berisi satuan, tabel empat jenis konsekuensi, dan kalimat penutup rasio.
- `pembelajaran_proposal/09_PERTANYAAN_UJIAN.md`: kunci Q7 diselaraskan ke rumusan naskah
  (`dinamika operasional jalur, komitmen per-koneksi, dan headroom kapasitas`).
- `presentasi_ppt/build_ppt_{novelty,proposal,arsitektur}.py`, `G/render_png.py`, dan
  `pemetaan_novelty/diagram/render_png.py`: seluruh kemunculan `biaya` pada teks
  pembentuk slide/gambar diganti.

## E. Keluaran yang dirender ulang
- `presentasi_ppt/Novelty_Kontribusi_Penelitian.pptx` (11 slide), `Proposal_Penelitian.pptx`
  (10 slide), `Arsitektur_Lama_vs_Baru_PCC.pptx` (15 slide) — verifikasi: **0 kemunculan
  "biaya"** pada seluruh text frame.
- `pemetaan_novelty/diagram/0{1..4}_*.png` dirender ulang dari skrip yang sudah diselaraskan.

## F. Paginasi (diverifikasi terhadap `proposal_baru.pre_selaras.bak.docx`)

Penggantian istilah mengubah panjang teks sehingga berpotensi menggeser paginasi. Setelah
tiga penyesuaian panjang (par. 116 `model konsekuensi keputusan` → `model konsekuensi`;
par. 131 `Kerugian dari kedua jenis` → `Kerugian kedua jenis`; par. 135 `estimasi parameter
keputusan` → `estimasi parameter`), paginasi **kembali persis**:

| Pemeriksaan | Hasil |
|---|---|
| Jumlah halaman | **42** (sama) |
| Nomor tercetak per halaman fisik (1–42) | **0 perbedaan** |
| Entri Daftar Isi (60 entri) vs halaman sebenarnya | **0 menyimpang** |
| Daftar Tabel (9 entri) vs caption | **0 menyimpang** |
| Daftar Gambar (11 entri) vs caption | **0 menyimpang** |
| Caption gambar 1–11 | seluruhnya berada di halaman yang sama dengan gambarnya |

Catatan: `proposal_baru.pre_selaras.bak.docx` **tidak** memenuhi kriteria ini — Daftar Isi,
Daftar Tabel, dan Daftar Gambarnya menyimpang 15, 3, dan 3 entri, dan berkas itu masih
memuat lampiran "Laporan Penyuntingan Naskah" (halaman 36–48) yang bukan bagian proposal.

---

# Laporan Ketigabelas — Pengecekan Academic-Humanizer pada `proposal_baru.docx`

Tanggal: 3 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `d6f8c81bef0216bf2155896458f8741413ce05f05ae63caa7c5f242ea61ce6bb`
Titik awal: `proposal_baru.pre_audit.bak.docx` — SHA-256 `f1dbcc01d161fcfdcaf2f8c651647d374e5f683a050e0d04d7ecc9d10bcb4fb1`
Basis audit: `AUDIT_proposal_bak_20261203.md`

## A. Kesalahan mekanis yang diperbaiki (4 titik)

| # | Lokasi | Sebelum | Sesudah |
|---|---|---|---|
| A1 | [93] akhir paragraf | `(Chen et al., 2025)` tanpa titik | `(Chen et al., 2025).` |
| A2 | [93] | `heterogenmenghadirkan` | `heterogen menghadirkan` |
| A3 | [96] | `standar TIPHON. (Amalia et al., 2022).` | `standar TIPHON (Amalia et al., 2022).` |
| A4 | [289] | `...kapasitas cadangan menipis, Strata cuaca...` | `...menipis. Strata cuaca...` |

Tambahan: `2 starlink` → `satu jalur FO dan dua jalur Starlink`; `dipergunakan` → `digunakan`;
`di-reset` → `direset` (2×, italik dihapus).

## B. Konsistensi istilah dan judul (8 titik)

| Lokasi | Sebelum | Sesudah |
|---|---|---|
| Judul 1.2.2 | `... dan VSAT/LEO (Starlink)` | `... dan Satelit LEO (Starlink)` |
| Judul 1.2.5 | `Load Balancing Techniques Comparison` | `Perbandingan Teknik Pembagian Beban` |
| Judul 2.7.4 | `Analisis Frekuensi Flapping` | `Analisis Frekuensi Perubahan Status` |
| Caption + Daftar Gambar 11 | `Main flowchart sistem` | `Diagram alur utama sistem` |
| Lampiran | `Tabel 12.` | `Tabel 10.` |
| [99] | `antar-kondisi` | `antarkondisi` |
| Tabel 9 H2 (variabel) | `E dan QoS klien per jam` | `E, U, dan QoS klien per jam` |
| Tabel 9 H2 (uji) | `..., sesuai hasil uji normalitas` | `... untuk data berpasangan; Mann–Whitney U untuk fase produksi berurutan` |

## C. Diksi dan kohesi

`banyak dimanfaatkan` → `digunakan secara luas`; `sejumlah kelompok` → `N kelompok`;
`sejumlah sampel` → `k sampel`; `akan tetapi` → `tetapi`; `masih merupakan parameter` →
`masih berupa parameter`; `Margin tersebut bahkan dapat` → `Margin tersebut dapat`;
`yaitu bahwa asimetri` → `yaitu asimetri`; `diuji secara eksperimental` → `diuji secara empiris`;
`Perbandingan karena itu tetap berpasangan` → `Karena itu, perbandingan tetap berpasangan`.

## D. Klaim yang dilunakkan

- `jalur yang terbukti buruk dalam 60 detik` → `jalur yang teridentifikasi buruk dalam 60 detik`
- `Asimetri tersebut terbukti bermanfaat` → `Pada rekaman ini, asimetri tersebut bermanfaat`

Tetap dipertahankan karena didukung sitasi: `terbukti optimal secara asimtotik` (Lorden, 1971;
Moustakides, 1986) dan `terbukti meniadakan osilasi` (Tournaire et al., 2023).

## E. Struktur

- 5 paragraf gambar bergaya **Heading 3** ([111], [118], [123], [127], [211]) → gaya **Normal**.
- 5 paragraf **Heading kosong** dihapus: [64], [77], [108], [110], [293].
- 4 paragraf panjang dipecah menjadi 7 (total kata identik, diverifikasi per karakter):
  studi pendahuluan 266 → 88 + 178 → 97 + 81; karakteristik jalur 218 → 118 + 100;
  integrasi keputusan 210 → 167 + 43. Paragraf terpanjang kini 167 kata.

## F. Paginasi

Pemecahan paragraf menambah satu halaman (42 → **43**), sehingga nomor daftar diukur ulang
lewat Word COM dan disinkronkan: Daftar Isi 60 entri, Daftar Tabel 9, Daftar Gambar 11 —
**0 menyimpang**; pengukuran kedua kali **0 perubahan**; simpan ulang Word 16.0 OK
(43 halaman, 10.604 kata).

## G. Konfirmasi integritas

| Butir | Sebelum | Sesudah |
|---|---:|---:|
| Kunci sitasi `Penulis, tahun` | 85 | **85** |
| Tahun Daftar Pustaka | — | **identik** |
| Objek `m:oMath` | 44 | **44** |
| `w:instrText` (CSL) | 77 | **77** |
| Tabel | 10 | **10** |
| Gambar | 13 | **13** |

Selisih angka (881 → 879) hanya dari nomor halaman daftar dan angka `1`/`2` pada
`(1 fiber optik dan 2 starlink)`.

## H. Sisa yang memerlukan keputusan penulis

1. Angka `0,57–0,78` di [99] bertentangan dengan `pembahasan_pra_penelitian/` (**0,70–0,78**).
2. Penyebut peluang dasar untuk "sekitar 86 kali peluang dasarnya" belum dinyatakan.
3. Panjang periode untuk "44/20/2 kali" pada Gambar 4 belum disebut.
4. Placeholder Tabel 2 (`[isi model...]`, `[isi CPU, RAM, storage]`) belum diisi.

---

# Laporan Keempatbelas — Gabung Semua Data Jadi Satu Dataset Bertanggal

Tanggal: 4 Desember 2026
Artefak baru: `Kolektor_Baseline/merge_dataset.py`
Sumber: `Kolektor_Baseline/data/*.jsonl` (28 berkas, 0,7 GB) — **hanya dibaca**
Keluaran: `Kolektor_Baseline/merged/`

## A. Temuan dari scan sumber (sebelum merge)

| Butir | Nilai |
|---|---|
| Berkas JSONL | 28 (0,7 GB) |
| Berkas valid / dibuang | 23 / 5 |
| Rekaman valid | 1.003.981 (probe 896.721, error 14.402) |
| Duplikat kunci `(ts, kind, interface, target)` | **0** |
| Tumpang tindih timestamp antar sesi | **0** |
| Pelanggaran urutan dalam berkas | **3 rekaman probe**, mundur maks. 2,478 s |
| Cakupan UTC | 11 tanggal (12, 17, 18, 24–27, 30 Nov; 1–3 Des) |

Dibuang: `20261125_224217`, `20261203_141350`, `20261203_141424` (0 byte) dan
`20261203_151627_p16300`, `20261203_182104_p10392` (satu rekaman `error` saja).

## B. Mekanisme

1. **Enrichment per baris** (data asli tidak diubah): `date` (UTC, konsisten `ts_utc`),
   `date_wib` (Asia/Jakarta = UTC+7, tanpa DST sejak 1988), `session`, `seq` (0..1.003.980).
2. **External sort**: 24 chunk × 150 ribu baris diurutkan di RAM, lalu k-way merge
   (`heapq.merge`). Sort global dipilih karena `jitter_ms` dihitung dari urutan input dan
   3 rekaman memang mundur.
3. **Verifikasi keras sebelum simpan**: satu selisih angka → `.part` dihapus, exit code 1.

## C. Keluaran dan SHA-256

| Berkas | Byte | SHA-256 |
|---|---:|---|
| `baseline_merged.jsonl` | 875.378.776 | `0a34b32fd44efe29a4260869dec59b198fd22399b4972d4f5e55896de5d2afbb` |
| `probe_merged.csv` | 130.614.077 | `df0c93d9316e28b5f042b476c2c913f3810ce4b00a43bb123fb84c9329cac34e` |
| `errors_merged.jsonl` | 5.077.021 | `4f21f5e3c0e185634ae0ca9b14fcfe72d3e6b8e237f2b5b1ef81510b26839fac` |
| `manifest.json` | 5.226 | `8b388019f9710611cd394ab5b72690cef4f6796b15e38a210e4e02e4df760ebd` |

SHA-256 ketiga berkas data identik dengan yang tercatat di `manifest.json`
(diperiksa dua kali: saat merge dan lewat `Get-FileHash`).

## D. Verifikasi — seluruhnya lulus

| Pemeriksaan | Target | Hasil |
|---|---:|---:|
| Rekaman | 1.003.981 | **1.003.981** |
| Probe | 896.721 | **896.721** |
| `error` | 14.402 | **14.402** |
| `seq` 0..n−1 tanpa lompatan | ya | **ya** |
| `ts_utc` ascending global | ya | **ya (0 pelanggaran)** |
| Baris JSON robek | 0 | **0** |
| Baris CSV tanpa `interface`/`target` | 0 | **0** |
| `python merge_dataset.py --check` | LULUS | **LULUS** |

Probe per tanggal UTC (dihitung ulang dari keluaran):

| Tanggal | Probe | Tanggal | Probe |
|---|---:|---|---:|
| 2026-11-12 | 17.763 | 2026-11-27 | 29.703 |
| 2026-11-17 | 120.448 | 2026-11-30 | 83.313 |
| 2026-11-18 | 53.904 | 2026-12-01 | 127.431 |
| 2026-11-24 | 10.751 | 2026-12-02 | 121.243 |
| 2026-11-25 | 162.979 | 2026-12-03 | 41.448 |
| 2026-11-26 | 127.738 | **Total** | **896.721** |

## E. Perbaikan dua skrip (argumen opsional, default tidak berubah)

Temuan: `cek_cakupan_harian.py` dan `uji_independensi_segmen.py` memakai glob hardcoded
`data/baseline_rb1100ahx4_2026111*.jsonl` sehingga **hanya menghitung 12–18 Nov; data
24 Nov–3 Des tidak pernah ikut** (3 hari, 192.100 probe).

| Skrip | Perubahan | Regresi default |
|---|---|---|
| `cek_cakupan_harian.py` | tambah `--glob` (default pola lama) | lulus: 4 berkas, 3 hari, 192.100 probe |
| `uji_independensi_segmen.py` | tambah `--glob` dan `--out` (default lama) | lulus: keluaran lama byte-identik (`git diff` kosong) |

Dengan dataset gabungan, `cek_cakupan_harian.py` melaporkan **11 hari, 896.721 probe**.

## F. Uji keempat skrip analisis terhadap dataset gabungan

| Skrip | Hasil |
|---|---|
| `analyze_baseline.py --data-dir . --glob merged/baseline_merged.jsonl --out merged/report_merged.md` | **OK** |
| `analyze_periodicity.py merged/baseline_merged.jsonl --out merged/periodicity_merged.md` | **OK** |
| `cek_cakupan_harian.py --glob "merged/baseline_merged.jsonl"` | **OK**, 11 hari |
| `uji_independensi_segmen.py --glob "merged/baseline_merged.jsonl" --out merged/uji_independensi_AB_segmen.md` | **OK** |

Silang-verifikasi: jumlah sampel enam baris Probe per WAN di `report_merged.md`
(149.458 + 149.452 + 149.457 + 149.451 + 149.454 + 149.449) = **896.721**, sama dengan
total probe merge. `analyze_baseline.py` tidak diubah sesuai keputusan penulis.

## G. Catatan

1. `.gitignore` belum mencakup `merged/` (0,7 GB + 130 MB). Saran: tambahkan
   `Kolektor_Baseline/merged/` sebelum commit.
2. Kolektor berjalan `DURATION=0`. Bila ada sesi baru, jalankan ulang
   `python merge_dataset.py` (idempoten).
3. `date` = UTC (konsisten `ts_utc`); `date_wib` = Asia/Jakarta. Nama berkas memakai waktu
   lokal, sehingga tanggal nama sering satu hari lebih lambat dari tanggal isi
   (contoh: `..._20261113_050431` berisi data 2026-11-12 UTC).
4. `rtt_ms` boleh kosong pada CSV saat packet loss — sifat data (gotcha README), bukan
   cacat merge; verifikasi CSV hanya mewajibkan `interface` dan `target`.


---

# Laporan Kelimabelas — Penyuntingan Struktur Bahasa Akademik (`academic-humanizer-id`) pada `proposal_baru.docx`

Tanggal: 10 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `667535024787059068f7c5f8ebc99ebd7317ac75c798f3c63091a31dc762a99d` (3.369.760 byte)
Backup sebelum suntingan: `proposal_baru.pre_humanizer_20261210.bak.docx` — SHA-256: `ab11cd29cee9da61ab46196176c92cf3414c326ce54cea20c83cb9e97fa71a2d` (3.379.339 byte)
Cakupan: **89 suntingan intra-run pada 49 paragraf** (BAB I `P095–P158`, BAB II `P172–P286`, Lampiran 2 `P339`).

## A. Pola bahasa dan struktur kalimat yang diperbaiki

| Kategori | Jumlah suntingan | Contoh perbaikan (Sebelum → Sesudah) |
|---|---:|---|
| Pemecahan kalimat bertumpuk/panjang (>35 kata) & tanda kurung berlapis | 38 | `P100` (48 kata dalam tanda kurung berlapis) → 3 kalimat ringkas; `P132` (53 & 55 kata) → kalimat berimbang; `P134` (38 kata) → 2 kalimat berpredikat utuh; `P207`, `P222` (66 kata), `P224` (52 kata), `P227` (56 kata), `P240` (52 kata), `P286` (55 kata) dipecah tanpa mengubah urutan rumus/sitasi |
| Perbaikan sintaksis (fragmen tanpa predikat, *comma splice*, paralelisme & enumerasi) | 8 | `P102`: `CUSUM dua arah simetris menjadi 1,53%...` → `CUSUM dua arah simetris menurunkan paparan tersebut menjadi 1,53%...`; `P175`: enumerasi `(a)...; (b)... . Karena itu...; dan (c)...` → tiga kalimat sejajar (`Tahap pertama... Tahap kedua... Tahap ketiga...`); `P127` & `P257` (*comma splice*); `P158` (paralelisme butir `Memudahkan replikasi`); `P246` (`Pertama / Kedua / Ketiga`) |
| Penghapusan pengisi, ekor dangkal, pembuka formulaik, dan redundansi | 13 | `P096`: hapus ekor redundan `, suatu kerentanan yang relevan bagi wilayah bercurah hujan tinggi` & lengkapi predikat fragmen `Kedua, degradasi muncul berupa...`; `P099`: `sejauh penelusuran pustaka yang penulis lakukan` → `berdasarkan tinjauan pustaka`; `P108`: hapus pengulangan `dibanding jaringan terestrial` dua kali dalam satu kalimat; `P219`: hapus pengulangan `pada kolektor baseline`; `P138`: hapus `kemudian` berturut-turut; `P190`: `pada jalur probe pada jendela waktu sepi` → `...selama jendela waktu sepi`; `P263`: hapus `pada waktu yang sama` setelah `serentak` |
| Diksi KBBI, register tesis, EYD, format italic, dan konsistensi istilah baku | 16 | `P240`: `tunda tafsiran` → `tunda taksiran`; `P099`: `berbiaya tidak sama` → `memiliki konsekuensi yang tidak setara` (selaras aturan `daftar_istilah_baku.md` di luar 2.5.4); `P241`: `menebak rasio tetap` → `penetapan rasio tetap secara heuristik`; `P268`: `benar mengecil` → `benar-benar mengecil`; `P097/108/115/118`: `dibanding` → `dibandingkan`; `P111/115/207/286`: penertiban `maupun` tunggal; `P109`: hapus spasi awal paragraf & `Sebaliknya,` → `Sementara itu,`; `P184`: keluarkan kata bahasa Indonesia `kerangka` dan `(NDLC)` dari cetak miring |
| Kalibrasi klaim dan *hedging* samar | 5 | `P099` & `P131`: `terbukti meniadakan` (Tournaire et al., 2023) → `ditunjukkan mampu meniadakan`; `P115`: `terbukti lebih efektif` (Duliades Mirsal & Herman Bedi Agtriadi, 2026) → `dilaporkan lebih unggul`; `P268`: `menunjukkan` (tahap rencana pengujian terkendali) → `menguji`; `P339`: `menguatkan` → `sejalan dengan`; `P095`: `cukup sering` → `berulang` |
| Penyederhanaan struktur klausa | 9 | `P095`, `P097`, `P098`, `P103`, `P123`, `P184`, `P186`, `P222`, `P281` (perampingan pasif berbelit, `yang... yang...`, dan kejelasan kontras definisi) |

Catatan: kalimat `terbukti optimal` untuk teorema Lorden (1971) & Moustakides (1986) pada `P122` sengaja dipertahankan karena merujuk pembuktian matematis formal. Seluruh istilah `biaya` pada Subbab 2.5.4 dan 5 pemakaian idiomatis/teknis baku (`hemat biaya`, `rasio biaya-manfaat`, `biaya (cost) setara`, `biaya peralihan`, `biaya terjangkau`) dipertahankan sesuai `daftar_istilah_baku.md`.

## B. Dampak keterbacaan

- Kalimat panjang (>35 kata) pada 49 paragraf yang disunting turun dari **39 → 15 kalimat** (panjang maksimum turun dari **62 → 48 kata**).
- Sisa 4 kalimat ≥40 kata (`P115`, `P132` ×2, `P207`) merupakan rincian numerik sejajar atau enumerasi komponen arsitektur yang tetap jernih dibaca.

## C. Konfirmasi integritas (7 pemeriksaan otomatis — seluruhnya LULUS)

| Pemeriksaan | Sebelum | Sesudah | Status |
|---|---:|---:|---|
| Paragraf top-level / total (termasuk tabel) | 346 / 850 | **346 / 850** | Identik |
| Tabel (`<w:tbl>`) | 20 | **20** | 100% byte-identik |
| Rumus (`<m:oMath>` / `<m:oMathPara>`) | 78 / 10 | **78 / 10** | 100% byte-identik |
| Field (`<w:instrText>` / `<w:fldChar>`) | 81 (57 CSL) / 243 | **81 (57 CSL) / 243** | 100% byte-identik |
| Berkas media (`word/media/*`) | 15 | **15** | 100% identik |
| Multiset angka per paragraf tersunting | 100% | **100% (selisih ∅)** | 0 angka berubah |
| Em-dash (`—`) & spasi ganda (`  `) di badan naskah (`P093–P345`) | — | **0 / 0** | Bersih |
| Run cetak miring (`<w:i/>`) istilah asing | Terjaga | **Terjaga** (+ perbaikan `kerangka`/`(NDLC)` di `P184`) | Lulus |
| Keutuhan arsip ZIP & validitas XML | — | `testzip() == None`, XML *well-formed* | Lulus |


---

# Laporan Keenambelas — Penyatuan Caption Tabel 8 dan Sinkronisasi Daftar Isi, Tabel, dan Gambar

Tanggal: 10 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `4792a4d278721b36afc38c5c6ff584588f3fc8315ec1aa027fb09c32adc14dc3` (3.369.778 byte)
Prasyarat: `proposal_baru.docx` pasca-Laporan Kelimabelas (`667535024787059068f7c5f8ebc99ebd7317ac75c798f3c63091a31dc762a99d`).

## A. Perbaikan
1. **Caption Tabel 8 menempel:** Menambahkan `<w:keepNext/>` pada `<w:pPr>` paragraf caption `Tabel 8. Skenario Pengujian.` (`body[281]`) sehingga judul tabel berpindah dari dasar halaman 28 ke halaman 29 bersama baris pertama tabelnya (tidak ada pergeseran halaman pada bagian sesudahnya; total halaman tetap **49**).
2. **Sinkronisasi 15 entri nomor halaman** (hanya mengganti `<w:t>` nomor halaman di belakang `<w:tab/>` pada `<w:hyperlink>`):
   - **Daftar Isi (9 entri):** `DAFTAR TABEL` `v → iv`; `DAFTAR GAMBAR` `vi → v`; `1.2.3 Router MikroTik dan RouterOS` `4 → 5`; `1.7 Batasan Masalah` `13 → 12`; `2.5.6 Diagram Alur Sistem Keseluruhan` `26 → 27`; `DAFTAR PUSTAKA` `32 → 33`; `LAMPIRAN` `35 → 36`; `Lampiran 1. State of the Art` `35 → 36`; `Lampiran 2. Hasil Perbandingan Histeresis pada Jalur Fiber Optic dan Starlink B` `39 → 40`.
   - **Daftar Tabel (4 entri):** `Tabel 8` `28 → 29`; `Tabel 9` `30 → 31`; `Tabel 10` `35 → 36`; `Tabel 11` `40 → 42`.
   - **Daftar Gambar (2 entri):** `Gambar 12` `40 → 41`; `Gambar 13` `40 → 42`.

## B. Verifikasi akhir lewat Microsoft Word COM
- **Total halaman:** **49 halaman fisik** (sampul tanpa nomor; bagian awal `i–v`; badan utama `1–43` berurutan tanpa lompatan).
- **Daftar Isi:** **61/61 cocok** (0 selisih).
- **Daftar Tabel:** **11/11 cocok** (0 selisih).
- **Daftar Gambar:** **13/13 cocok** (0 selisih).
- **Caption terpisah:** **0/11** caption tabel terpisah; **0/13** caption gambar terpisah.
- **Integritas XML:** Satu-satunya elemen badan (`body[91..end]`) yang berubah adalah penambahan `<w:keepNext/>` pada `body[281]` (`Tabel 8`); seluruh teks badan, 78 `<m:oMath>`, 81 `<w:instrText>`, dan 20 `<w:tbl>` identik 100% per byte; `testzip() == None`.


---

# Laporan Ketujuhbelas — Pembaruan Gambar 11 Versi Cetak B5 Potret dan Sinkronisasi Daftar

Tanggal: 10 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `2f5092cf6ff598863e7c1ac05d193b17a2f35d840e820b98f39fde64a2930597` (4.066.760 byte)
Prasyarat: `proposal_baru.docx` pasca-Laporan Keenambelas (`4792a4d278721b36afc38c5c6ff584588f3fc8315ec1aa027fb09c32adc14dc3`).

## A. Perubahan
1. **Penggantian Gambar 11 (`word/media/image13.png`, `rId23`, `P250`):**
   - Sumber: `pemetaan_arsitektur/diagram/flowchart_sistem_dua_loop_B5.png` (desain ilmiah hitam-putih dua loop paralel — Loop Cepat ±6 detik di kiri & Loop Lambat 2 menit di kanan, satu kotak putus-putus tebal kontribusi tanpa label melintasi kedua loop, resolusi 600 DPI).
   - Dimensi tampil di halaman B5 potret (`13,7 × 21,2 cm` area cetak): diperbarui dari `8,16 × 12,24 cm` menjadi **`12,00 × 17,34 cm`** (`4320000 × 6243524` EMU, proporsi aspek terjaga 100%).
   - `Gambar 11` dan keterangannya berpindah utuh bersama ke halaman **28** (total dokumen bertambah 1 halaman: **49 → 50 halaman fisik**, badan `1–44`).
2. **Sinkronisasi 23 entri nomor halaman** (+1 halaman mulai Subbab 2.6 dan Gambar 11 hingga Lampiran 2):
   - **Daftar Isi (15 entri):** `2.6`–`2.6.2` (`28 → 29`), `2.6.3`–`2.6.4` (`29 → 30`), `2.7`–`2.7.3` (`30 → 31`), `2.7.4`–`2.7.5` (`31 → 32`), `DAFTAR PUSTAKA` (`33 → 34`), `LAMPIRAN` & `Lampiran 1` (`36 → 37`), `Lampiran 2` (`40 → 41`).
   - **Daftar Tabel (5 entri):** `Tabel 7` (`28 → 29`), `Tabel 8` (`29 → 30`), `Tabel 9` (`31 → 32`), `Tabel 10` (`36 → 37`), `Tabel 11` (`42 → 43`).
   - **Daftar Gambar (3 entri):** `Gambar 11` (`27 → 28`), `Gambar 12` (`41 → 42`), `Gambar 13` (`42 → 43`).

## B. Verifikasi akhir lewat Microsoft Word COM
- **Total halaman:** **50 halaman fisik** (sampul tanpa nomor; bagian awal `i–v`; badan utama `1–44` berurutan tanpa lompatan).
- **Daftar Isi:** **61/61 cocok** (0 selisih).
- **Daftar Tabel:** **11/11 cocok** (0 selisih).
- **Daftar Gambar:** **13/13 cocok** (0 selisih).
- **Caption terpisah:** **0/11** caption tabel terpisah; **0/13** caption gambar terpisah (`Gambar 11` + caption utuh di halaman 28; `Tabel 8` + baris pertama tabel utuh di halaman 30).
- **Integritas XML:** Satu-satunya elemen badan (`body[91..end]`) yang berubah adalah dimensi `<wp:extent>`/`<a:ext>` pada `P250` (`body[266]`); seluruh teks badan, 78 `<m:oMath>`, 81 `<w:instrText>`, dan 20 `<w:tbl>` identik 100% per byte; `testzip() == None`.


---

# Laporan Kedelapanbelas — Penyelarasan Narasi Subbab 2.5.6 dengan Gambar 11 Baru dan Sinkronisasi Daftar Isi

Tanggal: 11 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `cf34bf26731589e3df285ea8bcb401c876166ce6ef54b0cb7eedb4a11e94790c` (4.067.188 byte)
Prasyarat: `proposal_baru.docx` pasca-Laporan Ketujuhbelas (`2f5092cf6ff598863e7c1ac05d193b17a2f35d840e820b98f39fde64a2930597`).

## A. Perubahan
1. **Penyelarasan 6 paragraf Subbab 2.5.6 (`P249`, `P253–P257`):**
   - `P249` (pengantar): menjelaskan dua proses paralel — loop cepat (±6 detik) dan loop lambat (2 menit) — yang dihubungkan melalui pengiriman nilai ambang aktif, serta menerangkan makna area bergaris putus-putus tebal lintas kedua loop sebagai penanda kontribusi utama penelitian.
   - `P253–P256` (butir 1–4, Loop Cepat): menyebut inisialisasi paralel, `Δt ≈ 6 detik`, `M = 2` target pada FO, Starlink A, dan Starlink B, pola `00/01/10/11`, percabangan Ya/Tidak pada perubahan status (termasuk pertahankan status dan reset kedua statistik CUSUM sebelum peta aksi SRLG), percabangan Ya/Tidak pada pemetaan *hash* (termasuk peran PCC MikroTik sebagai aktuator yang hanya berlaku bagi koneksi baru karena tambatan NAT), serta siklus kembali ±6 detik.
   - `P257` (butir 5, Loop Lambat paralel): menghapus frasa peninggalan flowchart lama (`lalu kembali ke langkah 1 pada siklus berikutnya`), melengkapi input beban trafik dan kapasitas jalur, menambahkan langkah pengiriman nilai ambang aktif ke proses perbandingan loop cepat sebelum kembali ke siklus loop lambat berikutnya, sambil mempertahankan `q₀` hanya dari kalibrasi berlabel.
2. **Sinkronisasi 3 entri Daftar Isi** yang bergeser +1 halaman akibat penambahan baris pada Subbab 2.5.6:
   - `2.6.2 Skenario Pengujian Lapangan (Kuasi-Eksperimental)`: `29 → 30`
   - `2.6.4 Prosedur Pengambilan Data`: `30 → 31`
   - `2.7.5 Analisis Stratifikasi Berdasarkan Kondisi Lingkungan`: `32 → 33`

## B. Verifikasi akhir lewat Microsoft Word COM + XML
- **Total halaman:** **50 halaman fisik** (sampul tanpa nomor; `i–v`; `1–44` berurutan).
- **Daftar Isi:** **61/61 cocok** (0 selisih).
- **Daftar Tabel:** **11/11 cocok** (0 selisih).
- **Daftar Gambar:** **13/13 cocok** (0 selisih).
- **Caption terpisah:** **0/11** caption tabel terpisah; **0/13** caption gambar terpisah.
- **Integritas XML:** Seluruh **78 `<m:oMath>`** (termasuk 8 persamaan pada `P254` & `P257`), **81 `<w:instrText>`** (termasuk 57 sitasi Zotero CSL dan `(Little, 1961)`), **243 `<w:fldChar>`**, dan **20 `<w:tbl>`** identik 100% per byte; 0 *em-dash*, 0 spasi ganda, `testzip() == None`.


---

# Laporan Kesembilanbelas — Penghapusan Judul Internal pada Gambar 11 (B5) dan Pembaruan Media

Tanggal: 11 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `b60800b58bcc8e38d284640ecaa17f48dbe72d10a70a538a3ea848b214d8bdba` (4.043.547 byte)
Prasyarat: `proposal_baru.docx` pasca-Laporan Kedelapanbelas (`cf34bf26731589e3df285ea8bcb401c876166ce6ef54b0cb7eedb4a11e94790c`).

## A. Perubahan
- **Penghapusan judul tesis 3 baris di dalam gambar B5 (`pemetaan_arsitektur/diagram/render_flowchart_sistem_b5.py`):** Judul gambar kini sepenuhnya diwakili oleh *caption* Word (`Gambar 11. Diagram alur utama sistem (loop cepat dan loop lambat).`), konsisten dengan Gambar 1, Gambar 3, dan Gambar 5. Ruang vertikal `~1,2 cm` yang dibebaskan dipakai memperbesar kotak dan tipografi flowchart (`6,7–7,8 pt` skala cetak 1:1 B5, 600 DPI, rasio aspek tetap identik `3236 × 4677` px).
- **Pembaruan media `word/media/image13.png`:** Diganti langsung dengan berkas hasil render baru (`700.876` byte); `word/document.xml` (termasuk ukuran tampil `12,00 × 17,34 cm`, seluruh teks, 78 rumus, 81 field/sitasi, 20 tabel, dan nomor halaman daftar) **100% byte-identik** sehingga tata letak 50 halaman, Daftar Isi (61/61), Daftar Tabel (11/11), Daftar Gambar (13/13), dan 0 caption terpisah tidak berubah sama sekali.
- **Verifikasi:** `testzip() == None`, `word/document.xml` byte-identik, `word/media/image13.png` cocok dengan `flowchart_sistem_dua_loop_B5.png`.


---

# Laporan Keduapuluh — Penghapusan Lampiran 2 dan Sinkronisasi Daftar Isi, Tabel, dan Gambar

Tanggal: 11 Desember 2026
Artefak: `proposal_baru.docx` (prasyarat sebelum penghapusan: SHA-256 `aee7d2aab399bc2a442fece0de9e0764f73da464a6d91055a96bd397a338e168`; ukuran berkas turun dari ~4,04 MB menjadi ~2,99 MB setelah penghapusan media Lampiran 2).

## A. Perubahan
1. **Penghapusan penuh Lampiran 2 (`body[370..379]`):** Menghapus pembatas halaman pemisah pasca-Tabel 10, judul `Lampiran 2. Hasil Perbandingan Histeresis pada Jalur Fiber Optic dan Starlink B`, paragraf pengantar Lampiran 2, **Gambar 12** (`word/media/image14.png`, `rId26`), **Gambar 13** (`word/media/image15.png`, `rId27`), **Tabel 11** beserta keterangannya, sambil mempertahankan paragraf penutup dan `<w:sectPr>` lanskap Lampiran 1 agar tidak muncul halaman kosong di akhir dokumen.
2. **Penghapusan entri pada daftar depan:**
   - Daftar Isi (`body[61]` SDT): menghapus entri `Lampiran 2. Hasil Perbandingan Histeresis pada Jalur Fiber Optic dan Starlink B`.
   - Daftar Tabel (`body[74]`): menghapus entri `Tabel 11. Ringkasan Perbandingan Tiga Aturan Histeresis pada Ketiga Jalur WAN (13 November s.d. 3 Desember 2026)`.
   - Daftar Gambar (`body[89]`–`body[90]`): menghapus entri `Gambar 12` dan `Gambar 13`.
3. **Pembersihan rujukan silang usang pada Subbab 1.2.8 (`body[145]`):** Menghapus anak kalimat `", sebagaimana disajikan pada Lampiran 2 (Gambar 12, Gambar 13, dan Tabel 11)"` dengan tetap mempertahankan seluruh angka empiris Starlink B (`320, 60, 50` dalam `106,0 jam`) dan FO (`45, 37, 36` dalam `106,0 jam`, alarm palsu `0,00 per jam`).
4. **Sinkronisasi 54 entri nomor halaman** pada Daftar Isi (38 entri), Daftar Tabel (10 entri), dan Daftar Gambar (6 entri) mengikuti tata letak terkini dokumen.

## B. Verifikasi akhir lewat Microsoft Word COM + XML
- **Total halaman:** **43 halaman fisik** (sampul tanpa nomor; bagian awal `i–v`; badan utama `1–37`; **Tabel 10** berakhir tepat di halaman 37 / fisik 43 tanpa halaman kosong di belakang).
- **Daftar Isi:** **60/60 cocok** (0 selisih).
- **Daftar Tabel:** **10/10 cocok** (0 selisih).
- **Daftar Gambar:** **11/11 cocok** (0 selisih).
- **Caption terpisah:** **0/10** caption tabel terpisah; **0/11** caption gambar terpisah.
- **Integritas XML:** **0 sisa rujukan** ke `Lampiran 2`, `Gambar 12`, `Gambar 13`, atau `Tabel 11`; seluruh **78 `<m:oMath>`**, **57 sitasi Zotero CSL**, dan **19 `<w:tbl>`** (10 tabel data + 9 tabel tata letak persamaan) utuh; `testzip() == None`.


---

# Laporan Keduapuluhsatu — Pemasangan Gambar 2, Gambar 3, dan Gambar 9 Versi Cetak B5 (600 DPI) + Sinkronisasi Daftar

Tanggal: 11 Desember 2026
Artefak: `proposal_baru.docx` — SHA-256 hasil: `3dfa83dda524bff87dbb833440621b7fe3c6d2c0a7cf626b704344f91ca14e78` (3.890.380 byte)

## A. Perubahan
1. **Penggantian 3 berkas gambar ke versi cetak JIS B5 hitam-putih (600 DPI)** beserta penyesuaian dimensi tampil presisi dan `<w:keepNext/>` pada paragraf gambar:
   - **Gambar 2 (`word/media/image4.png`, `P120`):** `diagram_pemilihan_metode_B5.png`, dimensi `6,07 × 7,97 cm` → **`10,80 × 11,47 cm`** (sinkron Subbab 1.2.6 & bebas *em-dash*, hal. 7).
   - **Gambar 3 (`word/media/image5.png`, `P127`):** `flowchart_cusum_dua_arah_B5.png`, dimensi `8,05 × 8,69 cm` → **`10,80 × 12,28 cm`** (menghapus panah miring, menyejajarkan kotak aksi kanan, simbol proses standar untuk *Siklus berikutnya*, panah balik tepat di tepi luar jajar genjang, hal. 8).
   - **Gambar 9 (`word/media/image11.png`, `P221`):** `erd_dataflow_B5.png`, dimensi `13,49 × 6,99 cm` → **`13,50 × 9,85 cm`** (tata letak 3 kolom B5, relasi *crow's foot* ortogonal, sinkron penuh dengan Gambar 11 & Tabel 4, hal. 21).
2. **Penyatuan caption Tabel 6:** Menambahkan `<w:keepNext/>` pada paragraf caption `Tabel 6. LLR, divergensi, dan tunda deteksi.` sehingga judul tabel menyatu utuh dengan baris pertama tabelnya pada halaman 24.
3. **Sinkronisasi 53 entri nomor halaman** pada Daftar Isi (36 entri), Daftar Tabel (10 entri), dan Daftar Gambar (7 entri) mengikuti tata letak 45 halaman fisik.

## B. Verifikasi akhir lewat Microsoft Word COM + XML
- **Total halaman:** **45 halaman fisik** (sampul tanpa nomor; bagian awal `i–v`; badan utama `1–39`; **Tabel 10** berakhir tepat di halaman 39 / fisik 45 tanpa halaman kosong di belakang).
- **Daftar Isi:** **60/60 cocok** (0 selisih).
- **Daftar Tabel:** **10/10 cocok** (0 selisih).
- **Daftar Gambar:** **11/11 cocok** (0 selisih).
- **Caption terpisah:** **0/10** caption tabel terpisah; **0/11** caption gambar terpisah.
- **Integritas XML:** Seluruh teks badan, **78 `<m:oMath>`**, **57 sitasi Zotero CSL**, dan **19 `<w:tbl>`** identik 100%; `testzip() == None`.
