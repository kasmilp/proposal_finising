# Diagram

Diagram di folder ini memakai **Mermaid** untuk sumber yang mudah diubah, dan
SVG untuk gambar rujukan yang sudah final.

| File | Jenis | Menjelaskan |
|---|---|---|
| `c4_konteks.mmd` | flowchart | C4 level 1: siapa berbicara dengan siapa |
| `c4_container.mmd` | flowchart | C4 level 2: komponen di dalam kontroler |
| `alur_cepat.mmd` | sequence | satu siklus loop cepat dari probe sampai tulis |
| `state_jalur.mmd` | state | siklus status jalur `SEHAT ⇄ DIEVAKUASI` |
| `deployment.mmd` | flowchart | VLAN, alamat, dan penempatan perangkat |
| `arsitektur_sistem.svg` | SVG | dua loop (rujukan dari folder pembelajaran) |
| `alur_algoritma.svg` | SVG | alur algoritma (rujukan dari folder pembelajaran) |
| `render_png.py` | skrip Python | merender semua diagram ke PNG (matplotlib + PyMuPDF) |

### PNG hasil render (artefak, ikut ter-commit)

| PNG | Sumber | Isi |
|---|---|---|
| `01_konteks.png` | `c4_konteks.mmd` | C4 level 1: aktor & batas sistem |
| `02_container.png` | `c4_container.mmd` | C4 level 2: kontainer & protokol |
| `03_alur_cepat.png` | `alur_cepat.mmd` | sekuens satu siklus loop cepat |
| `04_state_jalur.png` | `state_jalur.mmd` | state machine `SEHAT ⇄ DIEVAKUASI` |
| `05_deployment.png` | `deployment.mmd` | VLAN, alamat, penempatan perangkat |
| `06_dua_loop.png` | disusun dari `04_ALUR…` | dua loop + jalur keputusan |
| `arsitektur_sistem.png` | `arsitektur_sistem.svg` | rujukan dua loop (dirender PyMuPDF) |
| `alur_algoritma.png` | `alur_algoritma.svg` | rujukan alur algoritma (dirender PyMuPDF) |

---

## Cara merender

**Cara utama (tanpa dependensi eksternal — dipakai saat folder ini dibuat):**

```bash
python pemetaan_arsitektur/diagram/render_png.py
```

Skrip ini me-render keenam diagram `.mmd` dengan **matplotlib** (tata letak
digambar eksplisit — bukan parser Mermaid), lalu mengonversi dua SVG rujukan
dengan **PyMuPDF** (`pip install matplotlib pymupdf`). Catatan: kelas CSS di
SVG rujukan di-inline-kan oleh skrip karena renderer SVG tanpa CSS
menggambarnya sebagai kotak hitam. Semua PNG di atas dihasilkan dengan ini.

**Mermaid CLI (bila tersedia):**

```bash
npm install -g @mermaid-js/mermaid-cli

mmdc -i diagram/c4_konteks.mmd  -o diagram/c4_konteks.svg  -b transparent
mmdc -i diagram/c4_container.mmd -o diagram/c4_container.svg -b transparent
mmdc -i diagram/alur_cepat.mmd  -o diagram/alur_cepat.svg  -b transparent
mmdc -i diagram/state_jalur.mmd -o diagram/state_jalur.svg -b transparent
mmdc -i diagram/deployment.mmd  -o diagram/deployment.svg  -b transparent
```

Untuk PNG, ganti ekstensi keluaran menjadi `.png` dan tambahkan `-s 2`.
Setelah mengubah `.mmd`, jalankan ulang `render_png.py` agar PNG ikut
diperbarui — `.mmd` tetap sumber kebenaran, PNG adalah artefak render.

**VS Code (pratinjau cepat).** Pasang ekstensi *Markdown Preview Mermaid
Support*, lalu buka file `.mmd` atau pratinjau Markdown yang menyematkannya.

**GitHub / GitLab.** File `.mmd` yang disematkan dalam blok ` ```mermaid ` pada
Markdown akan dirender otomatis.

---

## Aturan penyuntingan

1. Nama komponen di diagram harus sama dengan ID di
   `../03_KOMPONEN_DAN_TANGGUNG_JAWAB.md` (C1–C14).
2. Nama status harus salah satu dari `SEHAT`, `DIEVAKUASI`, `TIDAK_DIKETAHUI`.
3. Jangan menambahkan komponen baru di diagram tanpa menambahkannya ke `03`
   dan `peta_komponen.csv`.
4. SVG rujukan **jangan** diedit di folder ini; ubah sumbernya di
   `../../pembelajaran_proposal/diagram/` lalu salin ulang.
