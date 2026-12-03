# 07. Latihan Bertahap dan Kunci

> **Cara pakai:** kerjakan satu tahap, tutup kunci, baru buka. Jangan mengerjakan
> Tahap 3 sebelum lulus Tahap 2.
> **Penilaian:** rubrik di akhir berkas.

---

## Tahap 1 — Gap (tanpa hitungan)

**1.1** Kelompokkan masalah penelitian ke tiga lapis (gejala → teknis → ilmiah),
masing-masing satu kalimat.

**1.2** Dari delapan celah G1–G8 (Lampiran 1), pilih **tiga** yang paling
menentukan dan jelaskan mengapa ketiganya bertemu di satu titik.

**1.3** Tulis ulang dalam ≤ 25 kata: "Apa yang membuat ambang penelitian ini
berbeda dari ambang adaptif biasa?"

**1.4** Tentukan untuk masing-masing hal berikut: **klaim**, **adopsi**, atau
**enabling**.
(a) CUSUM dua arah · (b) h↓/h↑ dari biaya · (c) dua loop · (d) nftables ·
(e) peta aksi SRLG

---

## Tahap 2 — Arsitektur & Data

**2.1** Gambar kotak: 3 WAN, 1 router, 1 kontroler, 1 switch. Tandai arah panah
untuk (a) perintah ping, (b) hasil probe, (c) penulisan pemetaan.

**2.2** Untuk setiap komponen, isi tabel 5 kolom: fungsi / data masuk / proses /
keluaran / hubungan.

**2.3** Jelaskan mengapa q₀ tidak boleh diperbarui di loop lambat, dan apa
konsekuensinya bila dilanggar.

**2.4** Urutkan record berikut berdasarkan **laju pertumbuhannya** (tercepat →
terlambat), lalu jelaskan mengapa pemisahan entitas penting:
`probe`, `cusum_state`, `decision_log`, `param`.

---

## Tahap 3 — Formulasi (hitung sendiri)

**3.1** Dengan q₀(11) = 0,0006 dan p₁ = 0,25 (LEO), hitung:
(a) q₁(11) · (b) ℓ(11) · (c) ℓ(10) · (d) selisih ℓ(11) − ℓ(10)

**3.2** Dengan h = 24,5, D↓ = 1,31, D↑ = 0,28, Δt = 2,3 s, hitung τ evakuasi dan
τ pemulihan. Berapa rasionya?

**3.3** Ambang h* = ln(C_salah·D/(ν·Δt·C_tunda)). Bila C_salah naik 100×,
berapa pergeseran h* (dalam nat)? Naik atau turun?

**3.4** N = 3, rasio nominal 1:1:1. Starlink B dievakuasi. Tulis `bucket_map`
baru dan hitung **jumlah kelompok yang berubah**.

**3.5** Beri satu contoh di mana CUSUM **gagal** mendeteksi degradasi nyata, dan
jelaskan penyebabnya berdasarkan rumus.

---

## Tahap 4 — Sintesis (paling sulit)

**4.1** Jelaskan hubungan sebab-akibat lengkap:
`komitmen per-koneksi → asimetri ambang → status jalur → rasio → E/U/F`

**4.2** Andaikan β(H) tidak ada (asimetri konstan). Prediksi apa yang terjadi
pada U ketika jaringan sibuk, dan jelaskan dengan rumus.

**4.3** Rancang **satu** pembanding tambahan yang bisa mengisolasi efek
"adaptif" dari "asimetris". Sebutkan konfigurasinya dan hipotesis nolnya.

**4.4** Tulis kalimat klaim novelty versi Anda (≤ 40 kata), lalu tandai bagian
mana yang **tidak** didukung bukti saat ini.

---

# KUNCI

## Tahap 1

**1.1**
- Gejala: rasio PCC statis + failover reaktif → paparan (6,62 %) dan flapping
  (55/jam pada k-sampel) di lokasi penelitian.
- Teknis: ambang ditetapkan **heuristik** dan **simetris**; tidak menimbang
  kekuatan bukti tiap sampel.
- Ilmiah: pada keputusan per-koneksi, biaya kesalahan evakuasi ≠ biaya kesalahan
  pemulihan (satu siklus vs sepanjang umur koneksi), sehingga asimetri punya
  nilai optimal yang bergeser menurut kondisi.

**1.2** **G2** (ambang dari ARL, bukan biaya), **G3** (asimetri konstanta),
**G7** (model biaya tanpa umur koneksi). Ketiganya bertemu di satu variabel:
**sumber besaran asimetri**.

**1.3** Contoh (25 kata): "Ambangnya bukan diatur manual, melainkan diturunkan
dari biaya keputusan per-koneksi dan headroom, sehingga besar asimetrinya
mengikuti kondisi." (Boleh divariasikan; yang dinilai: ada **patokan**.)

**1.4** (a) adopsi · (b) **klaim** · (c) enabling · (d) enabling/pembanding ·
(e) adopsi + modifikasi (dipakai di peta aksi)

## Tahap 2

**2.1** Panah: kontroler → router (perintah ping); router → kontroler (hasil
probe & stok koneksi); kontroler → router (tulis mangle). Perhatikan: **tidak
ada** panah kontroler → jalur WAN; trafik pelanggan tidak melewati kontroler.

**2.2** (ringkas)
| Komponen | Fungsi | Masuk | Proses | Keluaran |
|---|---|---|---|---|
| Probe | bukti kondisi | target, antarmuka | 1 ping/target/WAN/siklus | bit `bad` |
| Router | aktuator | perintah, aturan | klasifikasi koneksi | statistik, ping |
| Kontroler | keputusan | probe, stok, param | LLR→CUSUM→ambang→peta aksi | status, bucket_map |
| Loop cepat | deteksi | LLR | perbarui S↓/S↑ | transisi |
| Loop lambat | estimasi | stok, laju | λ, L, H | h↓, h↑ |
| nftables | pembanding | aturan setara | numgen/jhash | metrik pembanding |

**2.3** q₀ adalah **acuan normal**. Kalau diperbarui otomatis dari data terbaru,
degradasi berkepanjangan akan "dianggap normal" (drift acuan) → LLR mengecil →
deteksi melemah. Karena itu q₀ hanya dari **kalibrasi berlabel** [F, 2.5.6].

**2.4** Tercepat → terlambat: `probe` (2/jalur/siklus) > `cusum_state`
(1/jalur/siklus) > `param` (1/2 menit) > `decision_log` (hanya saat transisi).
Pemisahan penting karena kardinalitas berbeda; menggabungkannya membuat tabel
didominasi probe dan audit F jadi sulit.

## Tahap 3

**3.1**
(a) q₁(11) = 0,25 + 0,75(0,0006) = **0,25045**
(b) ℓ(11) = ln(0,25045/0,0006) = ln(417,4) ≈ **6,03**
(c) ℓ(10) = ln(0,75) ≈ **−0,288**
(d) 6,03 − (−0,288) = **6,32 nat**

**3.2**
τ↓ = (24,5/1,31)·2,3 ≈ **43,0 s**
τ↑ = (24,5/0,28)·2,3 ≈ **201,3 s** (Tabel 6 menulis ≈197 s; selisih pembulatan D↑)
Rasio ≈ **4,7×**

**3.3** h* naik sebesar ln(100) = **4,61 nat**. (C_salah di pembilang → naik.)

**3.4** `bucket_map`: kelompok milik SL-B → FO. Hasil FO = 2/3, SL-A = 1/3,
SL-B = 0. **Jumlah kelompok berubah = 1.**

**3.5** Contoh: degradasi **singkat** (mis. 3 siklus = 18 detik). Dengan
ℓ(11) = 6,11 dan h↓ = 24,5, perlu ≥ 5 sampel "11" berturut (4×6,11 = 24,44 <
24,5). Episode 3 siklus tidak pernah mencapai ambang → lolos. Ini bukan bug,
melainkan konsekuensi ambang besar; di data nyata terlihat sebagai
"episode terdeteksi 1/19" [studi_kasus]. Penyelesaiannya bukan menurunkan ambang
(→ flapping), melainkan menilai apakah episode sependek itu layak dievakuasi.

## Tahap 4

**4.1**
Komitmen per-koneksi → kesalahan pemulihan berbiaya sepanjang umur koneksi
(λw·E[min(L,G)]) sedangkan kesalahan evakuasi hanya menahan kapasitas satu
siklus → **biaya asimetris** → h↑ > h↓ → jalur lebih lama DIEVAKUASI → rasio
bergeser ke FO → **E turun** (koneksi tidak dikirim ke jalur buruk) tetapi
**U naik** (kapasitas tertahan) dan **F turun** (transisi lebih jarang).

**4.2** Tanpa β(H), h↑/h↓ tetap besar meski kapasitas langka → jalur terus
ditahan DIEVAKUASI → U membengkak. Terukur: sesi 25 Nov, rasio 1→4 menaikkan U
3,2 % → 12,0 % dengan E nyaris tak berubah (1,69 → 1,60 %) [F, 2.5.4]. Secara
rumus: C_tunda pemulihan (kapasitas tertahan) naik → h↑ seharusnya **turun**,
tetapi tanpa β(H) ia tidak turun.

**4.3** Pembanding tambahan: **CUSUM asimetris dengan rasio tetap** (mis.
h↑ = 4·h↓, tanpa pembaruan dari H) — yaitu kebijakan "D-tetap". H0: tidak ada
perbedaan E, U, F antara D-adaptif dan D-tetap. Kalau H0 ditolak pada kondisi
H berbeda, efek "adaptif" terbukti terpisah dari efek "asimetris".
*(Catatan: pada data studi kasus, kebijakan D memang berasimetri tetap 4× —
lihat `studi_kasus/01_METRIK_TERUKUR.md`; karena itu ablasi ini penting.)*

**4.4** Contoh: "Saya menurunkan besar asimetri ambang histeresis dari biaya
keputusan per-koneksi dan headroom, lalu menerjemahkannya ke rasio hash
sadar-SRLG dengan perubahan pemetaan minimal." Bagian yang **belum** didukung:
"sadar-SRLG" belum diuji pada skenario yang benar-benar mengaktifkan SRLG,
dan sifat "dari headroom" belum diuji terpisah (belum ada ablasi).

---

# Rubrik penilaian diri

| Aspek | Bobot | 1 | 3 | 5 |
|---|---|---|---|---|
| Ketepatan konsep | 30 % | ada miskonsepsi | sebagian tepat | tepat & bernuansa |
| Ketepatan angka | 25 % | salah hitung | benar tapi ragu | benar & bisa diulang |
| Kejelasan bahasa | 20 % | berbelit | cukup | ringkas & terstruktur |
| Kesadaran batas klaim | 15 % | mengklaim berlebih | tahu sebagian | mengakui lebih dulu |
| Rujukan ke dokumen | 10 % | tanpa rujukan | kadang | selalu (subbab/hlm) |

**Lulus** bila total ≥ 4,0 dan **tidak ada** nilai 1 pada "kesadaran batas klaim".
