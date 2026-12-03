# 03. ERD dan Data Flow

> **Subbab sumber:** 2.5.2 (hlm 19–20), Tabel 4 (hlm 20), Gambar 9 (ERD/Data Flow).
> Diperkuat oleh 2.5.6 langkah 1–5 (hlm 24–25) dan 2.7.4 (F, hlm 28).
> **Prasyarat:** `02_ARSITEKTUR_SISTEM.md`.
> **Tujuan:** dapat menjelaskan bahwa basis data di sini **bukan sekadar log
> monitoring**, melainkan bagian dari mekanisme keputusan — sekaligus dapat
> menunjukkan bagian rancangan yang masih longgar.

---

## 3.1 ERD vs Data Flow — bedanya apa

Dua hal ini sering tertukar di seminar.

| | **ERD** (Entity–Relationship Diagram) | **Data Flow Diagram** |
|---|---|---|
| Menjawab | **"Benda apa saja yang disimpan, dan bagaimana hubungannya?"** | **"Data bergerak dari mana ke mana, diubah oleh proses apa?"** |
| Fokus | Struktur (statis) | Aliran + proses (dinamis) |
| Simbol khas | entitas, atribut, relasi, kardinalitas | proses, aliran data, penyimpanan, entitas luar |
| Pertanyaan khas | "satu record probe milik satu jalur — relasinya 1:N?" | "LLR dihitung dari apa, dan hasilnya disimpan di mana?" |

**Fakta penting** [F, 2.5.2]: proposal menyebut **"Gambar 9. ERD/Data Flow"**
dalam satu judul. Artinya dokumen memperlakukan keduanya sebagai satu diagram
gabungan. Secara akademik ini dapat diterima untuk proposal terapan, **tetapi**
Anda harus siap ditanya: *"mana yang ERD, mana yang data flow?"*.

> **Jawaban aman** [I]: "Gambar 9 memetakan **jenis record beserta relasinya
> (sisi ERD)** dan **urutan pembentukannya dari probe sampai log keputusan
> (sisi data flow)**. Pemisahan formal menjadi dua diagram saya sediakan bila
> diminta, tetapi isi informasinya sudah tercakup."

---

## 3.2 Mengapa penelitian ini butuh penyimpanan deret waktu

Kalimat kunci proposal [F, 2.5.2]:

> "Kontroler menyimpan deret waktu sampel probe karena statistik CUSUM
> bergantung pada **urutan pengamatan**, bukan hanya nilai sesaat."

Ini bukan pilihan gaya, melainkan **syarat matematis**. Perhatikan:

```
CUSUM:  S↓(k) = max(0, S↓(k−1) + ℓ(y_k))
```

Statistik hari ini **bergantung pada statistik kemarin**. Kalau yang disimpan
hanya "kondisi terakhir" (mis. RTT rata-rata 5 menit), CUSUM tidak bisa dihitung
ulang, tidak bisa diaudit, dan tidak bisa direplay. Karena itu:

- **replay offline** (salah satu metode evaluasi) hanya mungkin bila deret waktu
  utuh tersimpan [F, 2.3.5, 2.6.4];
- **perbandingan berpasangan** antar-kebijakan (semua kebijakan menerima masukan
  identik) juga menuntut rekaman yang sama [F, 2.3.5].

**Untuk penguji:** "Basis data ini bukan untuk laporan monitoring. Ia adalah
**memori algoritma**. Tanpa urutan, CUSUM kehilangan makna."

---

## 3.3 Enam jenis record

[F, 2.5.2 + Tabel 4]

| # | Record | Isi pokok | Peran dalam algoritma |
|---|---|---|---|
| 1 | `probe` | timestamp, siklus_k, link_id, rtt_ms, success, **bad** | bahan mentah → pola `y_k` → LLR |
| 2 | `connection_stock` | total, by_mark, laju_baru (tiap **120 s**) | masukan loop lambat: λ, N, umur koneksi L |
| 3 | `mangle` | aturan/penghitung klasifikasi | membaca λ per kelompok & menulis pemetaan |
| 4 | `interface` | status/kapasitas antarmuka | headroom H, konteks kapasitas |
| 5 | **CUSUM** (record statistik) | S_down, S_up, h_down, h_up | keadaan internal algoritma |
| 6 | **decision log** | status, bucket_map, alasan transisi | audit + perhitungan F |

Perhatikan nomor 5 dan 6: keduanya **ditambahkan oleh lapisan keputusan**, bukan
oleh kolektor [F, 2.5.2: "lapisan keputusan menambahkan record statistik CUSUM
dan log keputusan"]. Ini bukti bahwa basis data melayani algoritma, bukan hanya
mengamati jaringan.

### Kolom inti Tabel 4 (8 baris) — apa maksudnya

| No | Kolom [F] | Fungsi |
|---|---|---|
| 1 | `timestamp, siklus_k` | identitas waktu + nomor urut (syarat CUSUM) |
| 2 | `link_id` | identitas jalur **beserta grup risiko bersama** → dasar SRLG |
| 3 | `rtt_ms, success, bad` | hasil ping per target; `bad` = gagal **atau** RTT > median bergulir + 30 ms |
| 4 | `pola_y, llr` | keluaran model observasi (2.5.3) |
| 5 | `S_down, S_up, h_down, h_up` | keadaan CUSUM + ambang yang **berlaku saat itu** (penting untuk audit) |
| 6 | `status` | SEHAT / DIEVAKUASI per jalur |
| 7 | `bucket_map` | pemetaan kelompok hash → jalur; dipakai menghitung F |
| 8 | `total, by_mark, laju_baru` | stok & laju koneksi; masukan loop lambat |

**Catatan halus yang layak disebut** [I]: kolom 5 menyimpan **ambang yang berlaku**,
bukan hanya ambang terkini. Ini memungkinkan menjawab "pada saat keputusan itu
diambil, ambangnya berapa?" — pertanyaan yang pasti muncul saat audit.

---

## 3.4 Hubungan data pengamatan → pola → LLR

```
probe (per target)              pola              LLR
─────────────────            ─────────        ──────────
target 1: bad=0  ─┐
                  ├─> y = (0,0) = "00" ──> ℓ(00)
target 2: bad=0  ─┘

target 1: bad=1  ─┐
                  ├─> y = (1,0) = "10" ──> ℓ(10)
target 2: bad=0  ─┘
```

Satu **siklus** menghasilkan **satu pola per jalur** (karena M = 2 target).
LLR dihitung dari rasio peluang pola di bawah degradasi (q₁) terhadap normal (q₀)
[F, 2.5.3]. Detail angkanya ada di `04` §A.

---

## 3.5 Bagaimana statistik CUSUM dan ambang disimpan

Tiga hal yang harus tersimpan agar keputusan dapat dipertanggungjawabkan:

1. **Keadaan** (S↓, S↑) setiap siklus — agar bisa dilanjutkan/direplay.
2. **Ambang yang berlaku** (h↓, h↑) setiap siklus — agar keputusan lama tidak
   dinilai dengan ambang baru.
3. **Parameter** yang membentuk ambang (λ, w, L, H, ν, C_salah, C_tunda) pada
   saat itu — agar ambang dapat **direkonstruksi**.

Poin 3 adalah yang paling sering terlewat dalam rancangan mahasiswa. Di Tabel 4,
parameter ini belum punya kolom eksplisit — **lihat §3.8 butir (b)**.

---

## 3.6 Bagaimana status jalur memengaruhi `bucket_map`

```
status jalur  ──>  peta aksi  ──>  bobot target  ──>  kuantisasi  ──>  bucket_map
(SEHAT/DIEVAKUASI)  (SRLG-aware)   (kontinu)          (N kelompok)     (tertulis)
```

[F, 2.5.5]: perubahan rasio **hanya** dihitung saat terjadi transisi status
(berbasis kejadian). Contoh N = 3, rasio nominal 1:1:1:

- Awal: setiap jalur punya 1 kelompok → FO=1, SL-A=1, SL-B=1.
- Starlink A dievakuasi → **hanya kelompok milik SL-A** dipindah ke FO →
  FO 2/3, SL-B 1/3.
- Dua kelompok lain **tidak berubah** → koneksi baru pada kelompok itu tidak
  terpengaruh; koneksi lama tetap karena tambatan NAT.

`bucket_map` adalah **hasil akhir yang ditulis**: ia menyimpan pemetaan
kelompok→jalur, sehingga F dapat dihitung sebagai jumlah perubahan pemetaan
per jam (bukan jumlah siklus) [F, 2.7.4].

---

## 3.7 Stok koneksi & laju koneksi baru untuk loop lambat

| Data | Rumus/Peran | Kalimat proposal |
|---|---|---|
| Stok koneksi N per connection mark | dasar estimasi jumlah koneksi aktif | "baca stok koneksi N per connection mark" [F, 2.5.6] |
| Laju koneksi baru λ | dari penghitung `connection-state=new` per kelompok | "laju koneksi baru λ dari penghitung aturan mangle" [F, 2.5.6] |
| Umur koneksi L | **hukum Little**: L = N / λ | "(Little, 1961)" [F, 2.5.6] |
| Headroom H | dari kapasitas antarmuka − beban terukur | "perbarui headroom" [F, 2.5.6] |

Keempatnya menjadi masukan fungsi objektif yang menghasilkan h↓ dan h↑ (lihat `04` §C).
Jadi: **stok koneksi bukan metrik laporan, melainkan variabel keputusan.**

---

## 3.8 Perjalanan satu data (contoh konkret)

Skenario: siklus ke-1000, jalur **Starlink A**, target 1 dan 2 keduanya gagal.

| Langkah | Kejadian | Nilai contoh | Tersimpan di |
|---|---|---|---|
| 1 | Probe WAN | `/ping` ke 1.1.1.1 → hilang; ke 8.8.8.8 → hilang | record `probe` |
| 2 | Record pengamatan | `bad=1`, `bad=1`, `siklus_k=1000`, `link_id=SL-A` | `probe` |
| 3 | Pola observasi | `y = (1,1) = "11"` | kolom `pola_y` |
| 4 | LLR | ℓ(11) = **6,11 nat** (LEO, Tabel 6) | kolom `llr` |
| 5 | CUSUM | S↓ ← max(0, S↓ + 6,11) | kolom `S_down` |
| 6 | Ambang | h↓ aktif = **24,5** (Tabel 6); S↓ belum lewat → tetap SEHAT | kolom `h_down` |
| 7 | Status jalur | masih SEHAT (belum transisi) | kolom `status` |
| 8 | Peta aksi | **tidak dihitung** (tidak ada transisi) | — |
| 9 | Bucket map | tidak berubah | kolom `bucket_map` |
| 10 | Aktuator | tidak ditulis | log keputusan: "no change" |

Bandingkan dengan siklus ketika S↓ akhirnya melewati h↓ (misal 4 sampel "11"
berturut: 4 × 6,11 = 24,44; siklus kelima 30,55 > 24,5):

| Langkah | Kejadian | Nilai |
|---|---|---|
| 6 | Ambang | S↓ = 30,55 > h↓ = 24,5 → **transisi** |
| 7 | Status | SL-A → **DIEVAKUASI** |
| 8 | Peta aksi | porsi SL-A dialihkan ke **FO** (bukan SL-B) |
| 9 | Bucket map | kelompok SL-A (1 dari 3) → FO; FO 2/3, SL-B 1/3 |
| 10 | Aktuator | tulis mangle untuk **kelompok itu saja**; log: 1 perubahan pemetaan |

Inilah mengapa F kecil: satu transisi = satu perubahan kelompok, bukan
"semua koneksi di-rehash".

---

## 3.9 Apakah basis data ini mendukung algoritma, atau hanya monitoring?

**Jawaban: mendukung algoritma** — dengan tiga bukti dari dokumen:

1. Menyimpan **urutan** (siklus_k), bukan hanya nilai terakhir — syarat CUSUM [F, 2.5.2].
2. Menyimpan **keadaan internal** (S_down, S_up, h_down, h_up) — tanpa ini, status
   tidak dapat dilanjutkan setelah restart [F, Tabel 4].
3. Menyimpan **masukan loop lambat** (total, by_mark, laju_baru) — yang langsung
   menjadi λ dan L dalam fungsi objektif [F, 2.5.2, 2.5.6].

Namun ada **dua kekurangan rancangan** yang jujur harus Anda akui (jangan
diperbaiki di tengah seminar; akui sebagai rencana penyempurnaan):

### (a) Tidak ada entitas eksplisit untuk *keputusan* dan *parameter*

Tabel 4 mendaftar **kolom**, bukan entitas/relasi. Padahal secara ERD, paling
sedikit ada empat entitas yang berbeda kardinalitasnya:

```
LINK (link_id, grup_risiko)
  │ 1:N
  ├── PROBE (siklus_k, target, rtt, bad)          ← banyak per siklus per jalur
  ├── CUSUM_STATE (siklus_k, S_down, S_up, h_down, h_up)   ← satu per siklus per jalur
  └── STATUS_EVENT (waktu, status_lama, status_baru, alasan) ← hanya saat transisi

DECISION (waktu, bucket_map, perubahan, kebijakan)  ← satu per perubahan pemetaan
PARAM (waktu, lambda, w, L, H, nu, C_salah, C_tunda) ← satu per pembaruan loop lambat
```

[I] Pemisahan ini penting karena **kardinalitasnya berbeda**: `PROBE` tumbuh
paling cepat (2 record per jalur per siklus), sedangkan `DECISION` tumbuh paling
lambat (hanya saat transisi). Menggabungkannya dalam satu tabel membuat tabel
didominasi data probe dan menyulitkan audit F.

### (b) Parameter pembentuk ambang belum punya tempat eksplisit

Agar keputusan dapat **direkonstruksi**, harus tersimpan nilai λ, w, L, H, ν,
C_salah, C_tunda **pada saat ambang dihitung**. Tanpa itu, pertanyaan "mengapa
h↓ saat itu 24,5?" hanya bisa dijawab dengan asumsi. Proposal menyebut ambang
diperbarui pada loop lambat [F, 2.5.4/2.5.6], tetapi Tabel 4 belum memuat kolom
parameter tersebut.

### (c) Definisi `bad` memakai median bergulir — perlu jendela eksplisit

`bad` = gagal **atau** RTT > median bergulir **900 detik** + 30 ms [F, 2.5.3].
Median bergulir adalah keadaan yang bergantung riwayat; agar `bad` dapat
direproduksi saat replay, jendela median harus tersimpan/diindeks secara eksplisit
(mis. `median_rtt_900s` per target per waktu). Tabel 4 belum memuatnya.

> **Cara menyampaikan ke penguji** [I]: "Tiga hal ini sudah saya identifikasi
> sebagai penyempurnaan skema; untuk proposal, rancangan kolom sudah cukup untuk
> menjalankan algoritma, dan ketiganya akan masuk ke implementasi basis data
> pada tahap Simulation Prototyping."

---

## Ringkasan inti

- ERD = struktur; Data Flow = aliran. Proposal menggabungkannya di Gambar 9.
- Deret waktu **wajib** karena CUSUM bergantung urutan, bukan nilai sesaat.
- Enam jenis record: 4 dari kolektor (probe, connection_stock, mangle, interface),
  2 dari lapisan keputusan (CUSUM state, decision log).
- `bucket_map` adalah jembatan status → aktuator, dan dasar penghitungan F.
- Basis data **mendukung algoritma**, tetapi entitas keputusan/parameter belum
  dipisah eksplisit — akui sebagai rencana penyempurnaan.

## Hubungan dengan penelitian Anda

Tanpa ERD seperti ini, H1/H2 tidak dapat diuji: E, U, F semuanya dihitung dari
rekaman. Lebih jauh, **replay offline** — metode yang membuat perbandingan
berpasangan adil [F, 2.3.5] — hanya mungkin karena deret waktu disimpan utuh.

---

## Cek pemahaman

1. Jelaskan beda ERD dan Data Flow dalam satu kalimat masing-masing.
2. Mengapa menyimpan "kondisi terakhir" saja tidak cukup untuk CUSUM?
3. Sebutkan dua record yang **ditambahkan** lapisan keputusan (bukan kolektor),
   dan mengapa keduanya diperlukan.
4. Anda diminta menghitung F. Data mana yang Anda pakai, dan mengapa bukan
   jumlah siklus?

<details>
<summary>Kunci ringkas</summary>

1. ERD: benda apa yang disimpan dan hubungannya. Data Flow: data bergerak
   dari mana ke mana dan diolah proses apa.
2. Karena S↓(k) = max(0, S↓(k−1) + ℓ(y_k)) — keputusan hari ini bergantung pada
   akumulasi kemarin. Tanpa urutan, statistik tidak dapat dihitung/direplay.
3. Record statistik CUSUM (S_down, S_up, h_down, h_up) dan log keputusan
   (status, bucket_map). Yang pertama menjaga kesinambungan algoritma; yang kedua
   menjadi dasar audit dan perhitungan F.
4. `bucket_map`/log keputusan — F didefinisikan sebagai **perubahan pemetaan
   per jam**, bukan jumlah siklus [F, 2.7.4]. Menghitung siklus akan menghasilkan
   angka yang tidak bermakna (siklus selalu bertambah).

</details>
