# 05. Letak Novelty

> **Subbab sumber:** 1.2.10 (hlm 9), 2.5.4 (hlm 22), 1.4 (hlm 10), 1.5 (hlm 11).
> **Prasyarat:** `01`–`04` selesai. Berkas ini **tidak boleh** dibaca lebih dulu.
> **Tujuan:** menempatkan klaim novelty secara presisi — beserta batasnya.

---

## 5.1 Enam pertanyaan, dijawab langsung

### (a) Apakah novelty terletak pada formulasi ambang adaptif?

**Ya — ini yang terkuat.** [F] Bukti tekstualnya ada di 1.2.10 (hlm 9):

> "belum ditemukan penelitian yang menurunkan asimetri ambang deteksi sekuensial
> dari dinamika operasional jalur, komitmen per-koneksi, dan headroom kapasitas
> untuk pembagian beban multi-WAN berbasis hash dengan jalur yang berbagi risiko"

[I] Yang membuatnya *novel* bukan "adaptif"-nya, melainkan **sumber besaran**-nya:
biaya keputusan per-koneksi (λ, w, L, G) + headroom H. Ambang adaptif yang
diatur manual juga "adaptif", tetapi tanpa patokan.

### (b) Apakah arsitektur dua loop punya kontribusi metodologis?

**Sebagian — kontribusinya bersifat *enabling*, bukan temuan.** [I]

| Yang benar | Yang berlebihan |
|---|---|
| Dua skala waktu membuat ambang adaptif bisa dihitung **tanpa** membebani router [F, 2.5.6] | "Dua loop adalah kebaruan metodologis" |
| Pembagian kerja (cepat = deteksi, lambat = estimasi) dapat dipertanggungjawabkan secara teknis | "Belum ada yang memisahkan control plane dari data plane" |

Alasannya: pola *offloading controller* sudah dikenal dan **dikutip sendiri**
di 1.2.9 (Ali et al., 2025) [F]. Jadi klaim yang aman:

> "Pemisahan dua loop adalah **pilihan desain** yang memungkinkan lapisan
> keputusan berjalan ringan; kebaruannya bukan pada pemisahan itu, melainkan
> pada apa yang dijalankan di dalamnya."

### (c) Apakah ERD/Data Flow punya kontribusi terhadap mekanisme keputusan?

**Ya, tetapi sebagai *prasyarat*, bukan novelty.** [I]

Tanpa penyimpanan deret waktu (siklus_k, S↓/S↑, h↓/h↑, bucket_map):
- CUSUM tidak bisa dihitung (butuh urutan) [F, 2.5.2];
- replay offline tidak mungkin → perbandingan berpasangan gugur [F, 2.3.5];
- F tidak bisa dihitung (butuh riwayat bucket_map) [F, 2.7.4].

Jadi kontribusinya: **membuat klaim novelty dapat diuji**. Ini jawaban yang
kuat dan rendah risiko — tidak mengklaim basis data sebagai temuan.

### (d) Bagaimana komitmen per-koneksi dan headroom memengaruhi ambang?

**Ini jantung novelty.** Dua pengaruh yang berbeda arah:

```
KOMITMEN PER-KONEKSI  →  membuat asimetri PERLU
   kesalahan pemulihan menambat koneksi sepanjang umur L
   kesalahan evakuasi hanya menahan kapasitas 1 siklus
   → biaya tidak simetris → h↑ harus > h↓

HEADROOM H            →  membuat asimetri BERUBAH
   H besar: menahan kapasitas murah → asimetri boleh besar
   H kecil: menahan kapasitas mahal → β(H) membesar → asimetri mengecil
```

Dinyatakan dalam satu kalimat [I]:

> "Komitmen per-koneksi menjelaskan **mengapa** ambang harus asimetris;
> headroom menjelaskan **seberapa** asimetris pada kondisi saat itu."

Ini pasangan yang bagus karena menjawab dua pertanyaan berbeda yang biasanya
dicampur penguji.

### (e) CUSUM + peta aksi SRLG + kuantisasi hash: mekanisme baru atau integrasi?

**Integrasi — dan sebutkan itu dengan percaya diri.** [I]

Ketiga komponennya bukan baru: CUSUM (Lorden 1971), SRLG (sudah dikenal),
kuantisasi hash/consistent hashing (sudah dikenal). Yang baru adalah **rantai
keputusan** yang menyambungkan ketiganya dengan satu patokan besaran:

```
biaya keputusan per-koneksi + headroom
        ↓ (menentukan)
   h↓ dan h↑  ← inilah titik baru
        ↓ (memicu)
   status jalur → peta aksi SRLG → kuantisasi minimal-remap
```

**Mengapa "integrasi" bukan kelemahan:** dalam rekayasa jaringan, kontribusi
yang jujur dan dapat diuji hampir selalu berbentuk integrasi terkontrol, bukan
penemuan komponen dari nol. Yang harus dijaga: **klaim dipasang pada titik
sambungnya**, bukan pada komponennya.

> Kalimat siap pakai: "Saya tidak mengklaim CUSUM, SRLG, atau hashing sebagai
> temuan. Yang saya klaim adalah **titik sambung** di antara ketiganya: ambang
> yang diturunkan dari biaya per-koneksi dan headroom, lalu diterjemahkan ke
> rasio hash yang sadar SRLG dengan perubahan pemetaan minimal."

### (f) Bukti apa yang diperlukan untuk mempertahankan klaim?

| Jenis bukti | Sudah ada? | Yang masih diperlukan |
|---|---|---|
| **Matematis** — turunan h* dari fungsi objektif | Sebagian [F, 2.5.4] | turunan lengkap (bukan hanya hasil orde-pertama) + bentuk eksplisit β(H) |
| **Kalibrasi** — q₀, q₁, p₁ dari data | Ada [F, Tabel 5–6] | kalibrasi ulang pada data lebih panjang (dijanjikan di 2.5.3) |
| **Empiris** — E, U, F pada data nyata | Ada parsial [F, hlm 4; studi pendahuluan] | uji berpasangan D vs B, D vs C (H1) dan D vs A (H2) |
| **Ablasi** — memisahkan efek "asimetris" dari "adaptif" | **Belum** | pembanding tambahan: CUSUM asimetris **tetap** (rasio konstan) |
| **Netralitas** — bukan artefak platform | Direncanakan [F, 1.5] | hasil PCC vs nftables pada pola gangguan identik |
| **Reproduksibilitas** | Ada (record + mode LLR dicatat) [F] | skrip + dataset tersedia |

**Butir ablasi adalah yang paling kritis.** Tanpa itu, H1 hanya membuktikan
"CUSUM asimetris lebih baik dari simetris" — yang sudah diketahui dari studi
pendahuluan (0,18 % vs 1,53 %) [F, hlm 4], dan **bukan** kebaruan tesis.

---

## 5.2 Tabel pemisahan lima kolom (format yang diminta)

| # | Dasar teori yang sudah dikenal | Komponen yang diadopsi | Modifikasi yang dilakukan | Mekanisme yang benar-benar diusulkan | Kontribusi yang masih perlu dibuktikan |
|---|---|---|---|---|---|
| 1 | CUSUM optimal (Lorden 1971; Moustakides 1986) | Dua statistik S↓, S↑ dengan batas nol | dipakai per-koneksi multi-WAN | — (murni adopsi) | — |
| 2 | τ ≈ h/D ; ARL ≈ e^h | Hubungan ambang–kinerja | **patokan diganti**: dari ARL → biaya | **h\* = ln(C_salah·D / (ν·Δt·C_tunda))** | turunan lengkap + perbandingan dengan economic design klasik |
| 3 | Histeresis asimetris (handover LEO) | Dua ambang berbeda h↓ ≠ h↑ | asimetri dari **konstanta → variabel** | **β(H)** yang mengecilkan asimetri saat H menipis | bentuk fungsional β(H) + kalibrasi |
| 4 | Economic design of control charts | Gagasan optimasi biaya | objek biaya = **komitmen per-koneksi** + umur L | λwΔt dan λw·E[min(L,G)] sebagai C_salah per arah | estimasi L (Little) & G tervalidasi |
| 5 | Consistent/quantized hashing | N kelompok hash | diikat ke **status jalur** | minimal-remap saat transisi | bukti F turun tanpa E naik (terukur) |
| 6 | SRLG (routing backbone) | Konsep grup risiko | dipakai di **peta aksi** | aturan evakuasi SL → FO | skenario yang benar-benar mengaktifkan SRLG |
| 7 | Offloading controller | Kontroler eksternal | dua loop (6 s / 2 menit) | pemisahan skala waktu | **bukan** klaim novelty |
| 8 | Evaluasi QoS (delay/jitter/loss) | Metrik QoS klien | ditambah E, U, F berpasangan | protokol replay → shadow → produksi | standar pelaporan (G8) |

---

## 5.3 Di mana novelty **tidak** berada

Sengaja ditulis terpisah, karena inilah yang menyelamatkan Anda saat ditanya.

| Bukan di sini | Alasan |
|---|---|
| CUSUM | Optimal sejak 1971/1986; proposal sendiri menyebutnya [F, 1.2.6] |
| Histeresis asimetris | Sudah dipakai di handover seluler/LEO [F, 1.2.8] |
| SRLG | Konsep lama di routing backbone [F, 1.2.9] |
| Kuantisasi hash | Consistent hashing sudah dikenal [F, 2.5.5] |
| Dua loop / kontroler eksternal | Pola offloading controller [F, 1.2.9] |
| Tiga WAN + MikroTik | Konfigurasi lazim di lokasi penelitian [F, 1.2.3–1.2.4] |

---

## 5.4 Kalimat klaim yang aman (hafalkan salah satu)

**Versi pendek (untuk pembuka presentasi):**

> "Penelitian ini menurunkan **besar asimetri ambang** histeresis dari biaya
> keputusan yang khas pembagian beban per-koneksi dan dari headroom kapasitas —
> bukan dari batas alarm palsu atau tebakan — lalu menerjemahkannya menjadi rasio
> hash yang sadar risiko bersama dengan perubahan pemetaan minimal."

**Versi panjang (untuk menjawab "apa kebaruannya?"):**

> "Literatur punya tiga hal terpisah: CUSUM yang optimal untuk deteksi, histeresis
> asimetris untuk meredam osilasi, dan model biaya untuk optimasi. Yang belum ada
> adalah **menghubungkan ketiganya lewat satu kuantitas** — biaya keputusan
> per-koneksi dan headroom — sehingga besarnya asimetri menjadi turunan, bukan
> parameter. Pada telaah 50 paper 2023–2026 di Lampiran, sambungan itu belum
> ditemukan. Kontribusi saya ada di sambungan tersebut, bukan pada ketiga
> komponennya."

**Versi defensif (kalau ditekan "ini kan cuma integrasi"):**

> "Betul, ini integrasi — dan saya tidak mengklaim sebaliknya. Yang saya klaim
> adalah titik sambungnya dapat **diturunkan** (ada rumus), **diukur** (E, U, F),
> dan **direplikasi** (replay → shadow → produksi). Ketiga sifat itu yang
> membedakannya dari integrasi ad hoc."

---

## 5.5 Tiga kelemahan yang harus Anda akui lebih dulu

Mengakui lebih dulu jauh lebih kuat daripada dibongkar penguji.

| # | Kelemahan | Jawaban yang disiapkan |
|---|---|---|
| 1 | **Tidak ada ablasi** untuk memisahkan efek "asimetris" dari "adaptif" | "Pada proposal, pembanding B dan C menguji asimetri; untuk menguji sifat *adaptif*-nya, saya menambahkan pembanding CUSUM asimetris dengan rasio tetap pada tahap pengujian." |
| 2 | **Satu situs** → generalisasi terbatas | "Ini batasan yang saya nyatakan di 1.7; kontribusi saya adalah mekanisme + bukti kelayakan pada satu situs, bukan klaim universal." |
| 3 | **β(H) belum berbentuk eksplisit** | "Bentuk fungsionalnya ditetapkan pada Simulation Prototyping; yang diklaim sekarang adalah arah pengaruh dan mekanisme pembaruan di loop lambat." |

---

## 5.6 Peta satu halaman (untuk dicetak)

```
                    ┌──────────────────────────────────────┐
                    │  YANG SUDAH ADA (jangan diklaim)     │
                    │  CUSUM · histeresis · SRLG · hashing │
                    │  offloading controller · PCC         │
                    └───────────────┬──────────────────────┘
                                    │  dipakai sebagai alat
                                    ▼
        ┌───────────────────────────────────────────────────────┐
        │              TITIK SAMBUNG (klaim utama)              │
        │                                                       │
        │   biaya keputusan per-koneksi      headroom H         │
        │   λ·w·Δt  ·  λ·w·E[min(L,G)]           │              │
        │            └──────────┬────────────────┘              │
        │                       ▼                               │
        │            h↓ , h↑  (diturunkan, bukan ditebak)        │
        └───────────────────────┬───────────────────────────────┘
                                │
                                ▼
        ┌───────────────────────────────────────────────────────┐
        │  PENERJEMAH (adopsi + modifikasi kecil)               │
        │  status → peta aksi SRLG → kuantisasi minimal-remap   │
        └───────────────────────┬───────────────────────────────┘
                                │
                                ▼
        ┌───────────────────────────────────────────────────────┐
        │  BUKTI (yang harus dilengkapi)                        │
        │  H1: E↓ F↓ pada U setara      H2: E↓ QoS↑ tanpa U↑   │
        │  + ablasi asimetri-tetap   + PCC vs nftables          │
        └───────────────────────────────────────────────────────┘
```

---

## Ringkasan inti

1. Novelty **utama** = penurunan h↓/h↑ dari biaya per-koneksi + headroom (2.5.4).
2. Dua loop = **enabling**; ERD = **prasyarat uji**; keduanya bukan klaim.
3. CUSUM + SRLG + hashing = **integrasi**; klaim dipasang di titik sambung.
4. Bukti yang paling kurang = **ablasi** (asimetri tetap vs adaptif).

## Hubungan dengan penelitian Anda

H1 menguji klaim novelty; H2 menguji manfaatnya bagi pengguna. Kalau hanya satu
yang bisa dipertahankan, **H1 yang harus menang** — karena H1 adalah tesisnya,
sedangkan H2 adalah penerapannya.

---

## Cek pemahaman

1. Dalam satu kalimat: apa yang membuat "adaptif" pada penelitian ini berbeda
   dari "adaptif" yang diatur manual?
2. Mengapa klaim "dua loop adalah kebaruan" berisiko? Apa buktinya di proposal?
3. Sebutkan tiga bukti yang sudah ada dan dua bukti yang masih kurang.
4. Jika penguji berkata "ini hanya integrasi", jawab dalam tiga kalimat.

<details>
<summary>Kunci ringkas</summary>

1. Adanya **patokan** besaran: biaya keputusan per-koneksi + headroom, sehingga
   besarnya asimetri adalah **turunan**, bukan pilihan.
2. Karena pola offloading controller sudah dikenal dan dikutip di 1.2.9
   (Ali et al., 2025). Klaimkan sebagai desain.
3. Sudah ada: turunan h* orde-pertama (2.5.4), kalibrasi q₀ (Tabel 5),
   bukti empiris awal E–U (hlm 4, Gambar 10). Masih kurang: **ablasi**
   (asimetri tetap) dan bentuk eksplisit β(H) + hasil PCC vs nftables.
4. "Betul, ini integrasi, dan saya tidak mengklaim komponennya baru. Yang saya
   klaim adalah titik sambungnya dapat diturunkan, diukur dengan E/U/F, dan
   direplikasi lewat replay–shadow–produksi."

</details>
