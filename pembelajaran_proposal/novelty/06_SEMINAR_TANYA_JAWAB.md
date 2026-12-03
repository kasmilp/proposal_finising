# 06. Seminar: Tanya-Jawab Penguji

> **Tujuan:** latihan lisan. Jawab **tanpa membaca** kunci, rekam suara, lalu
> bandingkan. Target: 60–90 detik per pertanyaan.
> **Prasyarat:** `01`–`05`.

**Aturan menjawab** (dipakai di semua jawaban di bawah):

1. **Satu kalimat tesis** dulu, baru detail.
2. **Tunjuk lokasi**: sebut subbab/halaman. Penguji menilai apakah Anda mengenal
   dokumen sendiri.
3. **Bedakan klaim**: "saya klaim" vs "ini adopsi".
4. **Akui batas** sebelum ditanya.

---

# Bagian A — Gap & Novelty (7 pertanyaan)

### A1. "Apa masalah penelitian Anda?"

> Bukan mendeteksi degradasi — detektor sudah ada dan optimal. Masalahnya
> **menetapkan seberapa asimetris ambang evakuasi dan pemulihan**: praktik
> menebaknya (heuristik) dan membuatnya simetris, padahal pada pembagian beban
> per-koneksi kedua kesalahan berbiaya berbeda. (1.3, hlm 10)

*Jebakan:* kalau Anda mulai dari "CUSUM", penguji akan menyimpulkan Anda tidak
paham letak masalah.

### A2. "Apa bedanya dengan penelitian sebelumnya?"

> Tiga hal: **sumber ambang** (biaya, bukan ARL), **asimetri** (variabel, bukan
> konstanta), dan **unit keputusan** (per-koneksi: λ, w, L, G). (1.2.10)

### A3. "Mengapa 'belum ada' bisa disebut research gap?"

> Karena tiga syarat terpenuhi: ada kebutuhan nyata, bisa dipecahkan dengan alat
> yang sudah ada (CUSUM + economic design + Little), dan hasilnya terukur lewat
> E, U, F. Jadi ini gap integrasi, bukan gap kosong.

### A4. "Novelty Anda apa? Satu kalimat."

> Penurunan besar asimetri ambang histeresis dari **biaya keputusan per-koneksi
> dan headroom kapasitas**, lalu penerjemahannya ke rasio hash sadar-SRLG dengan
> perubahan pemetaan minimal. (2.5.4)

### A5. "CUSUM itu baru?"

> Tidak. Optimal sejak Lorden 1971 dan Moustakides 1986 — proposal saya
> menyebutnya di 1.2.6. CUSUM adalah **alat**, bukan klaim.

### A6. "Kalau semua komponennya lama, ini cuma integrasi?"

> Betul, ini integrasi, dan saya tidak mengklaim sebaliknya. Yang saya klaim
> titik sambungnya: dapat **diturunkan** (ada rumus h*), **diukur** (E/U/F), dan
> **direplikasi** (replay → shadow → produksi).

### A7. "Apa yang belum terbukti dari klaim Anda?"

> Dua: **ablasi** yang memisahkan efek "asimetris" dari "adaptif", dan bentuk
> fungsional β(H). Keduanya saya rencanakan pada tahap Simulation Prototyping.

---

# Bagian B — Arsitektur (6 pertanyaan)

### B1. "Gambarkan arsitektur sistem Anda."

> Tiga WAN di satu Router MikroTik — FO, Starlink A, Starlink B — dengan
> kontroler eksternal lewat API-SSL. Kontroler yang menyuruh ping, membaca stok
> koneksi, dan menulis pemetaan; router hanya meneruskan. (2.5.1, Gambar 8)

### B2. "Mengapa kontroler di luar router?"

> Dua alasan. Teknis: komputasi deteksi tidak membebani forwarding. Arsitektural:
> control plane terpisah dari data plane sehingga keputusan bisa diaudit dan
> aktuator bisa diganti (PCC ↔ nftables). (2.5.1)

### B3. "Kenapa dua loop? Kenapa tidak satu saja?"

> Karena bebannya beda skala. Loop cepat hanya menjumlah dan membandingkan (6
> detik). Estimasi λ, L, H lebih mahal dan lebih lambat berubah, jadi dijalankan
> tiap 2 menit. Kalau digabung, estimasi mahal jalan tiap 6 detik tanpa manfaat.
> (2.5.6)

### B4. "q₀ diperbarui di loop lambat, ya?"

> **Tidak.** q₀ hanya diperbarui lewat kalibrasi berlabel. Loop lambat
> memperbarui λ, L, H, dan ambang. (2.5.6) — ini jebakan yang sering.

### B5. "Untuk apa nftables?"

> Pembanding netral-vendor: membuktikan mekanismenya bukan artefak RouterOS.
> Bukan jalur produksi. (1.5, 2.5.5)

### B6. "Apa bagian arsitektur yang baru?"

> Tidak ada yang benar-benar baru — ini konfigurasi lazim. Kebaruan ada pada
> **lapisan keputusan** di atasnya; dua loop adalah pilihan desain agar lapisan
> itu ringan.

---

# Bagian C — ERD / Data Flow (5 pertanyaan)

### C1. "Kenapa perlu basis data, bukan langsung diproses?"

> Karena CUSUM bergantung pada **urutan**: S↓(k) = max(0, S↓(k−1) + ℓ(y_k)).
> Tanpa deret waktu, statistik tidak bisa dilanjutkan, diaudit, atau direplay.
> (2.5.2)

### C2. "Apa bedanya ERD dan Data Flow di Gambar 9?"

> Gambar 9 memuat keduanya: sisi ERD = jenis record dan relasinya; sisi data
> flow = urutan pembentukannya dari probe sampai log keputusan. Kalau diminta
> dipisah formal, isinya sudah tercakup.

### C3. "Record apa saja yang disimpan?"

> Enam: empat dari kolektor (probe, connection_stock, mangle, interface), dua
> ditambahkan lapisan keputusan (statistik CUSUM dan log keputusan). (2.5.2,
> Tabel 4)

### C4. "Bagaimana Anda menghitung F?"

> Dari `bucket_map`/log keputusan: jumlah **perubahan pemetaan per jam**, bukan
> jumlah siklus. Pada replay F = transisi status per jam; pada fase aktif
> ditambah remap dari loop lambat, dilaporkan terpisah (koreksi S7 di 2.7.4).

### C5. "Apa kekurangan rancangan basis data Anda?"

> Tiga: (a) entitas keputusan dan parameter belum dipisah eksplisit sehingga
> kardinalitasnya bercampur; (b) parameter pembentuk ambang (λ, H, ν, C) belum
> punya kolom, padahal perlu untuk merekonstruksi keputusan; (c) jendela median
> 900 s untuk `bad` perlu diindeks agar replay reproducible. Ketiganya masuk
> tahap implementasi.

---

# Bagian D — Formulasi (7 pertanyaan)

### D1. "Kenapa LLR hanya dua nilai?"

> Karena q₁(y) = p₁·1{y=11} + (1−p₁)·q₀(y). Untuk semua pola non-11, faktor
> (1−p₁) membatalkan q₀ → ℓ = ln(0,75) = −0,288 untuk ketiganya. Hanya pola 11
> yang berbeda. (2.5.3)

### D2. "Hitung ℓ(11) untuk LEO."

> q₁(11) = 0,25 + 0,75(0,0006) = 0,25045. ℓ = ln(0,25045/0,0006) ≈ 6,03.
> Tabel 6 menulis 6,11 karena memakai q₀ tanpa pembulatan.

### D3. "Kenapa S↑ pakai minus?"

> ℓ positif = bukti degradasi. Bukti pemulihan adalah sampel normal yang ℓ-nya
> negatif; membalik tanda membuat S↑ tumbuh saat sampel baik muncul.

### D4. "Kenapa τ pemulihan 4–6× lebih lama?"

> Karena KL tidak simetris. Distribusi degradasi punya massa besar di pola 11,
> distribusi normal sangat terkonsentrasi di 00 → D↓ ≫ D↑. Dengan ambang sama,
> τ = (h/D)Δt otomatis jauh lebih besar untuk pemulihan. Ini "asimetri informasi
> bawaan" (1.2.7).

### D5. "Dari mana rumus h* Anda?"

> Dari meminimalkan biaya harapan per siklus: (C_salah × laju alarm palsu) +
> (C_tunda × tunda). Dengan ARL ≈ e^h dan τ ≈ h/D, turunan orde-pertama memberi
> h* ≈ ln(C_salah·D / (ν·Δt·C_tunda)). (2.5.4)

### D6. "Kalau C_tunda naik 10×, ambangnya jadi berapa?"

> Turun ln(10) ≈ 2,3 nat. Karena h* memuat logaritma rasio biaya, perubahan
> biaya besar hanya menggeser ambang sedikit — ini justru menunjukkan
> kestabilannya.

### D7. "Kenapa ambang pemulihan lebih tinggi?"

> Karena kesalahan pemulihan **menambat** koneksi sepanjang umur koneksi
> (λw·E[min(L,G)]), sedangkan kesalahan evakuasi hanya menahan kapasitas satu
> siklus. Asimetri waktu → asimetri biaya → asimetri ambang. (1.2.9, 2.5.4)

---

# Bagian E — Pertanyaan jebakan (5 pertanyaan)

### E1. "Kalau headroom besar, bukankah asimetri besar selalu lebih baik?"

> Tidak selalu. Asimetri besar berarti jalur lebih lama berstatus DIEVAKUASI →
> U naik. Pada sesi 25 Nov, menaikkan rasio 1→4 hanya menurunkan E 1,69→1,60 %
> tetapi menaikkan U 3,2→12,0 %. Jadi asimetri besar hanya rasional saat
> degradasi panjang. (2.5.4)

### E2. "Ambang adaptif Anda bisa 'mengejar' noise, bukan?"

> Bisa, kalau diperbarui cepat. Karena itu ambang hanya diperbarui di loop
> lambat (2 menit), bukan tiap siklus, dan q₀ hanya lewat kalibrasi berlabel.
> Deteksi tetap di loop cepat dengan statistik CUSUM yang punya memori.

### E3. "Ini kan cuma memindahkan biaya dari E ke U."

> Itu tepat, dan justru alasan ambang harus adaptif: β(H) mengecilkan asimetri
> saat H menipis sehingga U tidak membengkak. H1 mensyaratkan E turun **pada U
> setara**; H2 mensyaratkan **tanpa kenaikan U signifikan**. (1.4)

### E4. "Satu situs, bagaimana generalisasinya?"

> Saya tidak mengklaim generalisasi. Kontribusinya mekanisme + kelayakan pada
> satu situs (1.7). Replikasi ada pada rencana kerja (nftables, dan prosedur
> tercatat agar bisa diulang).

### E5. "Apa yang terjadi kalau semua jalur dievakuasi?"

> Peta aksi aturan 3: pertahankan bobot nominal, karena tidak ada alternatif yang
> lebih baik. Ini keputusan sadar — memaksa pemindahan justru merusak. (2.5.5)

---

# Bagian F — Latihan mandiri

1. Jawab A1–A4 dalam **satu tarikan napas** (total < 90 detik).
2. Jawab D5 lalu D2 **tanpa melihat rumus**, tulis di papan.
3. Minta teman memilih 3 pertanyaan acak dari E; jawab tanpa jeda.

## Rubrik penilaian diri

| Kriteria | 1 (lemah) | 3 (cukup) | 5 (kuat) |
|---|---|---|---|
| Ada kalimat tesis lebih dulu | langsung detail | kadang | selalu |
| Menunjuk lokasi subbab/halaman | tidak | kadang | selalu |
| Membedakan klaim vs adopsi | mencampur | sebagian | tegas |
| Mengakui batas | membela diri | jika ditanya | lebih dulu |
| Angka benar | salah | ragu | tepat + bisa dihitung ulang |

Target: rata-rata ≥ 4 sebelum seminar.
