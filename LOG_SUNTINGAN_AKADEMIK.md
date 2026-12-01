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