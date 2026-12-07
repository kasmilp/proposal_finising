# 02. Bedah Rumus R4–R5: CUSUM Dua Arah, Divergensi KL, & Tunda Lorden

> **Sumber di proposal:** Subbab 1.2.6, 1.2.7, & 2.5.3, Tabel 6 `proposal_baru.docx`.  
> **Data mentah rujukan:** `data_mentah_sampel.csv` (30 siklus riil `ether1-ISP-A`, 13 Nov 2026).

---

## Mengapa Tidak Langsung Pakai Nilai LLR Sesaat?

Jika kita langsung mengevakuasi jalur begitu 1 siklus bernilai `11`, satu kedipan sesaat (misalnya 2 detik pergantian berkas satelit Starlink) akan langsung mengubah rasio PCC. Sebaliknya, jika kita hanya menghitung "3 kali buruk berturut-turut" ($k$-sampel), sistem tidak bisa membedakan antara gangguan ringan 1 target dan gangguan berat 2 target, serta langsung mereset hitungan setiap kali 1 paket lolos normal.

**Solusinya:** **CUSUM dua arah** — ia menjumlahkan bukti lintas waktu, membuang bukti lama yang sudah basi memakai lantai nol, dan bekerja di dua arah (degradasi dan pemulihan).

---

## R4 — Rekurensi CUSUM Dua Arah & Aturan Transisi

### Rumus
$$S_k^\downarrow = \max\!\left(0,\; S_{k-1}^\downarrow + \ell(y_k)\right) \qquad \text{(aktif saat jalur berstatus SEHAT)}$$
$$S_k^\uparrow = \max\!\left(0,\; S_{k-1}^\uparrow - \ell(y_k)\right) \qquad \text{(aktif saat jalur berstatus DIEVAKUASI)}$$

### Aturan Transisi & Reset Ganda
1. Jika sedang `SEHAT` dan $S_k^\downarrow \ge h_\downarrow \implies$ status berubah menjadi **`DIEVAKUASI`**, lalu **reset keduanya** $S_k^\downarrow = 0$ dan $S_k^\uparrow = 0$.
2. Jika sedang `DIEVAKUASI` dan $S_k^\uparrow \ge h_\uparrow \implies$ status berubah menjadi **`SEHAT`**, lalu **reset keduanya** $S_k^\downarrow = 0$ dan $S_k^\uparrow = 0$.

### 3 Pertanyaan Penting yang Wajib Anda Kuasai
1. **Apa fungsi $\max(0, \cdot)$ (lantai nol)?**  
   Bayangkan jalur sehat selama 1 jam (600 siklus). Tanpa lantai nol, $S^\downarrow$ akan merosot ke $600 \times (-0{,}288) = -172{,}8$. Saat gangguan nyata datang, butuh puluhan siklus hanya untuk naik kembali ke nol! Lantai nol membuat CUSUM langsung "melupakan" masa lalu yang sudah tidak relevan, sehingga selalu siap siaga di angka `0`.
2. **Mengapa $S^\uparrow$ memakai tanda MINUS ($-\ell(y_k)$)?**  
   Karena $\ell(y_k)$ didefinisikan sebagai bukti **degradasi** (positif jika buruk, negatif jika sehat). Saat mencari bukti **pemulihan**, sampel yang kita cari adalah sampel sehat ($\ell = -0{,}288$). Membalik tanda menjadi $-\ell = -(-0{,}288) = +0{,}288$ membuat $S^\uparrow$ **bertambah naik** setiap kali jalur berperilaku sehat!
3. **Mengapa KEDUA statistik ($S^\downarrow$ dan $S^\uparrow$) harus di-reset ke 0 saat transisi?**  
   Jika sisi lama tidak ikut di-reset, sisa nilai lama bisa langsung memicu transisi balik palsu pada siklus berikutnya.

---

## Telusur Hitung Manual pada 30 Siklus Data Mentah Riil (`data_mentah_sampel.csv`)

Kita jalankan R4 tepat pada rekaman riil `ether1-ISP-A` (13 Nov 2026) dengan parameter Starlink A Tabel 6:
- $\ell(11) = +3{,}633\text{ nat}$, $\ell(\text{lainnya}) = -0{,}288\text{ nat}$
- Ambang ilustrasi: $h_\downarrow = 12{,}0$ (evakuasi) dan $h_\uparrow = 24{,}0$ (pemulihan)
- Pembanding: aturan $k$-sampel berturut ($k = 3$, pindah setelah 3 siklus buruk atau 3 siklus sehat berturut-turut)

| $k$ | Waktu UTC | RTT `1.1.1.1` | RTT `8.8.8.8` | Pola $y_k$ | $\ell(y_k)$ | Perhitungan $S^\downarrow$ / $S^\uparrow$ | Status D (CUSUM) | Status B ($k=3$) |
|---:|---|---:|---:|---|---:|---|---|---|
| 1–12 | `21:08:28–56` | `41–72 ms` | `54–83 ms` | `00` | `-0,288` | $S^\downarrow = \max(0,\, 0 - 0{,}288) = \mathbf{0{,}00}$ | `SEHAT` | `SEHAT` |
| **13** | `21:08:58` | `61,18 ms` | `132,99 ms` | **`01`** | `-0,288` | $S^\downarrow = \max(0,\, 0 - 0{,}288) = \mathbf{0{,}00}$ | `SEHAT` | `SEHAT` (buruk ke-1) |
| **14** | `21:09:00` | `103,32 ms` | `114,90 ms` | **`11`** | `+3,633` | $S^\downarrow = \max(0,\, 0 + 3{,}633) = \mathbf{3{,}63}$ | `SEHAT` | `SEHAT` (buruk ke-2) |
| **15** | `21:09:03` | `112,42 ms` | `122,72 ms` | **`11`** | `+3,633` | $S^\downarrow = \max(0,\, 3{,}63 + 3{,}633) = \mathbf{7{,}27}$ | `SEHAT` | **`DIEVAKUASI`** (buruk ke-3!) |
| **16** | `21:09:06` | `110,63 ms` | `114,38 ms` | **`11`** | `+3,633` | $S^\downarrow = \max(0,\, 7{,}27 + 3{,}633) = \mathbf{10{,}90}$ | `SEHAT` | `DIEVAKUASI` |
| **17** | `21:09:09` | `105,94 ms` | `115,11 ms` | **`11`** | `+3,633` | $S^\downarrow = 10{,}90 + 3{,}633 = \mathbf{14{,}53 \ge 12{,}0}$ → **RESET 0** | **`DIEVAKUASI`** | `DIEVAKUASI` |
| **18** | `21:09:11` | `107,68 ms` | `122,17 ms` | **`11`** | `+3,633` | $S^\uparrow = \max(0,\, 0 - 3{,}633) = \mathbf{0{,}00}$ (tetap 0!) | `DIEVAKUASI` | `DIEVAKUASI` |
| **19** | `21:09:14` | `72,00 ms` | `91,54 ms` | **`01`** | `-0,288` | $S^\uparrow = \max(0,\, 0 - (-0{,}288)) = \mathbf{0{,}29}$ | `DIEVAKUASI` | `DIEVAKUASI` |
| **20** | `21:09:17` | `63,24 ms` | `78,70 ms` | `00` | `-0,288` | $S^\uparrow = 0{,}29 + 0{,}288 = \mathbf{0{,}58}$ | `DIEVAKUASI` | `DIEVAKUASI` (sehat ke-1) |
| **21** | `21:09:19` | `63,33 ms` | `84,08 ms` | `00` | `-0,288` | $S^\uparrow = 0{,}58 + 0{,}288 = \mathbf{0{,}86}$ | `DIEVAKUASI` | `DIEVAKUASI` (sehat ke-2) |
| **22** | `21:09:21` | `72,71 ms` | `95,67 ms` | **`01`** | `-0,288` | $S^\uparrow = 0{,}86 + 0{,}288 = \mathbf{1{,}15}$ | `DIEVAKUASI` | `DIEVAKUASI` (reset run sehat) |
| **23–25** | `21:09:24–31` | `59–68 ms` | `77–79 ms` | `00` | `-0,288` | $S^\uparrow = 1{,}44 \to 1{,}73 \to \mathbf{2{,}01}$ | `DIEVAKUASI` | **`SEHAT`** (3 sehat berturut!) |
| **28–29** | `21:09:40–43` | `64–72 ms` | `89,6–91,0 ms` | **`01`** | `-0,288` | $S^\uparrow = 2{,}88 \to \mathbf{3{,}16}$ | `DIEVAKUASI` | `SEHAT` (**terkena spike lagi!**) |
| **30** | `21:09:45` | `43,17 ms` | `63,13 ms` | `00` | `-0,288` | $S^\uparrow = \mathbf{3{,}45}$ (sabar tunggu $24{,}0$) | `DIEVAKUASI` | `SEHAT` |

### Pelajaran Emas dari Tabel Nyata di Atas
Lihat siklus **25 sampai 29**:
- Aturan $k$-sampel (B) **terburu-buru memulihkan jalur** di siklus 25 setelah melihat 3 kali `00`. Akibatnya, di siklus **28 dan 29**, jalur ternyata masih belum sepenuhnya stabil (`8.8.8.8` kembali lonjak ke `89,58 ms` dan `91,04 ms`) — koneksi baru yang terlanjur dimasukkan di siklus 25 langsung terkena gangguan!
- Sebaliknya, **CUSUM asimetris (D)** tetap tenang menahan jalur (`S↑` baru `3,45` dari ambang `24,0`) agar tidak melakukan pemulihan semu di tengah sisa gangguan.

---

## R5 — Divergensi Kullback–Leibler (KL), Tunda Lorden ($\tau$), & ARL

### Rumus
$$D_\downarrow = \mathrm{KL}(q_1 \parallel q_0) = \sum_{y \in \{00,10,01,11\}} q_1(y)\,\ln\frac{q_1(y)}{q_0(y)}$$
$$D_\uparrow = \mathrm{KL}(q_0 \parallel q_1) = \sum_{y \in \{00,10,01,11\}} q_0(y)\,\ln\frac{q_0(y)}{q_1(y)}$$
$$\tau \approx \frac{h}{D}\cdot \Delta t, \qquad \mathrm{ARL}_{\text{palsu}} \approx e^h$$

### Pengertian Tiap Bagian
- **$D_\downarrow$** adalah **rata-rata kenaikan $S^\downarrow$ per siklus** ketika jalur benar-benar sedang **terdegradasi** (diukur dalam nat/siklus). Semakin besar $D_\downarrow$, semakin cepat $S^\downarrow$ mendaki menuju $h_\downarrow$.
- **$D_\uparrow$** adalah **rata-rata kenaikan $S^\uparrow$ per siklus** ketika jalur benar-benar sudah **pulih normal**.
- **$\tau \approx (h / D)\cdot \Delta t$** (pendekatan Lorden): jika kita harus mendaki bukit setinggi $h$ dengan kecepatan rata-rata $D$ per siklus, jumlah siklus yang dibutuhkan adalah $h/D$, lalu dikalikan durasi siklus $\Delta t$ untuk mendapat satuan **detik**.
- **$\mathrm{ARL}_{\text{palsu}} \approx e^h$**: jika ambang $h$ dinaikkan secara linear, jarak rata-rata antar alarm palsu melonjak secara **eksponensial**! Contoh: $h = 12 \implies e^{12} \approx 162.755$ siklus (aproksimasi orde-pertama untuk LLR kontinu; pada data berkorelasi nyata, target ARL diverifikasi ulang secara empiris lewat replay).

### Hitung Manual Lengkap Tabel 5 → Tabel 6 (`proposal_baru.docx`)

Mari kita hitung **Starlink A** secara manual (dengan $q_0$ dari Tabel 5, $q_1$ dari Modul 01, $h = 12{,}0$, $\Delta t = 6\text{ s}$):

1. **Hitung $D_\downarrow = \mathrm{KL}(q_1 \parallel q_0)$:**
   - Suku pola `11`: $q_1(11)\cdot \ell(11) = 0{,}255055 \times (+3{,}6334) = +0{,}92672$
   - Gabungan tiga pola selain `11`: $(1 - q_1(11))\cdot \ell(\text{lainnya}) = (1 - 0{,}255055) \times (-0{,}28768) = 0{,}744945 \times (-0{,}28768) = -0{,}21431$
   - Jumlahkan:
     $$D_\downarrow = 0{,}92672 - 0{,}21431 = \mathbf{0{,}7124 \approx 0{,}71\text{ nat/siklus}} \quad (\text{cocok persis Tabel 6!})$$

2. **Hitung $D_\uparrow = \mathrm{KL}(q_0 \parallel q_1)$:**
   - Perhatikan bahwa $\ln(q_0/q_1) = -\ell(y)$!
   - Suku pola `11`: $q_0(11)\cdot (-\ell(11)) = 0{,}00674 \times (-3{,}6334) = -0{,}02449$
   - Gabungan tiga pola selain `11`: $(1 - 0{,}00674)\cdot (-\ell(\text{lainnya})) = 0{,}99326 \times (+0{,}28768) = +0{,}28574$
   - Jumlahkan:
     $$D_\uparrow = -0{,}02449 + 0{,}28574 = \mathbf{0{,}2613 \approx 0{,}26\text{ nat/siklus}} \quad (\text{cocok persis Tabel 6!})$$

3. **Hitung Tunda Evakuasi & Pemulihan pada ambang simetris $h = 12{,}0$, $\Delta t = 6\text{ s}$:**
   $$\tau_{\text{evakuasi}} \approx \frac{12{,}0}{0{,}7124} \times 6\text{ s} = \mathbf{101{,}1 \approx 101\text{ detik}}$$
   $$\tau_{\text{pemulihan}} \approx \frac{12{,}0}{0{,}2613} \times 6\text{ s} = \mathbf{275{,}6 \approx 276\text{ detik}}$$

| Jalur (Tabel 6) | $\ell(11)$ | $D_\downarrow$ | $D_\uparrow$ | $\tau_{\text{evakuasi}}$ | $\tau_{\text{pemulihan}}$ | Rasio Asimetri Informasi Bawaan |
|---|---:|---:|---:|---:|---:|---:|
| **Starlink A** | `+3,63` | `0,71` | `0,26` | `≈ 101 s` | `≈ 276 s` | **2,7×** |
| **Starlink B** | `+3,74` | `0,74` | `0,26` | `≈ 98 s` | `≈ 273 s` | **2,8×** |
| **Fiber Optik (FO)** | `+8,48` | `1,90` | `0,29` | `≈ 38 s` | `≈ 251 s` | **6,6×** |

> **Makna Kunci:** Divergensi KL itu sendiri **tidak simetris** ($D_\downarrow \gg D_\uparrow$). Bahkan dengan ambang simetris $h_\uparrow = h_\downarrow = 12$, pemulihan secara alami butuh $2{,}7$ hingga $6{,}6\times$ lebih lama daripada evakuasi. Inilah yang disebut **asimetri informasi bawaan**. Lalu di Modul 03, kita akan melihat bagaimana **ambang adaptif (novelty utama)** memperbesar atau memperkecil asimetri ini berdasarkan komitmen koneksi dan kapasitas cadangan (*headroom*)!
