# 02. Topologi Fisik dan Jalur

> Peta perangkat, kabel, alamat, dan **grup risiko**. Tanpa peta ini, peta aksi
> SRLG tidak bisa dibenarkan: kita harus tahu jalur mana yang benar-benar berbagi
> risiko.

---

## 1. Diagram perangkat

```
                         ┌──────────────── INTERNET ────────────────┐
                         │                                          │
        ┌────────────────┴───┐   ┌───────────────┐   ┌──────────────┴────┐
        │ IndiHome (FO)      │   │ Starlink A    │   │ Starlink B        │
        │ ONT/Modem          │   │ Dish + Router │   │ Dish + Router     │
        └────────┬───────────┘   └───────┬───────┘   └────────┬──────────┘
                 │ ether1 (WAN1)         │ ether2 (WAN2)       │ ether3 (WAN3)
                 ▼                       ▼                     ▼
        ┌──────────────────────────────────────────────────────────────┐
        │              MikroTik RB1100AHx4 — Router produksi            │
        │  ether1/2/3 = WAN   ether4..8 = LAN   PCC + mangle + NAT      │
        └───────┬───────────────────────────────────────┬──────────────┘
                │ ether4 (LAN trunk)                    │ ether9 (mgmt)
                ▼                                       ▼
        ┌───────────────┐                     ┌──────────────────────┐
        │ Switch client │                     │ Management VLAN      │
        └───────┬───────┘                     │ switch / akses kontrol│
                ▼                             └──────────┬───────────┘
        ┌───────────────┐                                │
        │ Pelanggan     │                     ┌──────────▼───────────┐
        │ RT/RW Net     │                     │ Server Kontroler     │
        └───────────────┘                     │ (mini-PC / RPi)      │
                                              │ 2 NIC: mgmt + probe  │
                                              └──────────┬───────────┘
                                                         │ ether10 (opsional)
                                                         ▼
                                              ┌──────────────────────┐
                                              │ Gateway uji paralel  │
                                              │ MikroTik ke-2 /      │
                                              │ mini-PC nftables     │
                                              └──────────┬───────────┘
                                                         │
                                                   ┌─────▼─────┐
                                                   │ Klien uji │
                                                   └───────────┘
```

**Sumber**: `../build_ppt_arsitektur.py` (slide 7–8) dan
`../pembelajaran_proposal/08_ARSITEKTUR_SISTEM.md` bagian 4.

---

## 2. Tabel perangkat

| ID | Perangkat | Peran | Antarmuka | Catatan |
|---|---|---|---|---|
| R1 | MikroTik RB1100AHx4 | Router produksi + PCC | ether1–3 WAN, ether4–8 LAN, ether9 mgmt | RouterOS 7.22.2; REST API aktif |
| M1 | Modem/ONT IndiHome | Terminasi WAN1 | bridge ke R1 ether1 | PPPoE atau DHCP dari ISP |
| S1 | Starlink A (dish + router) | Terminasi WAN2 | ethernet ke R1 ether2 | mode bypass bila memungkinkan |
| S2 | Starlink B (dish + router) | Terminasi WAN3 | ethernet ke R1 ether3 | mode bypass bila memungkinkan |
| K1 | Server kontroler | Semua L2–L5 | `eth0` mgmt, `eth1` probe | Ubuntu 22.04, Python 3.11.9 |
| G1 | Gateway uji | Pembanding (B/C/E) | WAN ke R1 ether10, LAN ke klien uji | MikroTik ke-2 atau mini-PC nftables |
| SW1 | Switch client | Distribusi LAN | uplink ke R1 ether4 | VLAN bila pelanggan bertingkat |
| SW2 | Switch manajemen | Jalur kontrol | uplink ke R1 ether9 | VLAN mgmt terpisah |
| PC1 | Laptop/PC pengujian | Klien uji & alat QoS | ke SW1 / G1 | ping, iperf3, speedtest-cli |

---

## 3. Penomoran dan peran antarmuka (contoh)

> Alamat di bawah adalah **contoh**; ganti sesuai jaringan nyata. Simpan versi
> final di `config/site.yaml` (lihat `06_KONTRAK_API_DAN_INTERFACE.md`).

| Antarmuka | Peran | Alamat kontroler | Gateway |
|---|---|---|---|
| R1 ether1 | WAN1 FO | — | dari ISP (PPPoE/DHCP) |
| R1 ether2 | WAN2 Starlink A | — | `192.168.100.1/24` (contoh) |
| R1 ether3 | WAN3 Starlink B | — | `192.168.101.1/24` (contoh) |
| R1 ether4 | LAN pelanggan | — | `10.10.0.1/24` |
| R1 ether9 | Mgmt | `10.99.0.2/24` | `10.99.0.1` |
| R1 ether10 | Gateway uji | — | `10.98.0.1/24` |
| K1 eth0 | Mgmt | `10.99.0.10/24` | `10.99.0.1` |
| K1 eth1 | Probe | `10.97.0.10/24` | `10.97.0.1` (R1 probe VLAN) |
| G1 LAN | Klien uji | `10.98.0.1/24` | — |

**Aturan probe:** probe harus keluar melalui jalur yang diukur. Kontroler
mengirim probe dengan **source address per-WAN** (bukan default route), sehingga
RTT yang terukur mencerminkan jalur tersebut. Jika ini tidak bisa dilakukan,
probe dijalankan **dari router** (script) dan hasilnya diambil lewat API —
tetapi konsekuensinya beban probe pindah ke CPU router.

---

## 4. Grup risiko bersama (SRLG)

Ini inti peta aksi. Definisi grup harus eksplisit dan disimpan sebagai konfigurasi.

| Jalur | Media | ISP | Grup SRLG | Risiko bersama |
|---|---|---|---|---|
| WAN1 | Fiber | IndiHome | `G_FO` | gangguan kabel/OLT lokal |
| WAN2 | LEO | Starlink A | `G_LEO` | hujan, obstruksi, konstelasi |
| WAN3 | LEO | Starlink B | `G_LEO` | hujan, obstruksi, konstelasi |

**Konsekuensi arsitektur:**

```
Jika WAN2 DIEVAKUASI:
    porsi WAN2  →  WAN1 (FO)        # bukan WAN3, satu grup risiko
Jika WAN3 DIEVAKUASI:
    porsi WAN3  →  WAN1 (FO)
Jika WAN1 DIEVAKUASI:
    porsi WAN1  →  WAN2 dan WAN3 proporsional kapasitas sehat
Jika semua DIEVAKUASI:
    bobot = nominal (1:1:1)         # tidak ada alternatif lebih baik
```

> Catatan: bila kelak ada Starlink dengan operator/konstelasi berbeda, grup risiko
> harus dipecah (`G_LEO_A`, `G_LEO_B`). Arsitektur tidak mengizinkan penambahan
> jalur tanpa memperbarui SRLG — ini divalidasi config manager.

---

## 5. Kapasitas dan rasio nominal

| Jalur | Kapasitas kontrak (contoh) | Bobot nominal | Bucket (N=12) |
|---|---|---|---|
| WAN1 FO | 100 Mbps | 0,40 | 5 |
| WAN2 LEO | 80 Mbps | 0,30 | 3 |
| WAN3 LEO | 80 Mbps | 0,30 | 4 |

- Bobot nominal dihitung dari kapasitas, bukan dibagi rata. Rasio `1:1:1` dipakai
  hanya sebagai **baseline skenario A**, bukan konfigurasi usulan.
- `N = 12` adalah contoh; `N` harus bilangan yang membuat rasio dapat dinyatakan
  cukup halus. Semakin besar `N`, semakin halus rasio tetapi semakin banyak
  bucket yang perlu dikelola.
- Jumlah bucket per jalur = `round(w_l × N)`, dengan koreksi agar total = `N`.

---

## 6. Titik injeksi gangguan (untuk pengujian)

| Gangguan | Alat | Lokasi | Digunakan pada |
|---|---|---|---|
| Loss acak | `tc netem loss` | G1 atau R1 (jalur uji) | skenario replay & gateway |
| Delay & jitter | `tc netem delay` | G1 | uji tunda deteksi |
| Obstruksi/outage Starlink | cabut daya / halang dish | S1/S2 | uji lapangan terkendali |
| Flap periodik | skrip on/off | G1 | uji F (flapping) |
| Gangguan FO | putus kabel / attenuator | M1 | uji evakuasi FO |

**Aturan etika:** injeksi gangguan **tidak boleh** dilakukan pada jalur produksi
pelanggan. Semua injeksi diarahkan ke gateway uji atau dilakukan di jendela
pemeliharaan dengan persetujuan operator.

---

## 7. Alur paket saat normal dan saat evakuasi

**Normal (semua SEHAT):**

```
klien → R1 conntrack → PCC hash → bucket 0..4  → WAN1
                                 bucket 5..7  → WAN2
                                 bucket 8..11 → WAN3
```

**WAN2 DIEVAKUASI (FO punya headroom):**

```
bucket 0..4   → WAN1        (tetap)
bucket 5..7   → WAN1        (dipindah dari WAN2, SRLG-aware)
bucket 8..11  → WAN3        (tetap)
```

Koneksi lama yang sudah terikat ke WAN2 **tidak dipindah** (conntrack). Hanya
koneksi baru pada bucket 5..7 yang memakai WAN1.

---

## 8. Titik kegagalan fisik dan respons

| Titik gagal | Dampak | Respons arsitektur |
|---|---|---|
| K1 (kontroler) mati | deteksi berhenti | router teruskan peta terakhir; alarm |
| SW2 mgmt putus | kontroler tak bisa baca/tulis | fail-safe ke peta terakhir |
| R1 reboot | PCC kembali ke konfigurasi startup | startup harus memuat peta nominal + jadwal restore |
| M1 (FO) putus total | WAN1 hilang | evakuasi WAN1 → LEO; U naik sementara |
| S1/S2 outage | WAN2/3 hilang | evakuasi ke FO; bila FO penuh, bobot nominal |
| G1 mati | pembanding berhenti | eksperimen dijeda, produksi tidak terpengaruh |

---

## Cek pemahaman

1. Mengapa kontroler memakai dua NIC (mgmt dan probe)?
2. Apa akibatnya jika probe keluar lewat default route, bukan jalur yang diukur?
3. Mengapa dua Starlink berada dalam satu grup SRLG, dan apa konsekuensinya pada
   peta aksi?
4. Berapa bucket yang dipindah saat WAN2 dievakuasi, dan mengapa bukan lebih?
5. Mengapa konfigurasi startup router harus memuat peta nominal?
