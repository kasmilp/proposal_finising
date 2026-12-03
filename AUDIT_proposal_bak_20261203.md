# Audit Naskah Akademik: `proposal_baru.pre_selaras.bak.docx`

Tanggal audit: 3 Desember 2026
Sifat: **pengecekan saja**, berkas tidak diubah.
Berkas pembanding: `proposal_baru.docx` (versi sesudah penyelarasan).

## 1. Identitas artefak

| Butir | Nilai |
|---|---|
| SHA-256 | `f4626376ea44c3d908ddede71a688edf93de5e0c33470b0d389c9ed70b0788c3` |
| Paragraf | 398 |
| Tabel | 13 |
| Paragraf prosa (Normal + List Paragraph) | 284, sekitar 8.795 kata |
| Caption | 19 (11 gambar, 9 tabel badan, 1 tabel lampiran) |
| Bagian | Sampul, pengesahan, daftar isi/tabel/gambar, BAB I, BAB II, Daftar Pustaka, Lampiran, **Laporan Penyuntingan (8–10)** |

Verifikasi integritas yang saya lakukan dan **tidak** menemukan masalah:

- 49 objek `m:oMath` utuh, termasuk yang berada di dalam tabel.
- 36 nama penulis pertama yang dikutip di badan semuanya ada di Daftar Pustaka
  (`Duliades Mirsal` terdeteksi "hilang" hanya karena nama depan berupa satu
  kata; entri pustakanya ada).
- Tabel 5: tiap baris berjumlah 1,0000 (FO 1,0001 akibat pembulatan 4 desimal,
  dapat diterima).
- Tidak ada em-dash, emoji, atau simbol dekoratif di prosa badan. Em-dash hanya
  muncul di bagian Laporan Penyuntingan dan di `w:instrText` sitasi.
- Tidak ada istilah terlarang (`sadar-kondisi`, `literatur mutakhir`, `ALQI`,
  `Prototiping`, `Readroom`) di prosa badan.

---

## 2. Ringkasan temuan

| Tingkat | Jumlah | Dampak |
|---|---:|---|
| Kritis (salah cetak yang terbaca reviewer) | 4 | Menurunkan kredibilitas pada halaman pertama |
| Konsistensi istilah/penomoran | 8 | Mengganggu keterbacaan, sebagian melanggar glosarium sendiri |
| Gaya akademik (Lapisan 1–2) | 12 | Prosa padat, beberapa klaim lebih kuat dari bukti |
| Disiplin klaim–bukti (Lapisan 4) | 6 | Angka tanpa penyebut/pembanding yang bisa diverifikasi |
| Inkonsistensi metodologis | 2 | Berpotensi dipertanyakan saat seminar |
| Struktur | 3 | Bagian internal ikut terbawa |

---

## 3. A. Kesalahan mekanis (prioritas 1)

| # | Lokasi | Masalah | Perbaikan |
|---|---|---|---|
| A1 | [93] akhir paragraf | Kalimat tidak diakhiri titik: `...berbeda secara mendasar (Chen et al., 2025)` | Tambahkan titik setelah `(Chen et al., 2025).` |
| A2 | [93] | Dua kata menempel: `heterogenmenghadirkan` | `heterogen menghadirkan` |
| A3 | [96] | Titik sebelum sitasi: `berdasarkan standar TIPHON. (Amalia et al., 2022).` | `berdasarkan standar TIPHON (Amalia et al., 2022).` |
| A4 | [288] | Koma menyambung dua kalimat: `...kapasitas cadangan menipis, Strata cuaca dan jam sibuk...` | Ganti koma menjadi titik: `...menipis. Strata cuaca...` |

Tambahan kecil:

- [137] `(1 fiber optik dan 2 starlink)` memakai huruf kecil, sedangkan seluruh
  naskah menulis `Starlink`. Seragamkan menjadi `(satu jalur FO dan dua jalur
  Starlink)`.
- [205] `dipergunakan` tidak baku, ganti `digunakan`.
- [99] dan [225] `antar-kondisi`, `di-reset` tidak sesuai EYD: `antarkondisi`,
  `direset`.

---

## 4. B. Konsistensi istilah dan penomoran

| # | Lokasi | Temuan | Usulan |
|---|---|---|---|
| B1 | [104] judul 1.2.2 | `VSAT/LEO` tetapi isi subbab hanya membahas LEO/Starlink dan GEO sebagai pembanding. VSAT tidak pernah muncul lagi | `1.2.2 Karakteristik ISP Fiber Optic (FO) dan Satelit LEO (Starlink)` |
| B2 | [114] judul 1.2.5 | Satu-satunya judul berbahasa Inggris penuh di naskah Indonesia | `1.2.5 Perbandingan Teknik Pembagian Beban` |
| B3 | [88], [253] caption | `Main flowchart sistem` campur bahasa | `Diagram alur utama sistem (loop cepat dan loop lambat)` |
| B4 | [285] judul 2.7.4 | `flapping` tidak baku dan tidak ada di glosarium | `2.7.4 Analisis Frekuensi Perubahan Status` |
| B5 | [131] | Glosarium ganda: `kapasitas cadangan headroom` | `kapasitas cadangan (headroom)` sekali saja, lalu `headroom` |
| B6 | [336] Lampiran | `Tabel 12` melompat dari Tabel 9; tidak ada Tabel 10/11 di badan (keduanya tabel internal laporan penyuntingan) | Ubah menjadi `Tabel 10` setelah bagian laporan dihapus |
| B7 | [140], [141] vs Tabel 9 | Hipotesis memakai `H1 -` / `H2 -`, Tabel 9 memakai `H1:` / `H2:` | Pakai titik dua di keduanya |
| B8 | 2.5.3 | Simbol tidak seragam: teks menulis `p1 = 0,25`, rumus memakai `q1`, caption memakai `q₀` dan `q0` | Tetapkan satu notasi (mis. `q₀`, `q₁`) dan jelaskan relasi `p1` terhadapnya |

Catatan tambahan: `merupakan` muncul 6 kali dan `adalah` 17 kali. Tidak salah,
tetapi variasikan agar tidak monoton pada paragraf berurutan.

---

## 5. C. Gaya akademik (Lapisan 1–2)

### C1. Kalimat terlalu panjang (Lapisan 2.11)

| Lokasi | Kata | Masalah |
|---|---:|---|
| [137] | 50 | Satu kalimat tanya memuat tujuan, syarat, dua pertimbangan, dan luaran sekaligus |
| [140] | 48 | Definisi H1 menumpuk dua klaim (E dan F) dalam satu kalimat |
| [173] | 47 | Butir (b) mode bayangan menyisipkan tiga anak kalimat |
| [192] | 50 | Daftar data yang dikumpulkan tidak dipisah |
| [217] | 48 | Dua Δt (6 detik dan 2,3 detik) berpotensi membingungkan pembaca |
| [258] | 53 | Satu langkah loop lambat memuat lima aksi berurutan |

Contoh perbaikan [137]:

> Sebelum: *Bagaimana memodifikasi keputusan pembagian beban per-koneksi
> multi-WAN (1 fiber optik dan 2 starlink) agar adaptif terhadap degradasi dan
> pemulihan jalur melalui histeresis asimetris sekuensial dengan ambang adaptif
> berbasis kondisi operasional, dengan mempertimbangkan risiko antarjalur dan
> kapasitas cadangan, sehingga dihasilkan rasio PCC dengan perubahan pemetaan
> minimal tanpa mengurangi pemanfaatan jalur sehat?*

> Sesudah: *Bagaimana merumuskan keputusan pembagian beban per-koneksi pada
> jaringan multi-WAN (satu jalur FO dan dua jalur Starlink) yang adaptif
> terhadap degradasi dan pemulihan jalur? Keputusan tersebut harus memakai
> histeresis asimetris sekuensial dengan ambang adaptif berbasis kondisi
> operasional, memperhitungkan risiko antarjalur dan kapasitas cadangan, serta
> menghasilkan rasio PCC dengan perubahan pemetaan minimal tanpa mengurangi
> pemanfaatan jalur sehat.*

### C2. Paragraf terlalu padat (lebih dari 200 kata)

| Lokasi | Kata | Saran pemecahan |
|---|---:|---|
| [99] | 264 | Pecah menjadi: (a) pengantar + dua temuan Starlink/FO, (b) beban dan kapasitas, (c) tabel naratif hasil replay, (d) kesimpulan asimetri harus diturunkan |
| [105] | 218 | Pisahkan karakteristik fisik LEO dari dua sifat topologis |
| [135] | 210 | Pisahkan alur keputusan dari alasan kebaruan |

### C3. Diksi yang melemahkan

| Lokasi | Sebelum | Sesudah |
|---|---|---|
| [96] | `banyak dimanfaatkan` | `digunakan` + sitasi yang sudah ada |
| [96] | `dipetakan ke sejumlah kelompok (bucket)` | `dipetakan ke N kelompok (bucket)` (N didefinisikan di 1.2.4) |
| [97] | `setelah sejumlah sampel buruk berturut-turut` | `setelah k sampel buruk berturut-turut` |
| [94] | `disertai pemadaman singkat yang cukup sering` | `disertai pemadaman singkat, dengan laju yang dilaporkan pada (Ma et al., 2023)` |
| [116] | `masih merupakan parameter rekayasa` | `masih berupa parameter rekayasa` |
| [129] | `Margin tersebut bahkan dapat disesuaikan` | `Margin tersebut dapat disesuaikan` |
| [288] | `yaitu bahwa asimetri optimum mengecil` | `yaitu asimetri optimum mengecil` |
| [97], [103] | `umumnya` (dua kali sebagai pengisi) | hapus, atau ganti dengan angka |

### C4. Kata kerja lebih kuat daripada bukti (Lapisan 2.1 dan 4)

| Lokasi | Sebelum | Sesudah |
|---|---|---|
| [99] | `Asimetri tersebut terbukti bermanfaat` | `Pada rekaman ini, asimetri menurunkan paparan E dari 1,71% menjadi 1,52%` |
| [99] | `jalur yang terbukti buruk dalam 60 detik berikutnya` | `jalur yang teridentifikasi buruk dalam 60 detik berikutnya` |
| [152] | `memperkaya literatur load balancing adaptif` | `menambahkan satu kaitan antara teori deteksi perubahan sekuensial dan komitmen per-koneksi` |

Catatan: [98] dan [129] `terbukti meniadakan osilasi` saya **pertahankan**,
karena keduanya mengikuti sitasi (Tournaire et al., 2023) dan memang hasil uji
pihak ketiga, bukan klaim penulis.

### C5. Logika dan kohesi

- [173] `Perbandingan karena itu tetap berpasangan` menempatkan `karena itu`
  di tengah. Ubah menjadi `Karena itu, perbandingan tetap berpasangan`.
- [116] `akan tetapi` di tengah kalimat. Ubah menjadi `tetapi`.
- [139] `diuji secara eksperimental` bertabrakan dengan desain
  `kuasi-eksperimental` di 2.1. Ubah menjadi `diuji secara empiris`.

---

## 6. D. Disiplin klaim–bukti (Lapisan 4)

Ini temuan yang paling perlu perhatian Anda sebagai penulis, karena menyangkut
angka. Saya **tidak** mengubahnya, hanya menandai.

| # | Lokasi | Klaim | Yang kurang |
|---|---|---|---|
| D1 | [99] | `0,57–0,78 (gabungan 0,64, sekitar 86 kali peluang dasarnya)` | Penyebut tidak dinyatakan. Pembaca perlu peluang dasar (mis. 0,0074) agar "86 kali" bisa diverifikasi |
| D2 | [99] | `asimetri delapan kali` vs `empat kali` | Gaya angka campur (kata vs angka). Seragamkan `4 kali` / `8 kali` |
| D3 | [99] | `median ±4 detik` | Notasi `±` pada median ambigu. Tulis `median 4 detik (rentang antar-kuartil ...)` |
| D4 | [129] | `44 kali, 20 kali, dan 2 kali pada periode yang sama` | Panjang periode tidak disebut, padahal ini dasar perbandingan |
| D5 | [141] | `tanpa meningkatkan kapasitas tertahan (U) secara signifikan` | Kata `signifikan` menuntut uji. Nyatakan uji dan ambangnya, atau ganti `tanpa kenaikan U yang berarti` |
| D6 | [99] | `sekitar 45 jam efektif dalam lima sesi` | Rincian jam per sesi tidak ada. Cukup tambahkan rentang (mis. 4,5–13 jam per sesi) |

Catatan penting D1: dokumen pendamping
(`pembahasan_pra_penelitian/03_KARAKTERISASI_JALUR.md` dan
`04_STUDI_PENDAHULUAN.md`) mencatat korelasi **0,70–0,78**, sedangkan proposal
menulis **0,57–0,78**. Mohon dipastikan mana yang benar sebelum diseminarkan.

---

## 7. E. Inkonsistensi metodologis

| # | Lokasi | Temuan |
|---|---|---|
| E1 | Tabel 9 vs 2.7.3 | 2.7.3 menyatakan fase produksi diuji dengan **Mann–Whitney U** (sampel independen), tetapi Tabel 9 hanya mencantumkan uji-t berpasangan dan Wilcoxon. Tambahkan baris/kolom untuk Mann–Whitney |
| E2 | Tabel 9 baris H2 vs [141] | Teks H2 memuat `U`, tetapi Tabel 9 hanya membandingkan `E dan QoS klien: Skenario D vs A`. Selaraskan variabel yang diuji |

---

## 8. F. Struktur

1. **Bagian "LAPORAN PENYUNTINGAN NASKAH (LAPORAN 8–10)" [339] masih berada di
   dalam dokumen**, lengkap dengan Tabel 11–13, bullet, panah, em-dash, dan
   SHA-256 lama. Ini dokumentasi kerja, bukan bagian proposal. Keluarkan dari
   berkas yang akan diserahkan.
2. Lima gambar ditempatkan di paragraf bergaya **Heading 3** ([111], [118],
   [123], [127], [211]). Akibatnya gambar masuk struktur heading dan mengotori
   navigasi/Daftar Isi. Pindahkan ke paragraf Normal.
3. Enam paragraf Heading kosong tanpa isi ([64], [77], [108], [110], [292])
   sebaiknya dihapus agar tidak muncul sebagai baris kosong di Daftar Isi.

Catatan: Tabel 2 masih memuat placeholder `[isi model, kapasitas paket
IndiHome]`, `[isi CPU, RAM, storage]`, dan `[isi model]`. Ini harus diisi
sebelum seminar.

---

## 9. G. Peringatan: `.bak` sudah tertinggal dari `proposal_baru.docx`

Jika Anda memulihkan berkas ini, 16 perbaikan berikut akan hilang:

| Perbaikan di `proposal_baru.docx` | Status di `.bak` |
|---|---|
| `biaya keputusan` / `biaya komitmen` / `model biaya` diganti sesuai glosarium | Masih ada 10 kemunculan |
| H1 dan H2 ditulis ulang lebih ringkas, tanpa `secara signifikan` | Versi lama |
| Paragraf satuan biaya (koneksi-detik, kapasitas-detik) ditambahkan | Belum ada |
| Bagian Laporan Penyuntingan dihapus (398 ke 339 paragraf) | Masih ada |
| Tanda hubung `H1 -` diganti titik dua | Masih `H1 -` |
| `kapasitas cadangan headroom` dirapikan | Masih ada |
| `Cohen’s d` diseragamkan | Masih campur |

Kesimpulan praktis: **jangan pulihkan `.bak` sebagai dokumen kerja.** Pakai
`.bak` hanya sebagai rujukan riwayat, dan terapkan temuan audit ini pada
`proposal_baru.docx`.

---

## 10. Urutan tindakan yang saya sarankan

1. Perbaiki A1–A4 (empat salah cetak). Ini yang paling terlihat.
2. Hapus bagian Laporan Penyuntingan dan rapikan Tabel 12 menjadi Tabel 10.
3. Pindahkan lima gambar dari paragraf Heading ke paragraf Normal.
4. Selaraskan Tabel 9 dengan 2.7.3 (Mann–Whitney) dan dengan teks H2 (variabel U).
5. Pecah paragraf [99], [105], [135]; pecah kalimat [137], [140], [173], [192], [217], [258].
6. Verifikasi D1 (0,57–0,78 vs 0,70–0,78) dan lengkapi penyebut peluang dasar.
7. Terakhir, seragamkan judul subbab berbahasa Inggris (B2–B4).

## Konfirmasi

Audit ini tidak mengubah satu pun angka, persamaan, maupun sitasi. Berkas
`proposal_baru.pre_selaras.bak.docx` tidak dimodifikasi.
