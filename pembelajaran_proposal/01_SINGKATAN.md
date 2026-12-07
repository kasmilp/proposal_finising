# 01. Daftar Singkatan, Simbol, dan Istilah

> **Subbab sumber di proposal:** menyebar di seluruh dokumen `proposal_baru.docx` (Bab I, Bab II, dan Lampiran 1–2). Diselaraskan dengan `daftar_istilah_baku.md` serta pembaruan formulasi matematis pada Subbab 2.5.3–2.5.6.

Daftar ini mencakup seluruh akronim, simbol matematis, dan istilah kunci yang dipakai dalam proposal. Disusun berdasarkan abjad (Bagian A) dan alur matematis (Bagian B). Untuk pemahaman konsep yang lebih dalam, lanjut ke `02_KONSEP_DASAR.md`.

---

## A. Akronim dan Singkatan (Urut Abjad)

| Akronim | Kepanjangan | Penjelasan singkat |
|---|---|---|
| **AHP** | Analytic Hierarchy Process | Metode skoring multi-kriteria untuk meranking alternatif; disebut sebagai pembanding yang menilai kondisi sesaat |
| **ANN** | Artificial Neural Network | Jaringan saraf tiruan; dipakai pada rujukan agregasi multi-ISP (Ali et al., 2025) di Lampiran 1 |
| **API** | Application Programming Interface | Antarmuka perangkat lunak; dipakai kontroler untuk membaca statistik & menulis pemetaan ke router |
| **API-SSL** | Application Programming Interface over SSL | Kanal API RouterOS terenkripsi yang digunakan `librouteros` untuk komunikasi aman dengan router MikroTik |
| **ARL** | Average Run Length | Rata-rata jumlah siklus pengamatan sampai terjadi alarm palsu pada prosedur deteksi perubahan |
| **ATSSS** | Access Traffic Steering, Switching and Splitting | Kerangka 3GPP (5G) untuk mengarahkan trafik multipath *(istilah rujukan pendamping)* |
| **CHO** | Conditional HandOver | Prosedur handover 5G dengan kondisi pemicu yang disiapkan lebih awal (Juan et al., 2022, Lampiran 1) |
| **CPE** | Customer Premises Equipment | Perangkat terminasi di sisi pelanggan seperti modem/ONT/router *(istilah jaringan umum)* |
| **CUSUM** | Cumulative Sum | Prosedur deteksi perubahan sekuensial yang mengakumulasi LLR dengan batas bawah nol |
| **ECMP** | Equal-Cost Multi-Path | Skema pembagian beban RouterOS yang mendistribusikan sesi merata ke rute berbiaya (*cost*) setara |
| **ERD** | Entity-Relationship Diagram | Diagram relasi logis antarjenis record metrik pada perancangan basis data (Gambar 9, Subbab 2.5.2) |
| **FIN** | Finish (TCP Flag) | Penanda akhir sesi TCP; dipakai bersama SYN pada rujukan deteksi SYN flooding berbasis CUSUM (Wang et al., 2002) |
| **FO** | Fiber Optic | Jalur WAN terestrial berbasis kabel serat optik (pada lokasi penelitian: IndiHome, `ether3-ISP-C`) |
| **GEO** | Geostationary Earth Orbit | Satelit orbit geostasioner (tinggi, latensi besar); disebut sebagai pembanding LEO |
| **GNS3** | Graphical Network Simulator 3 | Simulator jaringan; dipakai pada rujukan PCC 3 ISP (Arfianita et al., 2024, Lampiran 1) |
| **H0** | Hipotesis Nol | Pernyataan tidak terdapat perbedaan signifikan antara sistem usulan dan pembanding |
| **H1 / H2** | Hipotesis 1 / Hipotesis 2 | Dua hipotesis kerja penelitian yang diuji secara empiris (Subbab 1.4 & Tabel 9; lihat `07_SKENARIO_DAN_HIPOTESIS.md`) |
| **HEO** | Highly Elliptical Orbit | Orbit satelit sangat eliptik *(istilah pembanding orbit satelit)* |
| **HetNet** | Heterogeneous Network | Jaringan nirkabel heterogen pada rujukan margin handover adaptif (Alhabo & Zhang, 2018, Lampiran 1) |
| **ISP** | Internet Service Provider | Penyedia layanan internet (IndiHome, Starlink, dll.) |
| **JSON / JSONL** | JavaScript Object Notation / JSON Lines | Format berkas teks terstruktur satu record per baris; dipakai menyimpan sampel probe, stok koneksi, dan log keputusan |
| **KL** | Kullback–Leibler (Divergence) | Ukuran divergensi informasi antara distribusi kondisi normal $q_0$ dan terdegradasi $q_1$ |
| **LAN** | Local Area Network | Jaringan lokal sisi pelanggan dan segmen switch uji pengukuran QoS |
| **LEO** | Low Earth Orbit | Satelit orbit rendah Bumi (±550 km, mis. Starlink) dengan latensi rendah tetapi fluktuatif |
| **LLR** | Log-Likelihood Ratio | Logaritma perbandingan peluang pengamatan pada kondisi terdegradasi terhadap kondisi normal |
| **MDP** | Markov Decision Process | Kerangka optimasi keputusan sekuensial eksak; disebut sebagai pembanding di luar cakupan (Subbab 1.7) |
| **NAT** | Network Address Translation | Mekanisme translasi alamat pada router yang menambatkan setiap koneksi aktif pada jalur awalnya (akar *komitmen per-koneksi*) |
| **NDLC** | Network Development Life Cycle | Kerangka 6 tahap pengembangan jaringan: Analysis → Design → Simulation Prototyping → Implementation → Monitoring → Management |
| **NR (5G NR)** | New Radio | Standar akses radio 5G pada rujukan handover LEO (Juan et al., 2022, Lampiran 1) |
| **Nth** | Nth Packet/Connection Matcher | Metode pembagian beban RouterOS berdasarkan urutan kedatangan paket ke-*n*; rentan memecah konsistensi sesi |
| **OLT** | Optical Line Terminal | Perangkat terminasi jaringan akses serat optik (Tabel 2) |
| **ONT** | Optical Network Terminal | Perangkat terminasi jalur fiber optik di sisi lokasi penelitian (Tabel 2) |
| **PCC** | Per-Connection Classifier | Metode load balancing RouterOS yang mengelompokkan koneksi via hash ke $N$ kelompok lalu mengarahkannya ke gateway |
| **QCD** | Quickest Change Detection | Bidang deteksi perubahan sekuensial: mendeteksi perubahan distribusi secepat mungkin dengan batas alarm palsu |
| **QoE** | Quality of Experience | Kualitas layanan yang dirasakan langsung oleh pengguna akhir *(istilah pendamping QoS)* |
| **QoS** | Quality of Service | Ukuran kinerja jaringan melalui 4 parameter utama: delay, jitter, packet loss, dan throughput |
| **R&D** | Research and Development | Pendekatan penelitian dan pengembangan yang dipadukan dengan desain kuasi-eksperimental (Subbab 2.1) |
| **REST API** | Representational State Transfer API | Antarmuka API berbasis HTTP pada RouterOS; tidak dipakai karena tidak dapat diakses dari luar jaringan |
| **RouterOS** | Router Operating System | Sistem operasi jaringan berbasis Linux pada perangkat MikroTik (versi 7.22.2 pada penelitian ini) |
| **RT/RW Net** | Rukun Tetangga/Rukun Warga Network | Usaha penyedia layanan internet komunal skala rumah tangga (lokasi penelitian di Desa Waeura, Kab. Buru) |
| **RTT** | Round-Trip Time | Waktu tempuh pulang-pergi paket probe `/ping` dalam milidetik (ms) |
| **SAW** | Simple Additive Weighting | Metode skoring multi-kriteria sederhana tanpa memori lintas waktu |
| **SCTP** | Stream Control Transmission Protocol | Protokol transport multipath pada rujukan status *potentially-failed* (Natarajan et al., 2009, Lampiran 1) |
| **SD-WAN** | Software-Defined Wide Area Network | Arsitektur WAN berbasis kontrol terpusat yang memilih jalur menggunakan probe aktif dan ambang SLA |
| **SL-A / SL-B** | Starlink A / Starlink B | Kode identitas jalur WAN2 (`ether1-ISP-A`) dan WAN3 (`ether2-ISP-B`) pada skema data (Tabel 4) |
| **SLA** | Service Level Agreement | Ambang batas kualitas layanan yang menjadi acuan peralihan jalur pada SD-WAN |
| **SRLG** | Shared Risk Link Group | Kelompok jalur yang berbagi satu penyebab risiko degradasi bersama (dua terminal Starlink pada cuaca & konstelasi sama) |
| **SYN** | Synchronize (TCP Flag) | Paket inisiasi koneksi TCP; disebut pada rujukan deteksi SYN flooding berbasis CUSUM (Wang et al., 2002) |
| **tc/netem** | Traffic Control / Network Emulator | Utilitas kernel Linux untuk menyuntikkan gangguan loss dan delay pada pengujian terkendali (Subbab 2.3.3 & 2.6.3) |
| **TCP** | Transmission Control Protocol | Protokol transport berorientasi koneksi yang sensitif terhadap *packet reordering* |
| **TIPHON** | Telecommunications and Internet Protocol Harmonization Over Networks | Standar pengategorian skor QoS (indeks 1–4) yang digunakan pada rujukan evaluasi PCC |
| **TOPSIS** | Technique for Order Preference by Similarity to Ideal Solution | Metode skoring multi-kriteria berbasis jarak ke solusi ideal |
| **TTT** | Time-To-Trigger | Waktu tunda pemicu sebelum handover seluler/LEO dieksekusi |
| **WAN** | Wide Area Network | Jaringan area luas; "multi-WAN" berarti menggabungkan beberapa jalur ISP (WAN1=FO, WAN2=SL-A, WAN3=SL-B) |

---

## B. Simbol dan Variabel Matematis Penting

### 1. Observasi, LLR, dan CUSUM Dua Arah (Subbab 2.5.3)

| Simbol | Arti | Catatan / Nilai pada Proposal |
|---|---|---|
| $\Delta t$ | Interval siklus probe | ≈ 6 detik pada kolektor baseline |
| $M$ | Jumlah target probe publik per jalur | $M = 2$ (`1.1.1.1` dan `8.8.8.8`) |
| $W$ | Lebar jendela median bergulir RTT | 900 detik (≈ 150 siklus pada $\Delta t = 6\text{ s}$) |
| $b_{k,g}$ | Sampel biner target $g$ pada siklus $k$ | `1` (buruk) bila paket hilang atau $\text{RTT} > \text{med}_W + 30\text{ ms}$; `0` bila normal |
| $y_k$ | Pola pengamatan multi-target siklus $k$ | $y_k = (b_{k,1}, b_{k,2}) \in \{00, 10, 01, 11\}$ |
| $q_0(y), q_1(y)$ | Distribusi peluang pola normal ($q_0$) dan terdegradasi ($q_1$) | $q_0$ dikalibrasi dari 19 sesi (Tabel 5) |
| $q_{0,b}, q_{1,b}$ | Laju bit buruk per target (varian Bernoulli independen) | Mode pembanding pada kolektor baseline |
| $p_1$ | Parameter model campuran peluang degradasi simultan (`11`) | $p_1 = 0{,}25$ pada kalibrasi awal Tabel 6 |
| $\ell(y)$ | Nilai *Log-Likelihood Ratio* (LLR) per siklus | Dua nilai: $\ell(11)$ positif besar, $\ell(\text{lainnya}) = -0{,}288$ nat |
| $S_k^\downarrow, S_k^\uparrow$ | Statistik CUSUM degradasi ($\downarrow$) dan pemulihan ($\uparrow$) | Dibatasi bawah oleh 0; direset saat transisi status |
| $D^\downarrow, D^\uparrow$ | Divergensi Kullback–Leibler arah evakuasi dan pemulihan | $D^\downarrow = \mathrm{KL}(q_1 \| q_0)$, $D^\uparrow = \mathrm{KL}(q_0 \| q_1)$ (nat/siklus) |
| $\tau$ | Tunda deteksi rata-rata orde-pertama (Lorden) | $\tau \approx (h / D)\,\Delta t$ |

### 2. Ambang Adaptif, Komitmen Per-Koneksi, dan Peta Aksi (Subbab 2.5.4–2.5.6)

| Simbol | Arti | Catatan / Satuan |
|---|---|---|
| $K$ | Stok tabel koneksi aktif per *connection mark* | Dibaca pada loop lambat setiap 120 detik |
| $\lambda$ | Laju kedatangan koneksi baru | Koneksi per detik (dari penghitung mangle `connection-state=new`) |
| $L$ | Rerata umur koneksi | Diestimasi dengan Hukum Little: $L = K / \lambda$ (detik) |
| $G$ | Sisa durasi degradasi | Diestimasi dari riwayat episode pada jendela bergerak (detik) |
| $\mathbb{E}[\min(L, G)]$ | Lama paparan rata-rata tiap koneksi di jalur terdegradasi | Detik |
| $C_{\text{sehat}}(t), B(t)$ | Kapasitas agregat jalur berstatus SEHAT dan beban trafik total | Mbps |
| $c_i, w_i, w^0$ | Kapasitas jalur $i$, porsi bobot jalur $i$, dan bobot nominal | Rasio nominal awal 1:1:1 |
| $H(t)$ | Fraksi *headroom* (kapasitas cadangan jalur sehat) | $H(t) = \max(0, (C_{\text{sehat}}(t) - B(t))/C_{\text{sehat}}(t))$ |
| $\beta(H), \beta_0, \varepsilon_H$ | Bobot kelangkaan kapasitas, skala konversi satuan, dan pengaman nol | $\beta(H) = \beta_0 / (H + \varepsilon_H)$; membesar saat $H$ menipis |
| $\nu^\downarrow, \nu^\uparrow$ | Laju kejadian perubahan nyata (degradasi & pemulihan) | Kejadian per detik |
| $C_{\text{salah}}, C_{\text{tunda}}$ | Biaya satu keputusan salah dan biaya per siklus penundaan | Satuan: koneksi-detik & kapasitas-detik (bukan rupiah) |
| $\tau_{fp}, \tau_{ev}$ | Durasi rata-rata evakuasi palsu ($\tau_{fp}$) dan jendela paparan sebelum evakuasi ulang ($\tau_{ev}$) | Detik |
| $h^\downarrow, h^\uparrow$ ($h^{\downarrow*}, h^{\uparrow*}$) | Ambang evakuasi dan ambang pemulihan adaptif | Dibatasi rentang operasional $[h_{\min}, h_{\max}]$ |
| $N, n_i, Q_N(w_i)$ | Jumlah kelompok hash, jumlah *bucket* jalur $i$, dan operator kuantisasi | $\sum_i n_i = N$; rasio terkuantisasi kelipatan $1/N$ |
| $m(t)$ | Pemetaan kelompok hash (*bucket map*) aktif pada waktu $t$ | Dipilih yang meminimalkan jumlah perubahan dari $m(t^-)$ |

### 3. Metrik Evaluasi dan Uji Statistik (Subbab 2.6–2.7)

| Simbol | Arti | Catatan |
|---|---|---|
| $E$ | Paparan (*exposure*) | Porsi koneksi baru (atau siklus probe pada replay) pada jalur terdegradasi |
| $U$ | Kapasitas tertahan (*unused capacity*) | Porsi kapasitas jalur sehat yang tidak dimanfaatkan karena ditahan/dievakuasi |
| $F$ | Frekuensi rekonfigurasi | Jumlah perubahan status/pemetaan per jam |
| $\alpha$ | Taraf signifikansi uji hipotesis | Ditetapkan $\alpha = 0{,}05$ |
| Cohen's $d$ / $r$ | Ukuran efek (*effect size*) | Melengkapi nilai $p$ bersama interval kepercayaan bootstrap 95% |

---

## C. Glosarium Istilah Baku dan Konsep Singkat

| Istilah | Definisi |
|---|---|
| **Ambang adaptif berbasis kondisi operasional** | Pasangan ambang $h^\downarrow$ dan $h^\uparrow$ yang dihitung ulang pada loop lambat dari fungsi objektif, komitmen per-koneksi, dan *headroom* terukur |
| **Degradasi** | Penurunan kualitas jalur (kehilangan paket atau lonjakan RTT melampaui batas) |
| **Failover** | Pemindahan trafik ke jalur cadangan ketika jalur utama terdeteksi gagal |
| **Headroom** | Kapasitas jalur sehat yang belum terpakai (kapasitas cadangan); menentukan besarnya asimetri ambang yang layak dipakai |
| **Histeresis asimetris** | Aturan ambang ganda dengan syarat pemulihan lebih ketat daripada syarat evakuasi untuk mencegah osilasi keputusan |
| **Hukum Little ($L = K/\lambda$)** | Relasi teori antrean untuk memperkirakan rerata umur koneksi dari stok koneksi aktif dibagi laju koneksi baru |
| **Komitmen per-koneksi** | Sifat keputusan pembagian beban berbasis NAT yang mengikat setiap koneksi baru pada jalurnya sepanjang umur koneksi tersebut |
| **Konsekuensi keputusan per-koneksi** | Istilah baku di prosa (di luar Subbab 2.5.4) untuk dampak kesalahan keputusan terhadap koneksi dan kapasitas |
| **Kuantisasi hash** | Pembulatan bobot kontinu ke $N$ kelompok (*bucket*) bulat dengan perubahan pemetaan (*remap*) seminimal mungkin |
| **Load balancing** | Pembagian beban trafik ke beberapa jalur WAN agar kapasitas termanfaatkan secara optimal |
| **Loop cepat & loop lambat** | Pemisahan dua skala waktu: loop cepat (detik) menjalankan probe, LLR, dan CUSUM; loop lambat (menit) memperbarui parameter dan ambang |
| **Mode bayangan (*shadow mode*)** | Kontroler menghitung dan mencatat keputusan dari stream probe produksi secara *read-only* tanpa menulis perubahan ke router |
| **Netral-vendor** | Perumusan model keputusan yang tidak terikat merek perangkat; diwujudkan pada PCC RouterOS dan `nftables` Linux (`jhash`) |
| **Pemulihan** | Kembalinya kualitas jalur dari kondisi terdegradasi ke kondisi normal |
| **Penghalusan Laplace** | Penambahan nilai kecil pada hitungan frekuensi kalibrasi $q_0$ agar tidak muncul peluang bernilai nol pada perhitungan LLR |
| **Peta aksi (*action map*)** | Aturan penerjemahan status jalur menjadi bobot target yang mempertimbangkan kelompok risiko bersama (SRLG) |
| **Rasio statis** | Perbandingan pembagian beban yang ditetapkan tetap sejak konfigurasi awal (mis. 1:1:1) |
| **Remap / remapping** | Pemindahan pemetaan kelompok hash (*bucket*) dari satu jalur WAN ke jalur WAN lainnya |
| **Replay offline** | Menjalankan ulang rekaman data probe historis pada seluruh kebijakan pembanding dengan masukan yang identik |
| **Rollback (saklar pembatalan)** | Mekanisme pengaman pada fase aktif untuk mengembalikan rasio PCC ke kondisi nominal seketika |
| **Rollout bertahap** | Pengaktifan penulisan ke router secara berjenjang (diawali jam sepi) setelah mode bayangan terverifikasi |

---

## Cek pemahaman

1. Apa beda `PCC`, `ECMP`, dan `Nth` pada RouterOS, dan mengapa `PCC` dipilih sebagai aktuator?
2. Jelaskan hubungan `NAT` dengan konsep **komitmen per-koneksi**!
3. Apa arti `LLR`, `D↓`, `D↑`, dan `CUSUM dua arah` dalam dua kalimat?
4. Mengapa satuan pada fungsi biaya (`C_salah`, `C_tunda`) adalah *koneksi-detik* dan *kapasitas-detik*, bukan rupiah?
5. Bagaimana `K`, `λ`, dan Hukum Little dipakai pada **loop lambat**, serta apa peran `H(t)` dan `β(H)`?
6. Mengapa `E`, `U`, dan `F` harus dievaluasi secara bersamaan (tidak boleh hanya `E` saja)?
