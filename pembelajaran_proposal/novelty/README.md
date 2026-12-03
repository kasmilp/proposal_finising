# Modul Novelty: Research Gap, Arsitektur, ERD/Data Flow, dan Formulasi Algoritma

> **Sumber utama:** `proposal_baru.pre_selaras.bak.docx` (49 hlm; badan 1–36).
> **Sifat modul:** bahan belajar untuk **seminar proposal**. Tidak ada satu pun
> perubahan pada naskah proposal. Bila modul ini menemukan celah pada dokumen,
> celah itu **dicatat** (lihat `05_LETAK_NOVELTY.md` §5), bukan diperbaiki diam-diam.

Modul ini menjawab satu pertanyaan: **"kalau ditanya penguji, apa yang bisa saya
pertanggungjawabkan?"** Karena itu setiap klaim diberi label sumber:

| Label | Arti |
|---|---|
| **[F]** | **Fakta** — tertulis/dapat dihitung langsung dari proposal. Aman dikutip. |
| **[I]** | **Interpretasi** — simpulan saya dari membaca dokumen, bukan kalimat proposal. Sebut "menurut saya" saat menjawab. |
| **[T]** | **Teori tambahan** — pengetahuan umum di luar proposal. Boleh dipakai, tetapi jangan diklaim sebagai isi proposal. |

---

## Daftar berkas

| No | Berkas | Isi | Subbab proposal |
|---|---|---|---|
| 01 | `01_RESEARCH_GAP.md` | Masalah ilmiah, keterbatasan terdahulu (G1–G8), mengapa menjadi gap, perbedaan, tiga jenis novelty | 1.2.6–1.2.10, 1.3, Lampiran |
| 02 | `02_ARSITEKTUR_SISTEM.md` | Komponen satu per satu: fungsi, data masuk, proses, keluaran; mana yang umum vs kontribusi | 2.5.1, 2.5.6 |
| 03 | `03_ERD_DATA_FLOW.md` | ERD vs Data Flow, 6 jenis record, perjalanan satu data, kekurangan rancangan | 2.5.2 |
| 04 | `04_FORMULASI_MATEMATIS.md` | A. observasi & LLR · B. CUSUM dua arah · C. ambang adaptif · D. peta aksi & kuantisasi — **dengan angka proposal** | 2.5.3–2.5.5 |
| 05 | `05_LETAK_NOVELTY.md` | Di mana novelty benar-benar berada, tabel 5 kolom, bukti yang masih kurang | 1.2.10, 2.5.4 |
| 06 | `06_SEMINAR_TANYA_JAWAB.md` | 25 pertanyaan penguji + jawaban bertingkat + jebakan | semua |
| 07 | `07_LATIHAN_DAN_KUNCI.md` | Latihan bertahap + kunci + rubrik penilaian diri | semua |

---

## Urutan belajar (jangan dilompati)

```
01 Research Gap     → mengapa penelitian ini ada (tanpa ini, novelty tak bermakna)
      │
02 Arsitektur       → siapa melakukan apa, di mana, seberapa cepat
      │
03 ERD/Data Flow    → data apa yang harus ada agar algoritma bisa jalan
      │
04 Formulasi        → matematika yang mengubah data menjadi keputusan
      │
05 Letak Novelty    → setelah paham 01–04, barulah klaim novelty bisa dinilai
      │
06 Tanya-Jawab      → simulasi penguji
      │
07 Latihan          → uji diri
```

**Aturan:** jangan masuk `05` sebelum `04` selesai. Klaim novelty tanpa formulasi
hanya slogan — dan itu yang paling cepat dipatahkan penguji.

---

## Peta cepat: subbab proposal ↔ berkas modul

| Subbab (hlm) | Isi | Berkas |
|---|---|---|
| 1.2.6 (6) | Quickest change detection, ARL | 01, 04 |
| 1.2.7 (7) | CUSUM dua arah, LLR, tunda Lorden | 01, 04B |
| 1.2.8 (8) | Histeresis asimetris, flapping 44/20/2 | 01, 04B |
| 1.2.9 (9) | Komitmen per-koneksi, headroom, SRLG | 01, 04C |
| 1.2.10 (9) | Integrasi; pernyataan kebaruan | 01, 02, 05 |
| 1.3 (10) | Rumusan masalah | 01 |
| 1.4 (10) | H1 & H2 | 05, 06 |
| 1.5 (11) | Tujuan (4 butir) | 01, 05 |
| 2.5.1 (18) | Arsitektur, 3 WAN, kontroler, API-SSL | 02 |
| 2.5.2 (19) | ERD/Data Flow, Tabel 4 (8 kolom) | 03 |
| 2.5.3 (21) | Model observasi, LLR, CUSUM, Tabel 5–6 | 04A, 04B |
| 2.5.4 (22) | Fungsi objektif, h↓/h↑, β(H), Gambar 10 | 04C |
| 2.5.5 (24) | Peta aksi, kuantisasi N=3, PCC & nftables | 04D |
| 2.5.6 (24) | Diagram alur, loop cepat & lambat | 02, 03 |
| Lampiran 1 (33) | State of the Art (50 paper) | 01 |

---

## Tiga hal yang paling sering salah dipahami

1. **"Novelty-nya CUSUM."** Salah. CUSUM sudah optimal sejak Lorden (1971) dan
   Moustakides (1986) — proposal sendiri menyebutnya [F, 1.2.6]. CUSUM di sini
   **alat**, bukan klaim.
2. **"Adaptif = berubah-ubah mengikuti data."** Salah. Adaptif yang bisa
   dipertanggungjawabkan berarti **ada patokan** — di sini patokannya biaya
   keputusan + headroom (2.5.4). Tanpa patokan, "adaptif" hanya nama lain dari
   "tanpa kalibrasi".
3. **"U lebih kecil selalu lebih baik."** Salah. U adalah **harga** dari E yang
   rendah. H1 justru mensyaratkan pembandingan **pada U setara** [F, 1.4].
   Karena itu E, U, F harus dibaca sebagai satu triad, bukan tiga angka terpisah.

---

## Cara memakai modul ini untuk seminar

1. Baca `01`–`05` berurutan sambil membuka proposal pada halaman yang dirujuk.
2. Hafalkan **satu kalimat rumusan masalah** (ada di `01` §1.1) dan **satu kalimat
   klaim aman** (ada di `05` §5).
3. Latihan lisan: `06`, jawab tanpa membaca, rekam.
4. Uji tertulis: `07`, nilai dengan rubrik.
