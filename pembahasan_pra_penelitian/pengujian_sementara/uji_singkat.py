#!/usr/bin/env python3
# language: Python 3.11, file: uji_singkat.py, runtime: Windows/Linux, stdlib + subprocess.
"""
Program pengujian sementara pra-penelitian (smoke test berjenjang).

Tujuan: memeriksa kesiapan jalur pra-penelitian dalam satu perintah SEBELUM
penelitian utama dimulai — lingkungan, data mentah, skema record, pipeline
replay CUSUM, figure proposal, dokumen proposal, dan (opsional) koneksi kolektor.

Tier:
  T1 lingkungan     python + pustaka + librouteros venv
  T2 data mentah    file kecil 13 Nov terbaca, jumlah record probe
  T3 skema probe    field wajib + tipe data (gotcha packet_loss/rtt_ms)
  T4 pipeline       replay penuh pada file kecil (calib 300) + assertion
                    metrik (E_A > E_D, F_B > F_D) + SHA deterministik
  T5 figure         build_gambar11_artikel.py → PNG 1818x2634, latar putih
  T6 dokumen        docx proposal: RM baru, gateway = 0, caption Gambar 11
  T7 koneksi        (opsional, --koneksi) collector --once --no-probe

Run:
  python uji_singkat.py              # T1–T6
  python uji_singkat.py --koneksi     # + T7 (butuh jaringan & router)
  python uji_singkat.py --cepat        # lewati T4 & T5 (yang lama)
Out:
  hasil_uji/laporan_<timestamp>.json
Exit: 0 = tidak ada FAIL (SKIP boleh) · 1 = ada FAIL
"""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent                      # pembahasan_pra_penelitian
ROOT = FOLDER.parent                      # root repo

KECIL = ROOT / "Kolektor_Baseline" / "data" / "baseline_rb1100ahx4_20261113_050431.jsonl"
MESIN = ROOT / "pembahasan_cusum_kolektor_baseline" / "cusum_dua_arah.py"
FIGUR = ROOT / "build_gambar11_artikel.py"
DOCX = ROOT / "Proposal_krm_shr_mekanisme_baru.docx"
VENV_PY = ROOT / "Kolektor_Baseline" / ".venv" / "Scripts" / "python.exe"
COLLECTOR = ROOT / "Kolektor_Baseline" / "collector.py"
OUT = HERE / "hasil_uji"

# SHA CSV replay file kecil dengan --calib 300 (sudah terverifikasi ganda-run)
SHA_KANONIK = ("363713DEBE67A40816529D4638C817778EEE1D4A01C1046863A69980530B8682")

HASIL = []


def catat(tid, nama, status, detail, detik):
    HASIL.append({"id": tid, "nama": nama, "status": status,
                  "detail": detail, "detik": round(detik, 2)})
    print(f"  [{status:4}] {tid} {nama} ({round(detik, 2)} s)")
    if status == "FAIL":
        print(f"          -> {detail}")


def jalankan(tid, nama, fn):
    t0 = time.time()
    try:
        detail = fn()
        catat(tid, nama, "PASS", detail, time.time() - t0)
    except Exception as exc:  # noqa: BLE001 — smoke test menangkap semua galat
        catat(tid, nama, "FAIL", f"{type(exc).__name__}: {exc}", time.time() - t0)


# ---------------------------------------------------------------------------
# T1 — lingkungan
# ---------------------------------------------------------------------------
def t1_lingkungan():
    assert sys.version_info >= (3, 11), f"Python {sys.version.split()[0]} < 3.11"
    for mod in ("docx", "PIL"):
        assert importlib.util.find_spec(mod), f"pustaka {mod} tidak terpasang"
    assert VENV_PY.is_file(), "venv Kolektor_Baseline tidak ada"
    pkg = list((ROOT / "Kolektor_Baseline" / ".venv" / "Lib" / "site-packages")
               .glob("librouteros*"))
    assert pkg, "librouteros tidak terpasang di venv"
    return {"python": sys.version.split()[0], "librouteros": pkg[0].name}


# ---------------------------------------------------------------------------
# T2 — data mentah
# ---------------------------------------------------------------------------
def t2_data():
    assert KECIL.is_file(), f"data tidak ada: {KECIL.name}"
    baris = probe = 0
    kinds = set()
    with open(KECIL, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            baris += 1
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as exc:
                raise AssertionError(f"baris {baris} JSON rusak: {exc}") from None
            kinds.add(rec.get("kind"))
            if rec.get("kind") == "probe":
                probe += 1
    assert probe > 10_000, f"record probe hanya {probe}"
    assert "probe" in kinds and "meta" in kinds
    return {"baris": baris, "probe": probe, "kind": sorted(k for k in kinds if k),
            "MB": round(KECIL.stat().st_size / 1e6, 1)}


# ---------------------------------------------------------------------------
# T3 — skema probe
# ---------------------------------------------------------------------------
def t3_skema():
    diperiksa = 0
    with open(KECIL, encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("kind") != "probe":
                continue
            d = rec["data"]
            assert isinstance(d.get("interface"), str) and d["interface"]
            assert isinstance(d.get("target"), str) and d["target"]
            assert isinstance(d.get("success"), bool)
            assert d.get("rtt_ms") is None or isinstance(d.get("rtt_ms"), float)
            loss = str(d.get("packet_loss", "0") or "0")
            float(loss)  # gotcha: bertipe string — wajib konversi aman
            datetime.fromisoformat(rec["ts_utc"].replace("Z", "+00:00"))
            diperiksa += 1
            if diperiksa >= 50:
                break
    assert diperiksa >= 50, f"hanya {diperiksa} record probe teruji"
    return {"record diperiksa": diperiksa, "field": ["interface", "target",
            "success", "rtt_ms", "packet_loss", "ts_utc"]}


# ---------------------------------------------------------------------------
# T4 — pipeline replay penuh
# ---------------------------------------------------------------------------
def t4_pipeline():
    OUT.mkdir(exist_ok=True)
    ring = OUT / f"{KECIL.stem}_ringkasan.json"
    csv = OUT / f"{KECIL.stem}_per_siklus.csv"
    for p in (ring, csv):
        if p.exists():
            p.unlink()
    proc = subprocess.run(
        [sys.executable, str(MESIN), "--data", str(KECIL), "--calib", "300",
         "--out", str(OUT)],
        capture_output=True, text=True, timeout=300, encoding="utf-8",
        errors="replace")
    assert proc.returncode == 0, f"mesin gagal: {proc.stderr[-400:]}"
    rk = json.loads(ring.read_text(encoding="utf-8"))
    m = rk["metrik_agregat"]
    assert m["A"]["E"] > m["D"]["E"], "E_A harus > E_D (D wajib menang)"
    assert m["B"]["F_per_jam"] > m["D"]["F_per_jam"], "F_B harus > F_D"
    assert rk["durasi_jam"] > 0 and rk["probe"]["terbaca"] > 0
    sha = hashlib.sha256(csv.read_bytes()).hexdigest().upper()
    assert sha == SHA_KANONIK, f"SHA melenceng: {sha[:16]}"
    return {"durasi_jam": rk["durasi_jam"],
            "E": {k: m[k]["E"] for k in "ABCD"},
            "F/jam": {k: m[k]["F_per_jam"] for k in "BCD"},
            "sha": sha[:16]}


# ---------------------------------------------------------------------------
# T5 — figure proposal
# ---------------------------------------------------------------------------
def t5_figure():
    proc = subprocess.run([sys.executable, str(FIGUR)], capture_output=True,
                          text=True, timeout=180, encoding="utf-8",
                          errors="replace")
    assert proc.returncode == 0, f"builder gagal: {proc.stderr[-400:]}"
    png = ROOT / "gambar11_flowchart_artikel.png"
    assert png.is_file(), "PNG hasil build tidak ada"
    from PIL import Image
    im = Image.open(png).convert("L")
    assert im.size == (1818, 2634), f"ukuran {im.size} != (1818, 2634)"
    ratio = im.size[0] / im.size[1]
    assert abs(ratio - 909 / 1317) < 1e-6, "rasio tidak sama dengan extent docx"
    hist = im.histogram()
    putih = hist[255] / (im.size[0] * im.size[1])
    assert putih > 0.85, f"latar putih hanya {putih:.1%} (harus artikel ilmiah)"
    return {"ukuran": im.size, "latar_putih": f"{putih:.1%}"}


# ---------------------------------------------------------------------------
# T6 — dokumen proposal
# ---------------------------------------------------------------------------
def t6_dokumen():
    import docx
    d = docx.Document(str(DOCX))
    blob_par = [p.text for p in d.paragraphs]
    assert any(t.startswith("Bagaimana memodifikasi keputusan")
               for t in blob_par), "RM baru tidak ada"
    assert not any(t.startswith("Bagaimana merancang lapisan keputusan")
                   for t in blob_par), "RM lama masih ada"
    gw = sum(1 for t in blob_par if "gateway uji" in t.lower())
    gw += sum(1 for tb in d.tables for row in tb.rows for c in row.cells
              if "gateway uji" in c.text.lower())
    assert gw == 0, f"sisa 'gateway uji': {gw}"
    assert any(t.strip().startswith("Gambar 11. Main flowchart")
               for t in blob_par), "caption Gambar 11 tidak ada"
    return {"paragraf": len(d.paragraphs), "gateway_uji": gw,
            "rm_baru": True, "caption": "Gambar 11"}


# ---------------------------------------------------------------------------
# T7 — koneksi kolektor (opsional)
# ---------------------------------------------------------------------------
def t7_koneksi():
    assert VENV_PY.is_file(), "venv python tidak ada"
    sebelum = set((ROOT / "Kolektor_Baseline" / "data").glob("*.jsonl"))
    proc = subprocess.run(
        [str(VENV_PY), str(COLLECTOR), "--once", "--no-probe"],
        capture_output=True, text=True, timeout=120, encoding="utf-8",
        errors="replace", cwd=str(ROOT / "Kolektor_Baseline"))
    assert proc.returncode == 0, f"collector gagal: {proc.stdout[-300:]}{proc.stderr[-300:]}"
    sesudah = set((ROOT / "Kolektor_Baseline" / "data").glob("*.jsonl"))
    baru = sesudah - sebelum
    assert baru, "snapshot baru tidak tertulis"
    return {"snapshot_baru": [p.name for p in baru],
            "stdout": proc.stdout.strip().splitlines()[-1][:90]}


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Pengujian sementara pra-penelitian")
    ap.add_argument("--koneksi", action="store_true",
                    help="jalankan juga T7 (collector --once, butuh jaringan)")
    ap.add_argument("--cepat", action="store_true",
                    help="lewati T4 (pipeline) & T5 (figure)")
    args = ap.parse_args()

    print("=== PENGUJIAN SEMENTARA PRA-PENELITIAN ===")
    print(f"waktu: {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    print(f"python: {sys.version.split()[0]} · root: {ROOT}\n")

    print("Tier 1–3: lingkungan, data, skema")
    jalankan("T1", "lingkungan & pustaka", t1_lingkungan)
    jalankan("T2", "data mentah (file 13 Nov)", t2_data)
    jalankan("T3", "skema record probe", t3_skema)

    if args.cepat:
        catat("T4", "pipeline replay", "SKIP", "--cepat", 0)
        catat("T5", "figure Gambar 11", "SKIP", "--cepat", 0)
    else:
        print("\nTier 4–5: pipeline & figure (±30–60 dtk)")
        jalankan("T4", "replay CUSUM penuh + SHA", t4_pipeline)
        jalankan("T5", "figure artikel ilmiah", t5_figure)

    print("\nTier 6: dokumen")
    jalankan("T6", "docx proposal (RM/gateway/Gambar 11)", t6_dokumen)

    if args.koneksi:
        print("\nTier 7: koneksi kolektor (read-only)")
        jalankan("T7", "collector --once --no-probe", t7_koneksi)
    else:
        catat("T7", "koneksi kolektor", "SKIP", "tanpa --koneksi", 0)

    # ringkasan + laporan
    fails = [h for h in HASIL if h["status"] == "FAIL"]
    print(f"\nRINGKASAN: {sum(1 for h in HASIL if h['status'] == 'PASS')} PASS · "
          f"{sum(1 for h in HASIL if h['status'] == 'SKIP')} SKIP · "
          f"{len(fails)} FAIL")

    OUT.mkdir(exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    laporan = OUT / f"laporan_{ts}.json"
    laporan.write_text(json.dumps({
        "waktu_utc": ts,
        "argumen": vars(args),
        "python": sys.version.split()[0],
        "hasil": HASIL,
        "ringkasan": {
            "pass": sum(1 for h in HASIL if h["status"] == "PASS"),
            "skip": sum(1 for h in HASIL if h["status"] == "SKIP"),
            "fail": len(fails),
        },
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Laporan: {laporan}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()