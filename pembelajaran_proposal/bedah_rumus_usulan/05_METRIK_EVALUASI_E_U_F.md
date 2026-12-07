# 05. Bedah Rumus R9: Metrik Evaluasi Frontier ($E$, $U$, $F$) & Pembuktian Hipotesis

> **Sumber di proposal:** Subbab 1.4 (*Hipotesis*), Subbab 1.5 (*Tujuan*), & Subbab 2.7.1 (*Variabel Terikat dan Metrik Evaluasi*).  
> **Data rujukan:** `data_mentah_sampel.csv` (30 siklus riil) dan run kanonik 19,89 jam (`pembahasan_cusum_kolektor_baseline/05_METRIK_E_U_F.md`).

---

## Mengapa Harus Tiga Metrik Sekaligus ($E$, $U$, dan $F$)?

Bayangkan ada kebijakan "curang" yang mengevakuasi Starlink selamanya: paparan ke jalur buruk ($E$) pasti menjadi `0%`, **tetapi** kita membuang hampir seluruh kapasitas Starlink yang sehat ($U$ meledak!). Sebaliknya, kebijakan PCC statis memiliki kapasitas tertahan $U = 0\%$ dan perubahan $F = 0$, **tetapi** membiarkan trafik masuk ke jalur rusak ($E$ tinggi!).

Karena itu, sistem pembagian beban adaptif **wajib dinilai pada tiga sumbu bersamaan**:
1. **$E$ (Paparan beban ke jalur buruk)** — seberapa besar risiko yang masih lolos;
2. **$U$ (Kapasitas sehat yang tertahan)** — seberapa besar harga konservatisme yang dibayar;
3. **$F$ (Frekuensi rekonfigurasi per jam)** — seberapa stabil keputusan (tidak *flapping*).

---

## R9 — Definisi Operasional Seluruh Metrik Evaluasi

### 1. Paparan Beban ke Jalur Buruk ($E$)
$$E = \frac{\sum_{i} w_i \cdot \#\{\text{siklus pada jalur } i:\; \text{buruk} = 1 \;\land\; \text{status}_i = \text{SEHAT}\}}{\sum_{i} w_i \cdot n_i}$$

- **Arti:** proporsi beban trafik yang **tetap dikirim** ke jalur yang sebenarnya sedang buruk karena jalur tersebut masih berstatus `SEHAT`.
- **Target:** **SERENDAH mungkin** (mendekati $0$).
- **Notasi:** $w_i$ = bobot jalur $i$ (berdasarkan pangsa *byte* `rx+tx` WAN pada replay); $n_i$ = total siklus pengamatan jalur $i$.

### 2. Kapasitas Sehat yang Tertahan ($U$)
$$U = \frac{\sum_{i} w_i \cdot \#\{\text{siklus pada jalur } i:\; \text{buruk} = 0 \;\land\; \text{status}_i = \text{DIEVAKUASI}\}}{\sum_{i} w_i \cdot n_i}$$

- **Arti:** proporsi kapasitas jalur yang **sebenarnya sehat**, tetapi sengaja **ditahan/tidak dipakai** karena jalur masih berstatus `DIEVAKUASI` (misalnya saat menunggu bukti pemulihan CUSUM cukup kuat).
- **Target:** **TERKENDALI / RENDAH** — inilah "harga" dari kehati-hatian pemulihan.

### 3. Frekuensi Rekonfigurasi ($F$)
$$F = \frac{\text{jumlah perubahan pemetaan bucket (atau transisi status pada replay)}}{\text{durasi pengamatan (jam)}}$$

- **Arti:** rata-rata berapa kali peta rasio/status berubah setiap jam.
- **Target:** **RENDAH** agar jaringan stabil dan tidak memicu lonjakan penulisan API atau *flapping*.

### 4. Metrik Pendukung Deteksi: Episode, Tunda Deteksi, & Alarm Palsu
- **Episode degradasi operasional:** deretan siklus `buruk = 1` berturut-turut dengan panjang minimal `ep_min = 3` siklus ($\ge 18$ detik pada $\Delta t = 6\text{ s}$).
- **Tunda deteksi evakuasi:** rata-rata $(\text{indeks siklus transisi masuk DIEVAKUASI} - \text{indeks awal episode}) \times \Delta t$ untuk episode yang berhasil terdeteksi.
- **Alarm palsu:** transisi masuk `DIEVAKUASI` yang terjadi **di luar** episode degradasi mana pun.

---

## Contoh Hitung Manual 1 — Pada 30 Siklus Data Mentah Riil (`data_mentah_sampel.csv`)

Kita hitung langsung dari tabel 30 siklus riil di Modul 02 (`ether1-ISP-A`, $n = 30$ siklus, $w = 1$ karena satu jalur):
- Total siklus dengan `link_bad = 1` (pola `01` atau `11`): siklus `13, 14, 15, 16, 17, 18, 19, 22, 28, 29` $\implies$ **10 siklus buruk**, **20 siklus sehat**.

Sekarang hitung $E$, $U$, dan jumlah transisi untuk tiga kebijakan (cocok 100% dengan output `simulasi_hitung_rumus.py`):

1. **Kebijakan A (PCC Statis — selalu `SEHAT`):**
   - Siklus buruk saat `SEHAT` = semua 10 siklus buruk $\implies E_A = 10/30 = \mathbf{33{,}33\%}$
   - Siklus sehat saat `DIEVAKUASI` = $0 \implies U_A = 0/30 = \mathbf{0{,}00\%}$
   - Jumlah transisi = **0**

2. **Kebijakan B ($k$-sampel berturut, $k = 3$):**
   - Transisi `SEHAT → DIEVAKUASI` terjadi pada siklus `15`, lalu kembali `SEHAT` pada siklus `25` (**2 transisi**).
   - Siklus buruk saat `SEHAT`: siklus `13, 14` (sebelum evakuasi) + siklus `28, 29` (setelah pulih terlalu cepat!) = **4 siklus** $\implies E_B = 4/30 = \mathbf{13{,}33\%}$.
   - Siklus sehat saat `DIEVAKUASI`: siklus `20, 21, 23, 24` = **4 siklus** $\implies U_B = 4/30 = \mathbf{13{,}33\%}$.

3. **Kebijakan D (CUSUM Asimetris, $h_\downarrow = 12,\; h_\uparrow = 24$):**
   - Transisi `SEHAT → DIEVAKUASI` pada siklus `17` (**1 transisi**), lalu bertahan sabar hingga akhir jendela (tidak terjebak *spike* di siklus 28–29).
   - Siklus buruk saat `SEHAT`: siklus `13, 14, 15, 16` = **4 siklus** $\implies E_D = 4/30 = \mathbf{13{,}33\%}$.
   - Siklus sehat saat `DIEVAKUASI`: siklus `20, 21, 23, 24, 25, 26, 27, 30` = **8 siklus** $\implies U_D = 8/30 = \mathbf{26{,}67\%}$.

> **Pelajaran penting dari 30 siklus pendek ini:**  
> Pada jendela sangat pendek (3 menit) yang hanya punya 1 episode, $U_D$ tampak lebih besar dari $U_B$ karena $D$ belum sempat pulih. Itulah sebabnya evaluasi ilmiah dilakukan pada **rekaman panjang berjam-jam lintas 3 jalur** dan dibandingkan pada **kurva frontier $E$–$U$**!

---

## Contoh Hitung Manual 2 — Agregasi 3 Jalur pada Data Panjang (Run Kanonik 19,89 Jam)

Diambil dari `pembahasan_cusum_kolektor_baseline/05_METRIK_E_U_F.md` (35.165 siklus total, 3 jalur, bobot *byte* $w_1 = 0{,}3216$, $w_2 = 0{,}3004$, $w_3 = 0{,}3780$):

| Kebijakan | $E$ (Paparan) | $U$ (Tertahan) | $F$ (Transisi/jam) | Total Transisi | Tunda Deteksi |
|---|---:|---:|---:|---:|---:|
| **A — PCC Statis** | `1,709%` | `0,000%` | `0,00` | `0` | — |
| **B — $k$-sampel ($k=3$)** | `1,247%` | `0,238%` | **`2,11`** | `42` | `12,0 s` |
| **C — CUSUM Simetris** | `1,247%` | `0,690%` | `1,56` | `31` | `10,8 s` |
| **D — CUSUM Asimetris** | **`1,189%`** | `2,874%` | **`1,56`** | `31` | `10,8 s` |

### Cara Membaca Kurva Frontier $E$–$U$ untuk Membela Hipotesis H1 di Sidang
- Jangan pernah mengklaim *"D selalu lebih kecil di E dan U sekaligus"* — secara matematis menaikkan $h_\uparrow$ hampir selalu menaikkan $U$!
- Klaim yang benar dan tak terbantahkan (Hipotesis **H1**, Subbab 1.4):  
  > **"Pada tingkat kapasitas tertahan $U$ yang SETARA (atau diukur lewat luas area di bawah kurva frontier $E$–$U$), metode ambang adaptif menghasilkan paparan $E$ dan frekuensi rekonfigurasi $F$ yang lebih rendah dibandingkan $k$-sampel berturut (B) dan CUSUM simetris (C)."**
- Sedangkan Hipotesis **H2** menguji manfaat langsung ke pelanggan: dibandingkan PCC statis (A), sistem usulan (D) menurunkan paparan $E$ dan memperbaiki QoS klien (*delay, jitter, packet loss*) saat degradasi terjadi, diuji dengan **Shapiro–Wilk → uji-$t$ berpasangan / Wilcoxon** ($\alpha = 0{,}05$, selang kepercayaan $95\%$).
