# 06. Bedah Lengkap Simulasi Slide 12 — Starlink A Terdegradasi (0 s hingga 342 s)

> **Rujukan:** Slide 12 (`presentasi_ppt/kasmil_papalia_proposal.pptx`), Subbab 2.5.3–2.5.6 & Tabel 5–6 (`proposal_baru.docx`), serta Modul `01`–`04` pada folder ini.  
> **Status data:** Parameter kalibrasi jalur Starlink A ($q_0(11) = 0{,}00674$, $D_\downarrow = 0{,}71$, $D_\uparrow = 0{,}26$, $\tau_{\text{fp}} \approx 276\text{ s}$, $\tau_{\text{ev}} \approx 101\text{ s}$) berasal dari **data empiris studi pendahuluan 19 sesi (~106 jam efektif)**, sedangkan deret ping `95/110 ms`, kapasitas `300 Mbps`, beban `90 Mbps`, $K = 3.600$, dan $\lambda = 30/\text{s}$ merupakan **contoh simulasi ilustratif** untuk menjelaskan mekanisme kerja dua loop secara utuh, bukan hasil uji lapangan produksi.

---

## 1. Gambaran Besar Skenario

Skenario ini melacak satu siklus hidup lengkap degradasi hingga pemulihan pada jalur **Starlink A (`SL-A`)**, sementara **Fiber Optic (`FO`)** dan **Starlink B (`SL-B`)** tetap dalam kondisi sehat:

```text
t = 0 s (NOMINAL 1:1:1)
   │  Loop Cepat (±6 s): pola 11, 11, 00, 11 → S↓ naik ke 10,61
   │  Loop Lambat (120 s): H = 70% → h↓ = 8,69 ; h↑ = 10,57
   ▼
t = 24 s (EVAKUASI 2:0:1)  — S↓ (10,61) ≥ h↓ (8,69)
   │  Reset S↓ = S↑ = 0; SRLG alihkan bucket 1 (SL-A) → FO; 2 bucket lain tetap
   │  Kapasitas sehat: 300 → 200 Mbps (beban tetap 90 Mbps) → H: 70% → 55%
   ▼
t = 120 s (PEMBARUAN LOOP LAMBAT & MULAI PULIH)
   │  H turun 70% → 55% → β(H) naik → h↑ turun (10,57 → 10,37*)
   │  SL-A mulai mencatat 37 siklus pola 00 berturut-turut (37 × 6 s = 222 s)
   ▼
t = 342 s (PULIH 1:1:1)  — S↑ (10,64) ≥ h↑
      Reset S↓ = S↑ = 0; bucket 1 dikembalikan ke SL-A
```

*\*Lihat Bagian 5 mengenai koreksi matematis penting dari angka `10,59` pada draf awal slide menjadi `10,37` agar konsisten 100% dengan Persamaan (7) dan (9) proposal.*

---

## 2. Bedah Panel Kiri — Loop Cepat ($\pm 6$ detik: Mengumpulkan Bukti)

### 2.1 Dari Ping Mentah ke Pola Biner `11` (Persamaan 1)

Aturan klasifikasi satu sampel ping ke target $g \in \{1\text{ (1.1.1.1)},\; 2\text{ (8.8.8.8)}\}$ pada siklus $k$:

$$b(k, g) = \mathbf{1}\{\text{hilang}_{k,g}\} \;\lor\; \mathbf{1}\!\left\{\text{RTT}_{k,g} - \text{med}_W(\text{RTT}_g) > 30\text{ ms}\right\}$$

* Pada contoh ini, median bergulir $W = 900\text{ s}$ kondisi normal Starlink A adalah **$45\text{ ms}$** (dekat dengan median riil Starlink A $\approx 45{,}5\text{ ms}$).
* Batas ambang RTT buruk:
  $$45\text{ ms} + 30\text{ ms} = \mathbf{75\text{ ms}}$$
* Hasil pengukuran pada siklus degradasi:
  * Target 1 (`1.1.1.1`): **$95\text{ ms} > 75\text{ ms}$** → $b(k,1) = 1$ (buruk)
  * Target 2 (`8.8.8.8`): **$110\text{ ms} > 75\text{ ms}$** → $b(k,2) = 1$ (buruk)
* Gabungan kedua bit membentuk pola pengamatan:
  $$y_k = \mathbf{11}$$

---

### 2.2 Asal Nilai $q_0(11) = 0{,}00674$ (Kalibrasi Empiris Tabel 5)

Nilai $q_0(11)$ tidak ditebak, melainkan dihitung dari **19 sesi rekaman studi pendahuluan** (`Kolektor_Baseline/merged/probe_merged.csv`, 13 Nov – 3 Des 2026, ~105,75 jam efektif pada `ether1-ISP-A`):

| Tahap Kalibrasi Starlink A | Jumlah Siklus |
|---|---:|
| Total siklus lengkap ($\Delta t = 6\text{ s}$) | 62.626 |
| Dibuang (siklus berat *loss* / RTT $> \text{med} + 100\text{ ms}$ beserta $\pm 30\text{ s}$ di sekitarnya) | 8.437 |
| **Sisa siklus bersih ($N_{\text{bersih}}$)** | **54.189** |
| Frekuensi pola `00` / `10` / `01` / `11` pada siklus bersih | 53.410 / 207 / 208 / **364** |

Dengan **penghalusan Laplace** ($+1$ pembilang, $+4$ penyebut untuk 4 kategori pola agar tidak ada probabilitas nol):

$$q_0(11) = \frac{n_{11} + 1}{N_{\text{bersih}} + 4} = \frac{364 + 1}{54.189 + 4} = \frac{365}{54.193} = \mathbf{0{,}006735 \approx 0{,}00674}$$

---

### 2.3 Perhitungan Nilai LLR `+3,6334` dan `−0,2877` (Persamaan 2–3)

Model degradasi menambahkan peluang $p_1 = 0{,}25$ bahwa kedua target buruk secara bersamaan (`11`):

$$q_1(y) = p_1\,\mathbf{1}\{y = 11\} + (1 - p_1)\,q_0(y)$$

Sehingga *Log-Likelihood Ratio* (LLR) satu siklus hanya memiliki **dua nilai**:

1. **Jika muncul pola `11` (kedua target buruk):**
   $$q_1(11) = 0{,}25 + (1 - 0{,}25) \times 0{,}00674 = 0{,}25 + 0{,}005055 = \mathbf{0{,}255055}$$
   $$\ell(11) = \ln\!\left(\frac{q_1(11)}{q_0(11)}\right) = \ln\!\left(\frac{0{,}255055}{0{,}00674}\right) = \ln(37{,}8420) = \mathbf{+3{,}6334\text{ nat}}$$
   *(Pola `11` sekitar $37{,}8\times$ lebih mungkin terjadi saat jalur terdegradasi dibanding saat normal, sehingga menyumbang bobot bukti besar.)*

2. **Jika muncul pola selain `11` (`00`, `10`, atau `01`):**
   $$\ell(\text{lain}) = \ln\!\left(\frac{(1 - p_1)\,q_0(y)}{q_0(y)}\right) = \ln(1 - p_1) = \ln(0{,}75) = \mathbf{-0{,}2877\text{ nat}}$$
   *(Nilai $q_0(y)$ saling meniadakan, sehingga bobot negatifnya seragam pada seluruh jalur.)*

---

### 2.4 Pelacakan Grafik CUSUM Degradasi $S^\downarrow$ (Persamaan 4)

Selama Starlink A berstatus `SEHAT`, statistik degradasi diperbarui tiap siklus $\Delta t = 6\text{ s}$ dengan lantai nol:

$$S_k^\downarrow = \max\!\left(0,\; S_{k-1}^\downarrow + \ell(y_k)\right)$$

| Waktu ($t$) | Siklus ($k$) | Pola ($y_k$) | LLR $\ell(y_k)$ | Perhitungan $S_k^\downarrow$ | Nilai Tampil | Keterangan |
|---:|---:|:---:|---:|---|---:|---|
| $0\text{ s}$ | 0 | — | — | $0{,}0000$ | **0,00** | Status awal `SEHAT` |
| $6\text{ s}$ | 1 | `11` | $+3{,}6334$ | $\max(0,\; 0 + 3{,}6334) = 3{,}6334$ | **3,63** | Belum melewati $h^\downarrow = 8{,}69$ |
| $12\text{ s}$ | 2 | `11` | $+3{,}6334$ | $\max(0,\; 3{,}6334 + 3{,}6334) = 7{,}2668$ | **7,27** | Belum melewati $h^\downarrow = 8{,}69$ |
| $18\text{ s}$ | 3 | `00` | $-0{,}2877$ | $\max(0,\; 7{,}2668 - 0{,}2877) = 6{,}9792$ | **6,98** | 1 siklus sehat **tidak** mereset memori |
| $24\text{ s}$ | 4 | `11` | $+3{,}6334$ | $\max(0,\; 6{,}9792 + 3{,}6334) = 10{,}6126$ | **10,61** | **$\ge 8{,}69$ → EVAKUASI!** |

> **Poin kuat untuk sidang:** Perhatikan $t = 18\text{ s}$. Jika memakai aturan *k-sampel berturut-turut* ($k = 3$), kemunculan satu pola `00` di siklus ke-3 akan langsung **mereset hitungan balik ke nol** sehingga evakuasi tertunda. Pada CUSUM, satu pola `00` hanya menurunkan $S^\downarrow$ dari `7,27` ke `6,98`, sehingga bukti degradasi sebelumnya tetap diingat.

---

## 3. Bedah Panel Kanan — Loop Lambat ($120$ detik: Hitung Ambang)

### 3.1 Parameter Operasional & Hukum Little

Data operasional yang dibaca dari router setiap 120 detik (contoh ilustratif):

* Kapasitas sehat agregat (3 WAN × 100 Mbps): $C_{\text{sehat}} = \mathbf{300\text{ Mbps}}$ (dengan kapasitas Starlink A $c_i = 100\text{ Mbps}$, porsi bobot nominal $w_i = 1/3$).
* Beban trafik total terukur: $B(t) = \mathbf{90\text{ Mbps}}$.
* Stok koneksi aktif (`/ip/firewall/connection`): $K = \mathbf{3.600\text{ koneksi}}$.
* Laju koneksi baru (penghitung mangle `connection-state=new`): $\lambda = \mathbf{30\text{ koneksi/detik}}$.

**1) Rerata umur koneksi $L$ (Hukum Little, Little 1961):**

$$L = \frac{K}{\lambda} = \frac{3.600}{30} = \mathbf{120\text{ s}}$$

**2) Estimasi lama paparan per koneksi (`72 s`, Subbab 2.5.4):**

Koneksi yang telanjur masuk ke jalur buruk akan terpapar hingga koneksinya berakhir ($L$) atau gangguan berakhir ($G$), mana yang lebih dulu terjadi. Proposal mendekatinya melalui:

$$\mathbb{E}[\min(L, G)] \approx \frac{L \cdot G}{L + G}$$

Dengan $L = 120\text{ s}$ dan estimasi durasi degradasi historis $G = \mathbf{180\text{ s}}$ (3 menit):

$$\mathbb{E}[\min(L, G)] \approx \frac{120 \times 180}{120 + 180} = \frac{21.600}{300} = \mathbf{72\text{ s}}$$

**3) Headroom kapasitas $H(t)$ (Persamaan 7):**

$$H(t) = \max\!\left(0,\; \frac{C_{\text{sehat}}(t) - B(t)}{C_{\text{sehat}}(t)}\right) = \frac{300 - 90}{300} = \frac{210}{300} = 0{,}70 = \mathbf{70\%}$$

Artinya **30%** kapasitas terpakai oleh beban dan **70%** masih berupa kapasitas cadangan (kondisi longgar).

---

### 3.2 Penurunan Nilai Ambang $h^\downarrow = 8{,}69$ dan $h^\uparrow = 10{,}57$ (Persamaan 7–9)

Rumus bobot kelangkaan kapasitas dan pasangan ambang adaptif (Persamaan 7, 8, dan 9):

$$\beta(H) = \frac{\beta_0}{H + \varepsilon_H}$$

$$h^{\downarrow *}(i) \approx \ln\!\left(\frac{\beta(H)\, c_i\, \tau_{\text{fp}}\, D^\downarrow}{\nu^\downarrow\, \Delta t^2\, \lambda\, w_i\, \mathbb{E}[\min(L, G)]}\right), \qquad h^{\uparrow *}(i) \approx \ln\!\left(\frac{\lambda\, w_i\, \tau_{\text{ev}}\, \mathbb{E}[\min(L, G)]\, D^\uparrow}{\nu^\uparrow\, \Delta t^2\, \beta(H)\, c_i}\right)$$

**Daftar masukan untuk Starlink A pada $H = 70\%$:**

| Parameter | Nilai | Sumber |
|---|---:|---|
| $c_i$ (kapasitas Starlink A) | $100\text{ Mbps}$ | Asumsi contoh ($300/3$) |
| $w_i$ (porsi nominal SL-A) | $1/3$ | Rasio nominal `1:1:1` |
| $\lambda$ (laju koneksi baru) | $30\text{ koneksi/s}$ | Panel Loop Lambat |
| $\mathbb{E}[\min(L, G)]$ | $72\text{ s}$ | $L = 120\text{ s},\; G = 180\text{ s}$ |
| $\Delta t$ (siklus loop cepat) | $6\text{ s}$ ($\Delta t^2 = 36$) | Konfigurasi kolektor |
| $D^\downarrow,\; D^\uparrow$ (divergensi KL) | $0{,}71\text{ dan } 0{,}26\text{ nat/siklus}$ | Tabel 6 proposal (Starlink A) |
| $\tau_{\text{fp}},\; \tau_{\text{ev}}$ | $276\text{ s dan } 101\text{ s}$ | Tabel 6 proposal (tunda acuan SL-A) |
| $\nu^\downarrow = \nu^\uparrow$ (laju episode) | $1{,}3097 \times 10^{-4}\text{/s}$ ($\approx 0{,}47$/jam) | Estimasi riwayat episode (~1 per 2,1 jam) |
| $\beta(0{,}70)$ (dengan $\beta_0 = 0{,}7722,\; \varepsilon_H = 0{,}05$) | $\dfrac{0{,}7722}{0{,}70 + 0{,}05} = \mathbf{1{,}0296}$ | Persamaan (7) |

**Substitusi ke Persamaan (8) — Ambang Evakuasi $h^\downarrow$:**
* Pembilang: $1{,}0296 \times 100 \times 276 \times 0{,}71 = \mathbf{20.176{,}04}$
* Penyebut: $(1{,}3097 \times 10^{-4}) \times 36 \times 30 \times \tfrac{1}{3} \times 72 = \mathbf{3{,}3948}$
* Hasil:
  $$h^\downarrow = \ln\!\left(\frac{20.176{,}04}{3{,}3948}\right) = \ln(5.943{,}31) = \mathbf{8{,}69}$$

**Substitusi ke Persamaan (9) — Ambang Pemulihan $h^\uparrow$:**
* Pembilang: $30 \times \tfrac{1}{3} \times 101 \times 72 \times 0{,}26 = \mathbf{18.907{,}20}$
* Penyebut: $(1{,}3097 \times 10^{-4}) \times 36 \times 1{,}0296 \times 100 = \mathbf{0{,}4854}$
* Hasil:
  $$h^\uparrow = \ln\!\left(\frac{18.907{,}20}{0{,}4854}\right) = \ln(38.947{,}84) = \mathbf{10{,}57}$$

> **Interpretasi fisis:** Karena kapasitas cadangan masih longgar ($H = 70\%$), bobot penalti kapasitas tertahan $\beta(H)$ relatif kecil, sehingga fungsi objektif secara otomatis menetapkan **$h^\uparrow (10{,}57) > h^\downarrow (8{,}69)$** (rasio asimetri $1{,}22\times$ — cepat mengevakuasi, lebih ketat sebelum memulihkan).

---

## 4. Bedah Bagian Tengah & Bawah — Keputusan, Aksi SRLG, & Pemulihan

### 4.1 Keputusan di $t = 24\text{ s}$ dan Perubahan Rasio PCC (`1:1:1` → `2:0:1`)

* **Kondisi pemicu:** $S^\downarrow = 10{,}61 \ge h^\downarrow = 8{,}69$ → status Starlink A berpindah dari **`SEHAT` → `DIEVAKUASI`**.
* **Reset ganda:** Kedua statistik $S^\downarrow$ dan $S^\uparrow$ segera direset ke **`0`** agar residu bukti sebelumnya tidak memicu osilasi.
* **Peta aksi sadar SRLG + kuantisasi minimal-remap (Persamaan 10, $N = 3$):**
  * Pemetaan awal (`0 s`): bucket `0` → `FO`, bucket `1` → `SL-A`, bucket `2` → `SL-B` (**`1 : 1 : 1`**).
  * Karena `SL-A` dan `SL-B` berbagi risiko satelit LEO (SRLG yang sama), porsi `SL-A` **dialihkan ke `FO`**, bukan ke `SL-B`.
  * Pemetaan baru (`24 s`): bucket `0` → `FO`, **bucket `1` → `FO`**, bucket `2` → `SL-B` (**`2 : 0 : 1`**).
  * Hanya **1 dari 3 aturan mangle** yang ditulis ulang melalui RouterOS API-SSL (`remap_count = 1`); 2 bucket lainnya tidak disentuh.
  * **Komitmen per-koneksi (tambatan NAT):** Perubahan hanya memengaruhi **koneksi baru**; koneksi aktif lama tetap pada gateway awalnya sehingga sesi pelanggan tidak putus.

---

### 4.2 Perubahan Headroom (`70% → 55%`) dan Pemulihan di $t = 342\text{ s}$

**1) Asal angka `H 70% → 55%`:**

Begitu Starlink A berstatus `DIEVAKUASI`, kapasitas jalur sehat yang tersisa hanyalah `FO` (100 Mbps) + `SL-B` (100 Mbps) = **$200\text{ Mbps}$**. Dengan beban tetap $B(t) = 90\text{ Mbps}$:

$$H_{\text{baru}} = \frac{200 - 90}{200} = \frac{110}{200} = 0{,}55 = \mathbf{55\%}$$

**2) Akumulasi CUSUM pemulihan $S^\uparrow$ (`37 pola 00 → 10,64`):**

Saat berstatus `DIEVAKUASI`, kontroler mengaktifkan statistik pemulihan:

$$S_k^\uparrow = \max\!\left(0,\; S_{k-1}^\uparrow - \ell(y_k)\right)$$

Setiap satu siklus sehat (`00`) memiliki $\ell(00) = -0{,}28768$, sehingga menyumbang kenaikan bukti pemulihan sebesar $-\ell(00) = \mathbf{+0{,}28768\text{ nat}}$:

* Setelah 36 siklus `00` berturut-turut: $36 \times 0{,}28768 = \mathbf{10{,}3566 \approx 10{,}36}$
* Setelah **37 siklus `00`** berturut-turut: $37 \times 0{,}28768 = \mathbf{10{,}6442 \approx 10{,}64}$

**3) Asal waktu pulih `t = 342 s`:**

* Durasi 37 siklus pengamatan = $37 \times 6\text{ s} = \mathbf{222\text{ detik}}$.
* Jika episode degradasi berlangsung selama 2 menit ($t = 0\text{ s}$ s.d. $t = 120\text{ s}$, bertepatan dengan pembaruan loop lambat pertama di $t = 120\text{ s}$) lalu Starlink A mulai membaik secara konsisten sejak $t = 120\text{ s}$, maka ambang pemulihan dilampaui pada:
  $$120\text{ s} + 222\text{ s} = \mathbf{342\text{ s}}$$
* Pada $t = 342\text{ s}$, status Starlink A kembali **`SEHAT`**, $S^\downarrow$ dan $S^\uparrow$ direset ke `0`, dan bucket `1` dikembalikan ke `SL-A` sehingga rasio PCC kembali menjadi **`1 : 1 : 1`**.

---

## 5. Catatan Koreksi Matematis Penting (`10,59` → `10,37`)

Pada kartu hijau kanan bawah (`342 s | PULIH`) di versi awal slide, tertulis:
> `H 70% → 55%; h↑ diperbarui 10,59.`

Angka **`10,59`** tersebut **berlawanan arah** dengan Persamaan (7) dan (9) di Subbab 2.5.4 `proposal_baru.docx`:

* Di proposal ditegaskan: *"Karena $\beta(H)$ berada pada pembilang $h^{\downarrow *}$ sekaligus penyebut $h^{\uparrow *}$, **penurunan headroom $H$ otomatis menaikkan $h^{\downarrow *}$ dan menurunkan $h^{\uparrow *}$** sehingga rasio asimetri mengecil ketika kapasitas cadangan menipis."*
* Ketika $H$ turun dari **$70\%$ → $55\%$** (dengan $\varepsilon_H = 0{,}05$):
  $$\beta(0{,}55) = \frac{0{,}7722}{0{,}55 + 0{,}05} = \mathbf{1{,}2870} \quad (\text{naik } 1{,}25\times \text{ dari } 1{,}0296,\; \ln 1{,}25 = +0{,}2231)$$
* Dampak pada kedua ambang:
  * **Tanpa pembaruan iteratif $\tau$:** $h^\downarrow$ naik $8{,}69 \to \mathbf{8{,}91}$ dan $h^\uparrow$ turun $10{,}57 \to \mathbf{10{,}35}$.
  * **Dengan pembaruan iteratif $\tau_{\text{fp}}, \tau_{\text{ev}}$ (sesuai Subbab 2.5.4 proposal):** $h^\downarrow$ naik $8{,}69 \to \mathbf{8{,}89}$ dan $h^\uparrow$ turun $10{,}57 \to \mathbf{10{,}37}$ (rasio asimetri menyempit otomatis dari $1{,}22\times$ menjadi $1{,}17\times$).
* **Keuntungan angka koreksi `10,37`:**
  * Pada siklus ke-36: $S^\uparrow = 10{,}36 < 10{,}37$ (belum pulih).
  * Pada siklus ke-37: $S^\uparrow = \mathbf{10{,}64 \ge 10{,}37}$ (pulih!).
  * Artinya, mengoreksi `10,59` menjadi **`10,37`** membuat **seluruh matematika 100% konsisten dengan Persamaan (7)–(9)** tanpa perlu mengubah angka `37 pola 00`, `S↑ = 10,64`, maupun `t = 342 s`.

---

## 6. Panduan Penjelasan Lisan & Antisipasi Pertanyaan Penguji

### 6.1 Narasi Singkat Saat Presentasi (±40 detik)
> *"Slide ini memperlihatkan contoh simulasi cara kerja dua loop secara paralel saat Starlink A terdegradasi. Pada **Loop Cepat** setiap 6 detik, dua target ping Starlink A melonjak 95 dan 110 ms melampaui batas 75 ms sehingga diklasifikasikan pola `11` dengan LLR `+3,6334` dari kalibrasi Tabel 5. Bukti degradasi $S^\downarrow$ terakumulasi bertahap: `3,63 → 7,27`, sedikit turun ke `6,98` saat terselip satu sampel sehat, lalu melonjak ke `10,61` pada detik ke-24. Secara paralel, **Loop Lambat** setiap 2 menit menghitung umur koneksi $L = 120\text{ s}$ dari Hukum Little, estimasi paparan $72\text{ s}$, dan headroom $70\%$, lalu menurunkan ambang aktif $h^\downarrow = 8{,}69$ dan $h^\uparrow = 10{,}57$. Pada detik ke-24, $S^\downarrow \ge h^\downarrow$ sehingga Starlink A dievakuasi dan bucket 1 dialihkan ke FO (bukan ke Starlink B karena SRLG), mengubah rasio menjadi `2:0:1` khusus untuk koneksi baru. Setelah headroom turun menjadi $55\%$, ambang pemulihan $h^\uparrow$ otomatis sedikit turun ke $10{,}37$, dan jalur baru pulih ke `1:1:1` di detik ke-342 setelah 37 siklus sehat berturut-turut."*

### 6.2 Empat Pertanyaan Jebakan Penguji & Jawabannya

1. **Penguji:** *"Kenapa di detik ke-18 muncul pola `00` tapi $S^\downarrow$ cuma turun sedikit dari `7,27` ke `6,98`, tidak kembali ke 0?"*  
   **Jawaban:** *"Justru itulah keunggulan CUSUM dibanding aturan $k$-sampel berturut-turut, Pak/Bu. Satu siklus baik hanya bernilai LLR `−0,2877`, sehingga bukti degradasi sebelumnya tidak langsung hilang terhapus oleh satu sampel sesaat yang kebetulan lolos."*
2. **Penguji:** *"Dari mana angka `72 s` sebagai estimasi paparan?"*  
   **Jawaban:** *"Dari pendekatan $\mathbb{E}[\min(L, G)] \approx \frac{L \cdot G}{L + G}$ pada Subbab 2.5.4. Dengan rerata umur koneksi $L = K/\lambda = 3.600/30 = 120\text{ s}$ dan estimasi durasi gangguan $G = 180\text{ s}$, diperoleh $(120 \times 180)/(120 + 180) = 72\text{ s}$."*
3. **Penguji:** *"Kenapa saat Starlink A dievakuasi headroom turun dari 70% ke 55%?"*  
   **Jawaban:** *"Karena penyebut $H(t)$ adalah kapasitas agregat jalur yang berstatus **SEHAT** ($C_{\text{sehat}}$). Saat SL-A dievakuasi, $C_{\text{sehat}}$ turun dari 300 Mbps (3 WAN) menjadi 200 Mbps (FO + SL-B), sedangkan beban tetap 90 Mbps, sehingga $(200 - 90)/200 = 55\%$."*
4. **Penguji:** *"Kenapa butuh 37 siklus (222 detik) untuk pulih, padahal evakuasi cuma butuh 4 siklus (24 detik)?"*  
   **Jawaban:** *"Karena dua lapis asimetri bekerja bersamaan: pertama, asimetri informasi bawaan LLR (satu pola `11` bernilai `+3,63`, sedangkan satu pola `00` hanya `+0,29` — selisih >12×); kedua, asimetri ambang ($h^\uparrow > h^\downarrow$) saat headroom masih longgar agar koneksi baru tidak buru-buru ditambatkan ke jalur yang belum benar-benar pulih."*

---

## 7. Cek Pemahaman

1. Mengapa pada $t = 24\text{ s}$ bucket `1` milik Starlink A dipindahkan ke `FO`, bukan ke `SL-B`?
2. Berapa perubahan nilai $S^\downarrow$ seandainya pada $t = 18\text{ s}$ muncul pola `10` (hanya satu target buruk), bukan `00`? *(Petunjuk: cek Persamaan 3 untuk $\ell(y \ne 11)$.)*
3. Apa yang terjadi pada $h^\downarrow$ dan $h^\uparrow$ jika beban trafik naik dari `90 Mbps` menjadi `170 Mbps` saat SL-A sedang dievakuasi ($C_{\text{sehat}} = 200\text{ Mbps}$)?
