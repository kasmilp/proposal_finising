# 01. Research Gap dan Novelty

> **Subbab sumber:** 1.2.6–1.2.10 (hlm 6–10), 1.3 (hlm 10), Lampiran 1 State of the Art (hlm 33).
> **Prasyarat:** tidak ada. Ini titik masuk termudah.
> **Tujuan:** setelah berkas ini, Anda dapat menjelaskan *mengapa* penelitian ini perlu ada — bukan *bagaimana* cara kerjanya.

---

## 1.1 Masalah ilmiah yang sebenarnya

Mahasiswa biasanya menjawab "mendeteksi degradasi jalur". Itu **alatnya**, bukan
masalahnya. Masalah penelitian ini berlapis tiga, dan penguji akan menaiki
lapisan itu satu per satu.

### Lapis 1 — gejala operasional [F, 1.1 & 2.2]

Lokasi penelitian: RT/RW Net dengan **satu jalur FO dan dua terminal Starlink**,
memakai PCC dengan rasio statis 1:1:1 yang ditetapkan sekali pada tahap
konfigurasi dan tidak dievaluasi ulang [F, 1.2.4/1.2.5].

Ketika satu jalur memburuk, router **tetap** mengirim porsi koneksi baru ke jalur
itu. Studi pendahuluan proposal mengukur akibatnya (hlm 4):

| Temuan studi pendahuluan | Angka [F] |
|---|---|
| Porsi beban jatuh ke jalur yang terbukti buruk dalam 60 detik berikutnya (rasio statis 1:1:1) | **6,62 %** |
| Aturan k-sampel-berturut | 6,24 % dengan **55 perubahan status/jam** |
| CUSUM dua arah **simetris** | 1,53 % dengan 16,9 perubahan/jam |
| CUSUM dengan ambang pemulihan 4× ambang evakuasi | **0,18 %** dengan **1,6** perubahan/jam |

Baris terakhir adalah petunjuk terkuat: **asimetri bekerja**. Tetapi pada sesi
25 November yang didominasi episode singkat, asimetri 8× hanya menurunkan
paparan 1,71 % → 1,52 % sambil **menahan 21 % kapasitas sehat** [F, hlm 4].
Artinya: asimetri yang tepat **berbeda antar-kondisi** — dan itulah celahnya.

### Lapis 2 — sebab teknisnya [F, 1.2.6–1.2.9]

Untuk bereaksi, praktik memakai *failover* berbasis probe: jalur dinyatakan gagal
setelah *k* sampel buruk berturut-turut, dan pulih setelah *time-to-restore*
(hold-down/wait-to-restore) [F, 1.1 hlm 3]. Dua angka itu menentukan segalanya,
dan di praktik:

- **ditetapkan heuristik** — "k = 3, tunggu 30 detik" karena kebiasaan, bukan turunan;
- **dibuat simetris** — syarat pulih dibuat sama atau hampir sama dengan syarat gagal.

Akibatnya muncul dua kesalahan yang **tidak bisa dikompromikan sekaligus**
dengan satu angka:

```
terlalu peka  → FLAPPING   (44 transisi/jam pada rekaman Starlink A, [F] 1.2.8)
terlalu tumpul → PAPARAN   (koneksi telanjur dikirim ke jalur buruk)
```

### Lapis 3 — sebab ilmiah (inti tesis) [F, 1.2.9 + 2.5.4; I]

Di sini pembeda proposal ini dari pekerjaan lain: pada pembagian beban
**per-koneksi**, keputusan berlaku sepanjang umur koneksi, sehingga **kedua
kesalahan tidak berbiaya sama**:

| Kejadian | Akibat | Biaya per siklus [F] |
|---|---|---|
| Keterlambatan evakuasi | koneksi baru dikirim ke jalur buruk | **λ·w·Δt** (2.5.4) |
| Pemulihan terlalu cepat | koneksi tertambat di jalur yang belum pulih, sepanjang umur koneksi | **λ·w·E[min(L, G)]**, L = umur koneksi, G = sisa degradasi (2.5.4) |
| Evakuasi palsu | kapasitas jalur sehat menganggur sementara | kecil bila **headroom H** besar (2.5.4) |
| Pemulihan terlambat | kapasitas sehat tertahan | sebanding kapasitas tertahan (2.5.3) |

Karena λ (laju koneksi baru), w (porsi beban), L (umur koneksi), G (sisa
degradasi), dan H (headroom) **berubah menurut waktu dan kondisi jaringan**,
maka besar asimetri yang optimal pun berubah. Selama ini ia diperlakukan sebagai
**konstanta rekayasa**.

### Rumusan satu kalimat (hafalkan)

> Masalahnya bukan "bagaimana mendeteksi perubahan", melainkan
> **"bagaimana menetapkan seberapa asimetris ambang evakuasi dan pemulihan —
> secara terkendali, per-koneksi, dan sadar kapasitas — alih-alih menebaknya"**.

---

## 1.2 Keterbatasan penelitian terdahulu

Proposal menelaah **50 paper 2023–2026** dan merangkumnya menjadi **8 celah
(G1–G8)** yang dipetakan ke **4 titik kontribusi (K1–K4)** [F, Lampiran 1].
Tabel berikut menautkan tiap celah ke jejaknya di naskah, supaya Anda bisa
menunjuk halamannya saat ditanya.

| Celah | Isi keterbatasan | Bukti paper | Jejak di proposal |
|---|---|---|---|
| **G1** | Rasio PCC/SD-WAN statis; failover reaktif | P11, P12, P18, P19, P20 | 1.2.4–1.2.5 (hlm 5–6), 1.1 (hlm 3) |
| **G2** | Ambang QCD diturunkan dari **batas ARL**, bukan dari konsekuensi keputusan | P23, P24, P26, P40 | 1.2.7 (hlm 7) |
| **G3** | Histeresis simetris / margin heuristik; asimetri tak dikaitkan komitmen per-koneksi | P32–P35 | 1.2.8 (hlm 8) |
| **G4** | Kuantisasi hash belum sadar status jalur | P13–P16 | 1.2.4 (hlm 5), 2.5.5 (hlm 24) |
| **G5** | SRLG hanya untuk pasangan jalur primer/backup | P21, P48–P50 | 1.2.9 (hlm 9) |
| **G6** | Traffic engineering LEO di level konstelasi, bukan gateway pelanggan | P45–P47 | 1.2.2 (hlm 4) |
| **G7** | Model konsekuensi keputusan belum memuat **umur koneksi L** | P38–P40 | 1.2.9 (hlm 9) |
| **G8** | Evaluasi E/U/F belum menjadi standar pelaporan | P12, P18, P20 | 2.6.1 (hlm 26), 2.7 (hlm 28) |

Kalimat proposal yang harus Anda kutip persis [F, 1.2.8 hlm 8]:

> "Celah yang tersisa adalah besarnya asimetri, yang pada literatur di atas
> ditetapkan sebagai parameter rekayasa dan belum dikaitkan dengan komitmen
> per-koneksi."

**Celah yang paling menentukan adalah G2 + G3 + G7** — ketiganya bertemu di satu
titik: *ambang histeresis yang asimetrinya diturunkan dari konsekuensi keputusan,
bukan ditetapkan*.

---

## 1.3 Mengapa keterbatasan itu menjadi *research gap*

"Belum ada" bukan otomatis gap. Ada tiga syarat, dan Anda harus bisa menyebut
ketiganya.

### Syarat 1 — ada kebutuhan yang tidak terpenuhi [F]

Praktik PCC membutuhkan keputusan adaptif; keputusan adaptif membutuhkan patokan
besaran. Tanpa patokan konsekuensi keputusan, "adaptif" hanya berarti
"berubah-ubah".

### Syarat 2 — kebutuhan bisa dipenuhi dengan alat yang sudah ada [F/I]

CUSUM sudah optimal di bawah kriteria Lorden [F, 1.2.6], *economic design of
control charts* sudah tersedia [T], hukum Little untuk umur koneksi sudah dipakai
[F, 2.5.6]. Jadi ini **gap integrasi**, bukan gap yang mustahil dipecahkan —
dan itu justru membuatnya kredibel.

### Syarat 3 — penggabungan menghasilkan sifat baru yang **terukur** [F]

Bukan "lebih baik" secara umum, tetapi tiga metrik yang bisa diuji berpasangan:
**E** (paparan), **U** (kapasitas tertahan), **F** (frekuensi rekonfigurasi)
[F, 2.6.1 hlm 26].

### Rantai logika gap

```
PCC statis (G1) ── butuh adaptasi ──> failover probe  (heuristik, simetris)
                                           │
                  QCD/CUSUM tersedia, TAPI ambangnya dari ARL (G2)
                                           │
                  histeresis tersedia, TAPI asimetrinya konstanta (G3)
                                           │
                  model konsekuensi keputusan tersedia, TAPI tanpa umur koneksi (G7)
                                           │
        ──>  CELAH: asimetri ambang belum pernah DITURUNKAN dari
             konsekuensi keputusan per-koneksi + headroom
```

Bacalah rantai ini dari atas ke bawah saat menjawab; penguji biasanya berhenti
dan bertanya pada kotak yang tidak Anda sebut.

---

## 1.4 Perbedaan dengan penelitian terdahulu

| Aspek | Terdahulu (G1–G8) | Penelitian ini [F] |
|---|---|---|
| Sumber ambang | ARL / parameter rekayasa | fungsi objektif (biaya keputusan salah dan biaya penundaan, §2.5.4) + headroom H |
| Asimetri h↓ vs h↑ | konstanta atau simetris | **variabel**; mengecil saat H menipis (2.5.4) |
| Unit keputusan | site / overlay / agregat | **per-koneksi** (λ, w, L, G) (1.2.9) |
| Risiko antarjalur | SRLG untuk primer/backup | SRLG dipakai di **peta aksi**: evakuasi SL → FO (2.5.5) |
| Perubahan pemetaan | rehash/reassign bebas | **minimal-remap** pada N grup hash (2.5.5) |
| Evaluasi | QoS atau throughput saja | **E, U, F** + QoS, berpasangan (2.6.1, 2.7.3) |
| Aktuator | satu platform | PCC RouterOS **dan** nftables (netral-vendor) (2.5.5, 1.5) |

---

## 1.5 Tiga jenis novelty — jangan dicampur

Ini pertanyaan penguji yang paling sering menjebak, karena kata "novelty" dipakai
untuk tiga hal berbeda.

### a. Novelty algoritma (formulasi)

Ada persamaan/aturan baru yang bisa ditunjukkan berbeda dari yang lama.

> **Milik Anda:** penurunan **h↓ dan h↑ dari konsekuensi keputusan per-koneksi
> dan headroom** (§2.5.4, hlm 22) [F].

### b. Novelty arsitektur (susunan komponen)

Komponen lama disusun dengan pembagian kerja baru sehingga muncul sifat sistem
baru.

> **Milik Anda:** **dua loop** — cepat (Δt ≈ 6 s) untuk deteksi, lambat (2 menit)
> untuk estimasi λ, L, H [F, 2.5.6].
> **Tetapi hati-hati** [I]: pola "kontroler di luar data plane" sudah dikenal
> (Ali et al., 2025, dikutip di 1.2.9). Jadi ini **desain yang memungkinkan
> (enabling)**, bukan klaim kebaruan kuat.

### c. Kontribusi implementasi

Realisasi pada platform nyata + bukti empiris.

> **Milik Anda:** PCC RouterOS **dan** nftables sebagai pembanding netral-vendor;
> replikasi bertahap replay → mode bayangan → produksi; rekaman 5 sesi [F, 1.5, 2.3].

### Tabel pembeda cepat

| Pertanyaan | Jawaban |
|---|---|
| Apa yang **tidak** saya klaim baru? | CUSUM, histeresis asimetris, SRLG, kuantisasi hash, offloading controller |
| Apa yang saya klaim **dimodifikasi**? | Sumber ambang (ARL → konsekuensi keputusan), asimetri (konstanta → variabel β(H)) |
| Apa yang saya klaim **baru**? | Penurunan asimetri ambang dari dinamika operasional jalur, komitmen per-koneksi, dan headroom kapasitas, lalu diterjemahkan ke rasio hash sadar-SRLG dengan minimal-remap |

---

## 1.6 Apakah klaim novelty didukung? (penilaian jujur)

| Klaim | Status | Alasan |
|---|---|---|
| Asimetri ambang belum pernah diturunkan dari konsekuensi keputusan per-koneksi + headroom | **Didukung, dengan kualifikasi** | Benar untuk 50 paper yang ditelaah; tulis "belum ditemukan pada telaah 2023–2026", **bukan** "belum pernah ada" |
| h* = ln(C_salah·D / (ν·Δt·C_tunda)) adalah turunan orde-pertama | **Didukung** | Ada di 2.5.4; konsisten dengan τ ≈ (h/D)·Δt di 2.5.3 |
| Asimetri mengecil saat headroom menipis | **Didukung empiris awal** | Sesi 25 Nov: rasio 1→4 hanya menurunkan E 1,69→1,60 % tetapi U naik 3,2→12,0 % [F, 2.5.4] |
| Dua loop = kontribusi metodologis | **Lemah** | Pola offloading controller sudah ada; klaimkan sebagai **desain**, bukan novelty |
| H1 mengisolasi efek "asimetri adaptif" | **Belum** | Pembanding B (k-sampel) dan C (CUSUM simetris) tidak mengisolasi β(H). Perlu ablasi tambahan (lihat `05` §5) |
| Generalisasi ke lokasi lain | **Belum** | Satu situs; nyatakan sebagai batasan (1.7) |

### Dua pertanyaan yang paling mungkin muncul

**1. "Apa bedanya dengan *economic design of control charts* (Lorenzen–Vance)?"** [T]

> Bedanya pada **objek konsekuensinya**. Economic design klasik memodelkan biaya
> inspeksi/produksi. Di sini objeknya adalah **komitmen per-koneksi** —
> λwΔt (keterlambatan) dan λw·E[min(L,G)] (pemulihan keliru) — yang khas
> pembagian beban per-koneksi dan tidak muncul pada chart produksi, ditambah
> **headroom H** sebagai pengubah asimetri dua arah.

**2. "Kalau E turun tapi U naik, bukankah itu cuma memindahkan biaya?"**

> Justru itu alasan ambang harus **adaptif**. β(H) membuat asimetri mengecil
> saat H menipis, sehingga U tidak membengkak. Dan itulah yang diuji:
> H1 mensyaratkan "**pada U setara**"; H2 mensyaratkan "**tanpa meningkatkan U
> secara signifikan**" [F, 1.4].

### Jawaban siap pakai: "biaya komitmen itu apa?"

Ini pertanyaan yang **pasti** muncul, dan jawabannya bukan "biaya internet".

> "Biaya komitmen per-koneksi adalah **konsekuensi kinerja yang ditanggung karena
> router sudah mengikat sebuah koneksi ke satu jalur sampai koneksi itu selesai**.
> Ikatan itu tidak bisa ditarik tanpa memutus koneksi, sehingga kesalahan
> keputusan dibayar **sepanjang umur koneksi**, bukan selama satu siklus."

**Satuan yang dipakai adalah koneksi-detik dan kapasitas-detik, bukan rupiah**
[F, 2.5.4]:

| Kejadian | Yang dibayar | Ukuran [F] | Lama bayar |
|---|---|---|---|
| Evakuasi terlambat | koneksi baru dikirim ke jalur buruk | λ·w·Δt | 1 siklus |
| Pemulihan terlalu cepat | koneksi baru tertambat di jalur belum pulih | λ·w·E[min(L, G)] | sepanjang umur L |
| Evakuasi palsu | kapasitas jalur sehat menganggur | kecil bila **H** besar | selama evakuasi |
| Pemulihan terlambat | kapasitas sehat tertahan | sebanding kapasitas tertahan × β(H) | selama tertahan |

Karena `E[min(L,G)] ≫ Δt`, kesalahan pemulihan lebih mahal daripada kesalahan
evakuasi — **asimetri waktu → asimetri konsekuensi → asimetri ambang**. Pemisahan
peran: **komitmen per-koneksi menjelaskan *mengapa* ambang harus asimetris;
headroom H menjelaskan *seberapa* asimetris pada kondisi saat itu.**

Satu kalimat penutup bila ditanya soal angka:

> "Ambang hanya bergantung pada **rasio** biaya satu keputusan salah terhadap
> biaya per siklus penundaan, sehingga keduanya saling membatalkan di dalam
> logaritma; yang diperlukan hanyalah penetapan satuan yang konsisten, bukan
> nilai rupiah."

Kata **"biaya"** di panduan ini sengaja dipertahankan hanya sebagai istilah
matematis (§2.5.4). Di dalam naskah proposal, prosa di luar §2.5.4 memakai
**"konsekuensi keputusan per-koneksi"** agar tidak dibaca sebagai biaya uang.

---

## 1.7 Batas klaim yang aman

Gunakan kalimat-kalimat ini apa adanya; jangan dilebihkan.

1. [F] "Belum **ditemukan pada telaah 50 paper 2023–2026** penelitian yang
   menurunkan asimetri ambang deteksi sekuensial dari dinamika operasional jalur,
   komitmen per-koneksi, dan headroom kapasitas untuk pembagian beban multi-WAN
   berbasis hash dengan jalur yang berbagi risiko." — ini **kalimat proposal
   sendiri** (1.2.10, hlm 9).
2. [I] Klaim novelty **terkuat** ada pada formulasi 2.5.4; dua loop dan
   netral-vendor adalah **pendukung**, bukan inti.
3. [I] Jangan pernah mengatakan "CUSUM baru", "histeresis baru", atau "SRLG baru".

---

## Ringkasan inti

1. Masalah ilmiah = **menetapkan besar asimetri ambang**, bukan mendeteksi perubahan.
2. Gap sah karena tiga bidang (QCD, PCC/hash, SRLG-histeresis LEO) belum bertemu
   di satu kuantitas: **konsekuensi keputusan per-koneksi + headroom**.
3. Novelty terkuat ada di **formulasi 2.5.4**; arsitektur dua loop = enabling;
   implementasi = bukti empiris.
4. Klaim dibatasi pada **telaah 50 paper 2023–2026**, bukan klaim universal.

## Hubungan dengan penelitian Anda

Seluruh berkas ini bermuara ke **H1** [F, 1.4]: H1 sebenarnya adalah *uji atas
klaim novelty*, karena membandingkan ambang adaptif dengan ambang heuristik/simetris
**pada U setara**. Kalau H1 gagal, klaim novelty ikut gugur — karena itu definisi
E, U, F dan kontrol "U setara" harus ketat.

---

## Cek pemahaman

1. Sebutkan tiga lapis masalah penelitian ini, lalu nyatakan satu kalimat
   rumusan masalahnya dari ingatan.
2. Mengapa "belum ada yang meneliti" saja tidak cukup untuk disebut research gap?
   Sebutkan tiga syaratnya.
3. Dari delapan celah (G1–G8), mana tiga yang paling menentukan? Mengapa ketiganya
   saling terkait?
4. Bedakan novelty algoritma, arsitektur, dan implementasi pada penelitian ini —
   masing-masing satu kalimat, dan sebutkan satu hal yang **tidak** Anda klaim.

<details>
<summary>Kunci ringkas (buka setelah menjawab)</summary>

1. (a) gejala: rasio statis + failover reaktif → paparan/flapping;
   (b) teknis: ambang heuristik & simetris;
   (c) ilmiah: konsekuensi kedua kesalahan tidak sama pada keputusan per-koneksi.
   Rumusan: *"bagaimana menetapkan seberapa asimetris ambang evakuasi/pemulihan
   secara terkendali, per-koneksi, dan sadar kapasitas — bukan menebaknya"*.
2. Harus ada (i) kebutuhan nyata, (ii) dapat dipenuhi alat yang ada, (iii) hasilnya
   terukur. "Belum ada" tanpa ketiganya hanya celah kosmetik.
3. **G2** (ambang dari ARL, bukan konsekuensi keputusan), **G3** (asimetri konstanta), **G7**
   (model konsekuensi keputusan tanpa umur koneksi). Ketiganya bertemu di satu titik: sumber
   besaran asimetri.
4. Algoritma = penurunan h↓/h↑ dari konsekuensi keputusan + headroom. Arsitektur = dua loop
   (enabling, bukan klaim kuat). Implementasi = PCC + nftables, replikasi
   bertahap. Yang **tidak** diklaim: CUSUM, histeresis, SRLG, kuantisasi hash.

</details>
