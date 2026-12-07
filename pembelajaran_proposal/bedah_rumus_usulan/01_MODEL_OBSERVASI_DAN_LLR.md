# 01. Bedah Rumus R1–R3: Model Observasi, Pola 2-Bit, & LLR

> **Sumber di proposal:** Subbab 2.5.3 (*Perancangan Model Observasi dan Uji CUSUM Dua Arah*), Tabel 5 & Tabel 6 `proposal_baru.docx`.  
> **Data mentah rujukan:** `data_mentah_sampel.csv` (rekaman riil `ether1-ISP-A` Starlink A, sesi `baseline_rb1100ahx4_20261113_050431.jsonl`, 13 Nov 2026).

---

## Mengapa Perlu 3 Langkah Ini?

Router hanya memberi kita angka **mentah** berupa milidetik ping (`rtt_ms`) dan status sukses/hilang (`success`, `packet_loss`). Angka milidetik itu:
1. berbeda-beda antar target (misalnya `1.1.1.1` normalnya ~45 ms, sedangkan `8.8.8.8` normalnya ~59 ms);
2. berbeda-beda antar ISP (Fiber Optik ~46 ms stabil, Starlink ~40–70 ms fluktuatif).

Karena itu, kita mengubah angka mentah menjadi **bobot bukti statistik (LLR)** lewat 3 rumus berurutan: **R1 → R2 → R3**.

---

## R1 — Aturan Sampel Buruk per Target

### Rumus
$$b(k, g) = \mathbf{1}\{\text{hilang}_{k,g}\} \;\lor\; \mathbf{1}\!\left\{\text{RTT}_{k,g} - \text{med}_W(\text{RTT}_g) > 30\text{ ms}\right\}$$

### Pengertian Tiap Bagian
- $\mathbf{1}\{\text{hilang}_{k,g}\}$: bernilai `1` jika paket ping ke target $g$ pada siklus $k$ tidak mendapat balasan (*timeout* / `success = False` / `packet_loss = 100`).
- $\text{med}_W(\text{RTT}_g)$: **median bergulir** RTT target $g$ selama jendela $W = 900\text{ detik}$ terakhir ($\approx 150$ siklus pada $\Delta t = 6\text{ s}$). Dipakai **median** (bukan rata-rata) agar tidak rusak oleh 1–2 lonjakan ekstrem.
- $\text{RTT}_{k,g} - \text{med}_W(\text{RTT}_g) > 30\text{ ms}$: mendeteksi **kenaikan relatif** di atas batas normal target itu sendiri, bukan angka absolut.
- Operator $\lor$ (logika ATAU): cukup salah satu terpenuhi (paket hilang **ATAU** RTT melonjak lebih dari 30 ms di atas mediannya), maka target tersebut dinilai **buruk** (`b = 1`). Jika tidak keduanya, maka **sehat** (`b = 0`).

### Contoh Hitung Manual pada Data Mentah Riil (`data_mentah_sampel.csv`)

Dari 95 sampel `1.1.1.1` dan 94 sampel `8.8.8.8` tepat sebelum siklus 1 pada `ether1-ISP-A`, diperoleh median jendela baseline:
- Target 1 (`1.1.1.1`): $\text{med}_W = \mathbf{45{,}530\text{ ms}} \implies$ batas buruk $= 45{,}530 + 30 = \mathbf{75{,}530\text{ ms}}$.
- Target 2 (`8.8.8.8`): $\text{med}_W = \mathbf{59{,}163\text{ ms}} \implies$ batas buruk $= 59{,}163 + 30 = \mathbf{89{,}163\text{ ms}}$.

Sekarang kita uji 4 baris nyata dari `data_mentah_sampel.csv`:

| Siklus $k$ | Waktu (UTC) | `rtt_ms` Target 1 (`1.1.1.1`) | Selisih vs $45{,}530$ | $b(k,1)$ | `rtt_ms` Target 2 (`8.8.8.8`) | Selisih vs $59{,}163$ | $b(k,2)$ | Pola $y_k$ |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| **1** | `21:08:28` | `51,459 ms` | $+5{,}93\text{ ms} \le 30$ | **0** | `57,830 ms` | $-1{,}33\text{ ms} \le 30$ | **0** | **`00`** |
| **13** | `21:08:58` | `61,180 ms` | $+15{,}65\text{ ms} \le 30$ | **0** | `132,994 ms` | $+73{,}83\text{ ms} > 30$ | **1** | **`01`** |
| **14** | `21:09:00` | `103,319 ms` | $+57{,}79\text{ ms} > 30$ | **1** | `114,896 ms` | $+55{,}73\text{ ms} > 30$ | **1** | **`11`** |
| *(kasus loss)* | *(timeout)* | `loss = 100%` | hilang (`1`) | **1** | `loss = 100%` | hilang (`1`) | **1** | **`11`** |

> **Intuisi yang terlihat langsung pada siklus 13 (`21:08:58`):**  
> Target `8.8.8.8` tiba-tiba melonjak ke `132,994 ms`, tetapi `1.1.1.1` masih sehat di `61,180 ms`! Karena hanya satu target yang bermasalah (`01`), kemungkinan besar itu gangguan di rute ke server Google atau gangguan parsial sangat awal — bukan jaminan seluruh jalur mati. Baru pada **siklus 14 (`21:09:00`)**, keduanya melonjak serentak (`103,32 ms` & `114,90 ms`) membentuk pola **`11`**, tanda kuat gangguan berasal dari **sisi jalur Starlink A** sendiri!

---

## R2 — Pola Pengamatan & Model Distribusi Degradasi ($q_0$ vs $q_1$)

### Rumus
$$y_k = \big(b(k,1),\; b(k,2)\big) \in \{00,\; 10,\; 01,\; 11\}$$
$$q_1(y) = p_1 \cdot \mathbf{1}\{y = 11\} + (1 - p_1) \cdot q_0(y)$$

### Pengertian Tiap Bagian
- $q_0(y)$ adalah **distribusi kondisi normal** — peluang keempat pola saat jalur sehat, diukur dari rekaman panjang 19 sesi (~106 jam efektif) setelah mengeluarkan siklus degradasi berat (Tabel 5 `proposal_baru.docx`).
- $q_1(y)$ adalah **distribusi kondisi terdegradasi** — dimodelkan sebagai **model campuran (*mixture*)**:
  - Dengan peluang $p_1$ (model awal $p_1 = 0{,}25$), gangguan jalur memaksa **kedua target buruk serentak** (`y = 11`).
  - Dengan peluang sisanya $(1 - p_1 = 0{,}75)$, sampel masih mengikuti pola normal $q_0(y)$.
- **Mengapa tidak dibuat $q_1(11) = 1{,}00$?** Karena di lapangan, jalur Starlink yang sedang terdegradasi jarang mati 100% terus-menerus; di sela-sela gangguan masih sering ada paket ping yang lolos normal (`00`). Model campuran menangkap realitas ini dengan sangat baik.

### Contoh Hitung Manual pada Tabel 5 (`proposal_baru.docx`)

Ambil **Starlink A** dari Tabel 5:
- $q_0(00) = 0{,}98557$
- $q_0(10) = 0{,}00384$
- $q_0(01) = 0{,}00386$
- $q_0(11) = 0{,}00674$

Dengan $p_1 = 0{,}25$ (sehingga $1 - p_1 = 0{,}75$), kita hitung $q_1(y)$ untuk keempat pola:

1. **Pola `00`** ($\mathbf{1}\{00=11\} = 0$):
   $$q_1(00) = 0 + 0{,}75 \times 0{,}98557 = \mathbf{0{,}73918}$$
2. **Pola `10`** ($\mathbf{1}\{10=11\} = 0$):
   $$q_1(10) = 0 + 0{,}75 \times 0{,}00384 = \mathbf{0{,}00288}$$
3. **Pola `01`** ($\mathbf{1}\{01=11\} = 0$):
   $$q_1(01) = 0 + 0{,}75 \times 0{,}00386 = \mathbf{0{,}00290}$$
4. **Pola `11`** ($\mathbf{1}\{11=11\} = 1$):
   $$q_1(11) = 0{,}25 + 0{,}75 \times 0{,}00674 = 0{,}25 + 0{,}005055 = \mathbf{0{,}255055}$$

Cek jumlah: $0{,}73918 + 0{,}00288 + 0{,}00290 + 0{,}25505 = \mathbf{1{,}00001} \approx 1$ (valid sebagai distribusi peluang!).

---

## R3 — Log-Likelihood Ratio (LLR): Mengubah Pola Menjadi Kekuatan Bukti

### Rumus Utama (Model 2-Nilai Proposal, Subbab 2.5.3)
$$\ell(y) = \ln\frac{q_1(y)}{q_0(y)} = \begin{cases} \ln\!\left(1 - p_1 + \dfrac{p_1}{q_0(11)}\right), & \text{jika } y = 11 \\[10pt] \ln(1 - p_1), & \text{jika } y \neq 11 \end{cases}$$

### Mengapa Hanya Menghasilkan 2 Nilai? (Sering Ditanya Penguji!)
Untuk semua pola **selain `11`** (`00`, `10`, `01`), nilai $q_1(y) = (1 - p_1)\, q_0(y)$. Ketika dibagi dengan $q_0(y)$, **faktor $q_0(y)$ di pembilang dan penyebut saling mencoret**:
$$\ell(y) = \ln\frac{(1 - p_1)\,\cancel{q_0(y)}}{\cancel{q_0(y)}} = \ln(1 - p_1) = \ln(0{,}75) = \mathbf{-0{,}28768 \approx -0{,}288\text{ nat}}$$

Sedangkan untuk pola **`11`**:
- **Starlink A** ($q_0(11) = 0{,}00674$):
  $$\ell(11) = \ln\!\left(\frac{0{,}255055}{0{,}00674}\right) = \ln(37{,}842) = \mathbf{+3{,}633 \approx +3{,}63\text{ nat}}$$
- **Starlink B** ($q_0(11) = 0{,}00606$):
  $$\ell(11) = \ln\!\left(0{,}75 + \frac{0{,}25}{0{,}00606}\right) = \ln(42{,}004) = \mathbf{+3{,}738 \approx +3{,}74\text{ nat}}$$
- **Fiber Optik / FO** ($q_0(11) \approx 0{,}00005$):
  $$\ell(11) = \ln\!\left(0{,}75 + \frac{0{,}25}{0{,}00005}\right) = \ln(5000{,}75) = \mathbf{+8{,}52\text{ nat}} \quad (\text{Tabel 6 presisi penuh: }\mathbf{+8{,}48\text{ nat}})$$

> **Perhatikan makna fisiknya:**  
> Pada FO, kondisi normal amat jarang mengalami `11` ($0{,}005\%$). Maka begitu sekali saja kedua target FO gagal serentak, **bobot buktinya langsung meledak `+8,48 nat`** (hampir $30\times$ lebih besar dari bukti satu siklus sehat `-0,288 nat`!). Pada Starlink A yang memang lebih berisik ($0{,}674\%$), satu pola `11` bernilai **`+3,63 nat`** (~$12{,}6\times$ lebih besar dari satu siklus sehat).

---

### Varian Kolektor Baseline: LLR per Jumlah Bit Buruk $\ell(b)$

Proposal Subbab 2.5.3 juga mencatat varian yang dipakai skrip kolektor (`b = b(k,1) + b(k,2) ∈ {0, 1, 2}`):
$$\ell(b) = b \cdot \ln\frac{q_{1,b}}{q_{0,b}} + (M - b) \cdot \ln\frac{1 - q_{1,b}}{1 - q_{0,b}}$$

Dengan $M = 2$ dan contoh kalibrasi kolektor run `20261130` (`ether1-ISP-A`: $q_{0,b} = 0{,}0296$, $q_{1,b} = 0{,}5484$):
- $b = 0$ (kedua target sehat): $\ell(0) = 2 \ln(0{,}4516 / 0{,}9704) = \mathbf{-1{,}530\text{ nat}}$
- $b = 1$ (satu target buruk): $\ell(1) = \ln(0{,}5484 / 0{,}0296) + \ln(0{,}4516 / 0{,}9704) = \mathbf{+2{,}155\text{ nat}}$
- $b = 2$ (kedua target buruk): $\ell(2) = 2 \ln(0{,}5484 / 0{,}0296) = \mathbf{+5{,}838\text{ nat}}$

**Bedanya dengan varian 2-nilai proposal:** varian kolektor memberi bobot positif menengah untuk $b=1$ (`01` / `10`), sedangkan varian 2-nilai proposal lebih ketat menuntut kedua target buruk serentak (`11`) agar tidak tertipu gangguan satu server target. Keduanya sah dan mode yang dipakai selalu dicatat dalam log agar hasil dapat direproduksi.

---

## Ringkasan 1 Kalimat Modul 01
**R1** mengubah RTT/loss menjadi bit buruk relatif terhadap median 900 detik, **R2** membentuk pola 2-bit dan distribusi degradasi campuran, dan **R3** mengubah pola itu menjadi skor bukti LLR yang sangat kuat saat kedua target gagal serentak (`11`) dan negatif kecil saat sehat.
