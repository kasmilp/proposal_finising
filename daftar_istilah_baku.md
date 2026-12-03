# Daftar Istilah Baku

Artefak rujukan: `proposal_baru.pre_selaras.bak.docx` — SHA-256: `c2d47718d21b2fcb274b1e88f377a161e77682a327089a5e2b816604bb5508b6`
Satu konsep satu istilah baku; lokasi dihitung otomatis dari isi dokumen (jumlah kemunculan + subbab terdekat).

| # | Istilah baku | Definisi ringkas | Kemunculan | Lokasi (subbab terdekat) |
|---|---|---|---|---|
| 1 | **Histeresis Asimetris Sekuensial dengan Ambang Adaptif Berbasis Kondisi Operasional** | Identitas metode penelitian: aturan keputusan pembagian beban per-koneksi yang menurunkan ambang evakuasi dan ambang pemulihan dari biaya keputusan salah, biaya penundaan, serta kapasitas cadangan (headroom), kemudian menerjemahkan status jalur menjadi rasio melalui peta aksi dengan perubahan pemetaan minimal. | 4 | 1.1 Latar Belakang; 1.3 Rumusan Masalah; 1.5 Tujuan Penelitian; 2.1 Jenis Penelitian |
| 2 | **Ambang adaptif berbasis kondisi operasional** | Pasangan ambang h↓ (evakuasi) dan h↑ (pemulihan) yang dihitung ulang dari fungsi objektif menurut kondisi operasional jalur, komitmen per-koneksi, dan headroom yang terukur; menggantikan penetapan ambang heuristik-statik. | 13 | 1.1 Latar Belakang; 1.2.10 Integrasi CUSUM Dua Arah dan Penentuan Ambang Adaptif Berbasis Kondisi Operasional; 1.3 Rumusan Masalah; 1.4 Hipotesis Penelitian |
| 3 | **CUSUM dua arah** | Statistik kumulatif dua arah berbasis laju log-likelihood rasio (LLR) dengan batas bawah nol; satu arah mendeteksi degradasi dan arah lain mendeteksi pemulihan pada setiap jalur. | 14 | 1.1 Latar Belakang; 1.2.7 Cumulative Sum (CUSUM) Dua Arah; 1.2.10 Integrasi CUSUM Dua Arah dan Penentuan Ambang Adaptif Berbasis Kondisi Operasional; 1.5 Tujuan Penelitian |
| 4 | **histeresis asimetris** | Aturan dengan dua ambang berbeda untuk aktivasi dan deaktivasi sehingga keputusan tidak berfluktuasi (meniadakan osilasi) pada jalur yang berubah-ubah. | 6 | 1.1 Latar Belakang; 1.2.8 Histeresis Asimetris; 1.3 Rumusan Masalah; 1.5 Tujuan Penelitian |
| 5 | **komitmen per-koneksi** | Sifat keputusan rasio yang berlaku pada koneksi baru sepanjang umur koneksinya: keterlambatan satu siklus mengirim sekitar λwΔt koneksi baru ke jalur yang buruk. | 10 | 1.1 Latar Belakang; 1.2.8 Histeresis Asimetris; 1.2.9 Komitmen Per-Koneksi dalam Keputusan Pembagian Beban; 1.2.10 Integrasi CUSUM Dua Arah dan Penentuan Ambang Adaptif Berbasis Kondisi Operasional |
| 6 | **headroom** | Kapasitas jalur sehat yang belum terpakai (kapasitas cadangan); besarnya menentukan seberapa besar asimetri ambang yang layak dipakai — asimetri optimum mengecil ketika headroom menipis. Diglossing pada pemakaian pertama. | 14 | 1.1 Latar Belakang; 1.2.9 Komitmen Per-Koneksi dalam Keputusan Pembagian Beban; 1.2.10 Integrasi CUSUM Dua Arah dan Penentuan Ambang Adaptif Berbasis Kondisi Operasional; 1.5 Tujuan Penelitian |
| 7 | **peta aksi** | Pemetaan status jalur menjadi rasio pembagian yang dikuantisasi menjadi langkah hash sehingga perubahan pemetaan PCC minimal. | 11 | 1.1 Latar Belakang; 1.2.10 Integrasi CUSUM Dua Arah dan Penentuan Ambang Adaptif Berbasis Kondisi Operasional; 1.5 Tujuan Penelitian; 2.3.1 Analysis (Analisis Kebutuhan) |
| 8 | **kuantisasi hash** | Pembulatan rasio menjadi langkah integer (kuantisasi) agar perubahan pemetaan memicu sedikit koneksi ulang. | 12 | 1.1 Latar Belakang; 1.2.4 Per Connection Classifier (PCC); 1.2.10 Integrasi CUSUM Dua Arah dan Penentuan Ambang Adaptif Berbasis Kondisi Operasional; 1.5 Tujuan Penelitian |
| 9 | **SRLG (Shared Risk Link Group)** | Kelompok jalur yang berbagi satu risiko degradasi bersama — misalnya kedua terminal Starlink pada cuaca dan konstelasi yang sama. | 1 | 1.2.2 Karakteristik ISP Fiber Optic (FO) dan VSAT/LEO (Starlink) |
| 10 | **PCC (Per Connection Classifier)** | Mekanisme klasifikasi per koneksi pada RouterOS MikroTik yang membagi koneksi ke jalur menurut rasio terpilih; dipakai sebagai aktuator netral-vendor. | 4 | 1.1 Latar Belakang; 1.2.4 Per Connection Classifier (PCC); 2.7.5 Analisis Stratifikasi Berdasarkan Kondisi Lingkungan |
| 11 | **NDLC (Network Development Life Cycle)** | Kerangka tahapan penelitian: Analysis, Design, Simulation Prototyping, Implementation, Monitoring, Management. | 2 | 2.1 Jenis Penelitian; 2.3 Tahapan Penelitian |
| 12 | **Simulation Prototyping** | Tahapan pengujian sebelum jaringan produksi: replay offline atas rekaman probe dan mode bayangan pada jalur produksi. | 7 | 2.1 Jenis Penelitian; 2.2 Waktu dan Lokasi Penelitian; 2.3.3 Simulation Prototyping (Pembuatan Prototipe); 2.5.3 Perancangan Model Observasi dan Uji CUSUM Dua Arah |
| 13 | **biaya keputusan** | Istilah matematis yang dipertahankan hanya pada konteks turunan model: biaya keputusan salah dan biaya penundaan pada fungsi objektif serta derivasi H1 — bukan nama identitas metode. Di luar 2.5.4, prosa memakai **konsekuensi keputusan per-koneksi**. Satuan: koneksi-detik dan kapasitas-detik (bukan uang); ambang hanya bergantung pada rasionya. | 8 | 1.1 Latar Belakang; 1.4 Hipotesis Penelitian; 2.5.4 Penentuan Ambang Adaptif Berbasis Kondisi Operasional |
| 14 | **alarm palsu dan tunda deteksi** | Dua jenis kesalahan prosedur deteksi perubahan sekuensial yang saling berhadapan; keduanya diturunkan menjadi batas alarm palsu (ARL) dan tunda deteksi pada ambang optimum. | 12 | 1.1 Latar Belakang; 1.2.6 Deteksi Perubahan Sekuensial (Quickest Change Detection); 1.2.7 Cumulative Sum (CUSUM) Dua Arah; 2.5.3 Perancangan Model Observasi dan Uji CUSUM Dua Arah |

## Varian yang dihapus/diseragamkan

| Varian (tidak dipakai) | Pengganti baku |
|---|---|
| sadar-biaya / ambang sadar-biaya / histeresis asimetris sadar-biaya | ambang adaptif / histeresis asimetris sekuensial |
| alokasi yang sadar-kondisi | menyesuaikan alokasi dengan kondisi jalur |
| literatur mutakhir | literatur terbaru |
| algoritma ALQI (label gambar) | lapisan keputusan |
| Prototiping (label gambar) | Simulation Prototyping |
| Readroom (label gambar) | Headroom |
| biaya keputusan sebagai identitas metode | dipertahankan hanya pada fungsi objektif/derivasi H1 |
| biaya keputusan / biaya komitmen (di prosa luar 2.5.4) | konsekuensi keputusan per-koneksi |
| model biaya (di luar 2.5.4) | model konsekuensi keputusan |

## Istilah teknis yang dipertahankan apa adanya

`CUSUM dua arah`, `histeresis asimetris`, `komitmen per-koneksi`, `headroom`, `peta aksi`, `SRLG`, `kuantisasi hash`, `PCC MikroTik`, `nftables`, `failover berbasis probe`, `mode bayangan`, `replay offline`, `NDLC`.

## Catatan penggunaan `biaya`

Kata `biaya` hanya muncul pada konteks matematis/teoretis: definisi biaya per-arah pada fungsi objektif (2.5.4), derivasi H1, kritik celah literatur prior-art, dan definisi biaya komitmen per-koneksi — bukan sebagai nama identitas metode.

**Aturan tiga tingkat (berlaku pada naskah `proposal_baru.docx`):**

1. **2.5.4 — pertahankan `biaya`.** Definisi simbol (`biaya satu keputusan salah`, `biaya setiap siklus penundaan`), dua definisi per arah, dan rumus tetap memakai kata `biaya` karena menjadi jangkar ke *economic design of control charts*. Paragraf satuan menyertainya: biaya dinyatakan dalam **koneksi-detik** dan **kapasitas-detik**, bukan uang; ambang hanya bergantung pada **rasio**.
2. **Prosa di luar 2.5.4 — ganti.** `biaya keputusan`, `biaya komitmen`, `model biaya`, `struktur biaya`, `estimasi biaya` → `konsekuensi keputusan per-koneksi`, `model konsekuensi keputusan`, `struktur konsekuensi`, `estimasi parameter keputusan`.
3. **Dikecualikan (dipertahankan apa adanya):** `hemat biaya`, `rasio biaya-manfaat`, `biaya (cost) setara` (ECMP), `biaya perangkat`, dan `biaya pensinyalan` pada sitasi tabel prior-art.