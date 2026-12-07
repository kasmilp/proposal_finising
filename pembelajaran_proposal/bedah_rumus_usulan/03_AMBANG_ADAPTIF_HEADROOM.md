# 03. Bedah Rumus R6–R7 (INTI NOVELTY): Hukum Little, Headroom, & Ambang Adaptif

> **Sumber di proposal:** Subbab 1.2.9, 2.5.4 (*Penentuan Ambang Adaptif Berbasis Kondisi Operasional*), & 2.5.6 (*Loop Lambat*).  
> **Catatan Penting Sidang:** Jika penguji bertanya **"Mana rumus kebaruan (novelty) Anda?"**, jawabannya tepat di modul ini (**R6 dan R7**) — bukan rumus CUSUM klasik atau LLR yang bersifat adopsi.

---

## Gambaran Besar: Apa yang Sedang Dipecahkan?

Pada Modul 02 kita tahu CUSUM membutuhkan dua angka ambang: **$h_\downarrow$** (ambang evakuasi) dan **$h_\uparrow$** (ambang pemulihan).
- Literatur klasik menetapkan $h$ **hanya dari batas alarm palsu (ARL)** dan sering membuatnya **simetris** ($h_\uparrow = h_\downarrow$), atau menebak rasio tetap (misalnya $4\times$).
- Padahal di RT/RW Net Desa Waeura (studi pendahuluan 5 sesi):
  - saat gangguan panjang (13 Nov), asimetri besar ($4\times$) sangat efektif menekan paparan $E$ dari $1{,}53\%$ ke $0{,}18\%$;
  - saat gangguan singkat ~4 detik (25 Nov), asimetri tetap $8\times$ justru **menahan 21% kapasitas sehat** tanpa banyak menurunkan paparan.

**Solusi Usulan (K1 + K2):** Menurunkan $h_\downarrow^*$ dan $h_\uparrow^*$ **secara langsung** dari kondisi operasional yang diukur pada **loop lambat setiap 2 menit** melalui dua langkah: **R6** (menaksir umur koneksi $L$, headroom $H$, dan bobot kelangkaan $\beta(H)$) → **R7** (menghitung pasangan ambang adaptif).

---

## R6 — Hukum Little, Headroom $H(t)$, & Bobot Kelangkaan $\beta(H)$

### Rumus 6a — Estimasi Umur Koneksi (Hukum Little, Subbab 2.5.6)
$$L = \frac{K}{\lambda}$$

- **$K$**: jumlah **stok koneksi aktif** yang sedang terbuka di router (dibaca dari *connection tracking* per *connection mark*).
- **$\lambda$**: **laju kedatangan koneksi baru** per detik (dibaca dari penghitung aturan mangle `connection-state=new`).
- **$L$**: **rerata umur satu koneksi** (detik).

**Mengapa pakai Hukum Little?** Kita tidak perlu mencatat jam mulai dan jam selesai jutaan paket TCP satu per satu (berat di router!). Cukup baca $K$ dan $\lambda$ setiap 2 menit, lalu bagi $K / \lambda$.  
*Contoh data mentah router:* Jika pada jendela 2 menit terbaca stok aktif $K = 3.600$ koneksi dan laju koneksi baru $\lambda = 45$ koneksi/detik, maka:
$$L = \frac{3.600\text{ koneksi}}{45\text{ koneksi/detik}} = \mathbf{80\text{ detik}}$$

---

### Rumus 6b — Fraksi Kapasitas Cadangan / Headroom $H(t)$ (Subbab 2.5.4)
$$H(t) = \max\!\left(0,\; \frac{C_{\text{sehat}}(t) - B(t)}{C_{\text{sehat}}(t)}\right)$$

- **$C_{\text{sehat}}(t)$**: total kapasitas seluruh jalur WAN yang saat ini berstatus `SEHAT` (Mbps).  
  Pada RT/RW Net Desa Waeura (FO = 82 Mbps, Starlink A ≈ 100 Mbps, Starlink B ≈ 100 Mbps):
  - saat semua 3 jalur sehat: $C_{\text{sehat}} = 82 + 100 + 100 = \mathbf{282\text{ Mbps}}$;
  - saat 1 Starlink dievakuasi: $C_{\text{sehat}} = 82 + 100 = \mathbf{182\text{ Mbps}}$.
- **$B(t)$**: beban trafik total pelanggan yang sedang mengalir (Mbps), diukur dari delta *byte* antarmuka WAN.
- **$H(t)$**: **porsi kapasitas sehat yang masih kosong/cadangan** (bernilai antara $0$ sampai $1$). `max(0, ·)` menjaga agar $H(t)$ tidak pernah negatif jika beban sempat menyentuh kapasitas maksimum.

### Rumus 6c — Bobot Kelangkaan Kapasitas $\beta(H)$ (Subbab 2.5.4)
$$\beta(H) = \frac{\beta_0}{H + \varepsilon_H}$$

- **$\beta_0 > 0$**: faktor konversi satuan antara **kapasitas-detik** (Mbps·detik) dan **koneksi-detik** (satuan operasional, **bukan uang**).
- **$\varepsilon_H > 0$**: konstanta pengaman kecil (mis. $0{,}05$) agar penyebut tidak pernah nol ketika jaringan penuh ($H = 0$).
- **Cara kerja logis $\beta(H)$:**
  - Ketika kapasitas **longgar** ($H$ besar, mis. $0{,}70$) → penyebut besar → **$\beta(H)$ KECIL** → menahan kapasitas terasa **murah**.
  - Ketika kapasitas **sempit** ($H$ tipis, mis. $0{,}04$) → penyebut kecil → **$\beta(H)$ MELONJAK BESAR** → menahan kapasitas terasa **sangat mahal**!

---

## R7 — Penurunan Ambang Adaptif Berbasis Kondisi Operasional

### 1. Dari Mana Rumus Ini Berasal? (Turunan Orde-Pertama)

Kita ingin mencari ambang $h$ yang **meminimalkan total biaya harapan per siklus** (merujuk *economic design of control charts* — satuan **koneksi-detik** dan **kapasitas-detik**, bukan uang):
$$J(h) \approx \underbrace{C_{\text{salah}} \cdot \frac{1}{\mathrm{ARL}(h)}}_{\text{biaya alarm palsu}} \;+\; \underbrace{C_{\text{tunda}} \cdot \nu \cdot \Delta t \cdot \frac{h}{D}}_{\text{biaya penundaan}}$$

Substitusikan pendekatan klasik Lorden $\mathrm{ARL}(h) \approx e^h$ sehingga $\frac{1}{\mathrm{ARL}(h)} \approx e^{-h}$:
$$J(h) \approx C_{\text{salah}}\, e^{-h} + \frac{\nu\,\Delta t\, C_{\text{tunda}}}{D}\, h$$

Untuk mencari titik minimum, turunkan $J(h)$ terhadap $h$ lalu sama dengankan nol ($\frac{dJ}{dh} = 0$):
$$\frac{dJ}{dh} = -C_{\text{salah}}\, e^{-h^*} + \frac{\nu\,\Delta t\, C_{\text{tunda}}}{D} = 0$$
$$e^{h^*} = \frac{C_{\text{salah}} \cdot D}{\nu \cdot \Delta t \cdot C_{\text{tunda}}}$$

Ambil logaritma natural ($\ln$) pada kedua sisi, diperoleh **rumus umum ambang orde-pertama**:
$$h^* \approx \ln\!\left(\frac{C_{\text{salah}} \cdot D}{\nu \cdot \Delta t \cdot C_{\text{tunda}}}\right)$$

> **Cek Intuisi (Wajib Hafal Logikanya!):**
> - $C_{\text{salah}}$ naik $\implies h^*$ **naik** (kalau salah itu mahal, tuntut bukti lebih banyak sebelum bertindak).
> - $C_{\text{tunda}}$ naik $\implies h^*$ **turun** (kalau menunggu itu mahal, bertindaklah lebih cepat).
> - $\nu$ naik $\implies h^*$ **turun** (kalau gangguan sering terjadi, jangan terlalu kaku).
> - $D$ naik $\implies h^*$ **naik** (kalau bukti per sampel tajam, ambang boleh lebih tinggi pada laju alarm palsu yang sama).
> - **Sifat stabil logaritmik:** jika rasio biaya berubah **$10\times$**, ambang $h^*$ hanya bergeser sebesar $\ln(10) \approx \mathbf{2{,}3\text{ nat}}$ — tidak liar atau berosilasi!

---

### 2. Dua Arah, Dua Struktur Biaya (Mengapa $h_\uparrow^* \neq h_\downarrow^*$?)

Di sinilah **komitmen per-koneksi** masuk ke rumus! Bandingkan dua jenis kesalahan:

| Arah Keputusan | Apa itu $C_{\text{salah}}$ (Salah Bertindak)? | Apa itu $C_{\text{tunda}}$ (Terlambat Bertindak per Siklus)? |
|---|---|---|
| **Evakuasi** (`SEHAT → DIEVAKUASI`) | **Evakuasi palsu:** jalur sehat berkapasitas $c_i$ dibiarkan menganggur selama durasi evakuasi palsu $\tau_{\text{fp}}$ → biaya = $\beta(H)\, c_i\, \tau_{\text{fp}}$ | **Terlambat evakuasi 1 siklus ($\Delta t$):** sekitar $\lambda w_i \Delta t$ koneksi baru terlanjur masuk ke jalur buruk dan tertambat selama $\mathbb{E}[\min(L, G)]$ → biaya = $\lambda w_i \Delta t\,\mathbb{E}[\min(L, G)]$ |
| **Pemulihan** (`DIEVAKUASI → SEHAT`) | **Pulih prematur:** koneksi baru yang masuk selama jendela paparan $\tau_{\text{ev}}$ ($\lambda w_i \tau_{\text{ev}}$ koneksi) **tertambat** di jalur yang masih rusak selama $\mathbb{E}[\min(L, G)]$ → biaya = $\lambda w_i \tau_{\text{ev}}\,\mathbb{E}[\min(L, G)]$ | **Terlambat pulih 1 siklus ($\Delta t$):** kapasitas sehat $c_i$ ditahan 1 siklus lebih lama → biaya = $\beta(H)\, c_i\, \Delta t$ |

### 3. Pasangan Rumus Eksplisit Ambang Adaptif (Subbab 2.5.4 `proposal_baru.docx`)

Substitusikan tabel di atas ke $h^*$, diperoleh pasangan ambang eksplisit untuk setiap jalur $i$:

$$h_\downarrow^*(i) \approx \ln\!\left(\frac{\beta(H)\, c_i\, \tau_{\text{fp}}\, D_\downarrow}{\nu_\downarrow\, \Delta t^2\, \lambda\, w_i\, \mathbb{E}[\min(L, G)]}\right)$$

$$h_\uparrow^*(i) \approx \ln\!\left(\frac{\lambda\, w_i\, \tau_{\text{ev}}\, \mathbb{E}[\min(L, G)]\, D_\uparrow}{\nu_\uparrow\, \Delta t^2\, \beta(H)\, c_i}\right)$$

Lalu keduanya dijepit pada rentang operasional aman $[h_{\min}, h_{\max}]$ (misalnya $[6{,}0,\; 48{,}0]$).

> **PERHATIKAN LETAK $\beta(H)$ — INI KUNCI SELURUH TESIS:**
> - Pada $h_\downarrow^*(i)$ (evakuasi), $\beta(H)$ berada di **PEMBILANG** (atas).
> - Pada $h_\uparrow^*(i)$ (pemulihan), $\beta(H)$ berada di **PENYEBUT** (bawah).
>
> Akibatnya, ketika **headroom $H$ menipis** $\implies$ $\beta(H)$ **membesar** $\implies$ **$h_\downarrow^*$ naik** (lebih hati-hati membuang jalur) DAN **$h_\uparrow^*$ turun** (lebih cepat mengembalikan jalur sehat) $\implies$ **rasio asimetri $h_\uparrow^* / h_\downarrow^*$ mengecil otomatis!!**

---

## Simulasi Hitung Manual: 4 Kondisi Nyata RT/RW Net Desa Waeura

Kita pakai angka realistis Desa Waeura (`simulasi_hitung_rumus.py`, jalur **Starlink A**):
- $K = 3.600$ koneksi, $\lambda = 45$ koneksi/detik $\implies L = K/\lambda = \mathbf{80\text{ s}}$
- Sisa degradasi $G = 120\text{ s} \implies \mathbb{E}[\min(L, G)] = \mathbf{80\text{ s}}$
- Kapasitas Starlink A $c_i = 100\text{ Mbps}$, pangsa $w_i = 1/3$, $\Delta t = 6\text{ s}$ ($\Delta t^2 = 36$)
- Dari Tabel 6 Starlink A: $D_\downarrow = 0{,}71$, $D_\uparrow = 0{,}26$, $\tau_{\text{ev}} = 101\text{ s}$, $\tau_{\text{fp}} = 276\text{ s}$
- Laju episode $\nu_\downarrow = \nu_\uparrow = 1/1800\text{ s}^{-1}$ ($\approx 2$ episode/jam), $\beta_0 = 0{,}40$, $\varepsilon_H = 0{,}05$

### Contoh Hitung Langkah demi Langkah — Skenario 1 (Jam Normal: $B = 85\text{ Mbps}$)

1. **Hitung Headroom $H$:**
   $$H = \frac{282 - 85}{282} = \frac{197}{282} = \mathbf{0{,}699} \quad (\text{69,9\% kapasitas masih longgar!})$$
2. **Hitung Bobot Kelangkaan $\beta(H)$:**
   $$\beta(H) = \frac{0{,}40}{0{,}699 + 0{,}05} = \frac{0{,}40}{0{,}749} = \mathbf{0{,}534}$$
3. **Hitung $h_\downarrow^*$ (Evakuasi):**
   - Pembilang $= 0{,}534 \times 100 \times 276 \times 0{,}71 = \mathbf{10.464{,}3}$
   - Penyebut $= (1/1800) \times 36 \times 45 \times (1/3) \times 80 = 0{,}02 \times 1.200 = \mathbf{24{,}0}$
   - $h_\downarrow^* = \ln(10.464{,}3 / 24{,}0) = \ln(436{,}0) = \mathbf{6{,}08\text{ nat}}$
4. **Hitung $h_\uparrow^*$ (Pemulihan):**
   - Pembilang $= 45 \times (1/3) \times 101 \times 80 \times 0{,}26 = \mathbf{31.512{,}0}$
   - Penyebut $= (1/1800) \times 36 \times 0{,}534 \times 100 = 0{,}02 \times 53{,}4 = \mathbf{1{,}068}$
   - $h_\uparrow^* = \ln(31.512{,}0 / 1{,}068) = \ln(29.505) = \mathbf{10{,}29\text{ nat}}$
5. **Rasio Asimetri:** $h_\uparrow^* / h_\downarrow^* = 10{,}29 / 6{,}08 = \mathbf{1{,}69\times}$ (pemulihan jauh lebih ketat daripada evakuasi!).

### Perbandingan Lengkap 4 Skenario Operasional (Hasil Eksak `simulasi_hitung_rumus.py`)

| Skenario Operasional | $C_{\text{sehat}}$ | Beban $B(t)$ | Headroom $H(t)$ | $\beta(H)$ | $h_\downarrow^*$ | $h_\uparrow^*$ | Rasio $h_\uparrow^*/h_\downarrow^*$ | Arti Praktis |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **1. Jam Normal (Longgar)** | 282 Mbps | 85 Mbps | `0,699` | `0,534` | **6,08** | **10,29** | **1,69×** | Kapasitas longgar → evakuasi sigap, pulih sangat hati-hati |
| **2. Jam Ramai (Sedang)** | 282 Mbps | 150 Mbps | `0,468` | `0,772` | **6,45** | **9,92** | **1,54×** | Mulai lebih hemat kapasitas |
| **3. Jam Sibuk Puncak** | 282 Mbps | 174 Mbps | `0,383` | `0,924` | **6,63** | **9,74** | **1,47×** | Beban puncak riil Desa Waeura → asimetri menyusut |
| **4. Jam Sibuk + 1 SL Mati (Kritis)** | 182 Mbps | 174 Mbps | `0,044` | `4,257` | **8,15** | **8,22** | **1,01×** | Hampir jenuh! Asimetri otomatis menciut nyaris simetris agar kapasitas cepat kembali |

> **Keindahan Matematis untuk Ditunjukkan di Sidang:**  
> Dari Skenario 1 ke Skenario 4, $\beta(H)$ naik hampir **$8\times$** ($0{,}534 \to 4{,}257$). Karena fungsi logaritma, $h_\downarrow^*$ naik tepat $+\ln(7{,}97) = \mathbf{+2{,}07\text{ nat}}$ ($6{,}08 \to 8{,}15$) dan $h_\uparrow^*$ turun tepat $-\ln(7{,}97) = \mathbf{-2{,}07\text{ nat}}$ ($10{,}29 \to 8{,}22$). Pergeseran dua arah ini mulus, otomatis, dan tidak pernah liar!

---

## Catatan Kejujuran Ilmiah (Jebakan Penguji!)
1. **Apakah $q_0$ ikut diperbarui setiap 2 menit di loop lambat?**  
   **TIDAK!** Loop lambat hanya memperbarui $K, \lambda, L, H, \beta(H), h_\downarrow^*, h_\uparrow^*$. Distribusi normal $q_0$ **hanya** diperbarui melalui kalibrasi berlabel terpisah (Subbab 2.5.6), agar detektor tidak ikut "terbiasa" saat degradasi berlangsung lama.
2. **Apakah nilai $\beta_0$ sudah final?**  
   Pada tahap proposal, $\beta_0$ dan $\varepsilon_H$ adalah parameter kalibrasi yang nilainya ditetapkan pada tahap *Simulation Prototyping* (replay + uji ablasi terhadap rasio tetap $\times 2, \times 4, \times 8$).
