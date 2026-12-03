#!/usr/bin/env python3
"""
Gabung seluruh data baseline collector menjadi satu dataset bertanggal,
terurut global berdasarkan ts_utc (external sort - aman untuk 1 juta baris).

Keluaran (di folder merged/):
  baseline_merged.jsonl  - semua kind, terurut ts_utc, + date, date_wib, session, seq
  probe_merged.csv       - hanya kind=probe, untuk analisis deret waktu
  errors_merged.jsonl    - hanya kind=error, dipisah agar CSV tidak terkontaminasi
  manifest.json          - SHA-256 sumber, jumlah/tanggal, daftar berkas dibuang

Mengapa sort global: jitter_ms dihitung dari urutan input
(analyze_baseline.py), dan ada 3 rekaman probe yang pada data mentah mundur
hingga 2,5 detik. Sort global mengoreksi urutan tanpa mengubah isi satu baris.

Prinsip:
  - streaming + chunk sort: tidak pernah memuat seluruh data ke RAM
  - data asli hanya dibaca
  - verifikasi wajib: angka hasil harus persis sama target; kalau tidak,
    exit code 1 dan keluaran sementara dihapus

Pemakaian:
  python merge_dataset.py            # merge + verifikasi
  python merge_dataset.py --check    # verifikasi ulang keluaran yang ada
"""

import argparse
import csv
import hashlib
import heapq
import json
import os
import shutil
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:                       # Python < 3.9
    ZoneInfo = None

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
OUT = BASE / "merged"
CHUNKS = OUT / "_chunks"

CHUNK_SIZE = 150_000          # baris per chunk sort (~100 MB di RAM)

# ---- target verifikasi (dihitung dari scan sebelum merge) ------------------
TARGET_RECORDS = 1_003_981
TARGET_PROBE = 896_721
TARGET_ERROR = 14_402
TARGET_PROBE_PER_DATE = {
    "2026-11-12": 17_763,
    "2026-11-17": 120_448,
    "2026-11-18": 53_904,
    "2026-11-24": 10_751,
    "2026-11-25": 162_979,
    "2026-11-26": 127_738,
    "2026-11-27": 29_703,
    "2026-11-30": 83_313,
    "2026-12-01": 127_431,
    "2026-12-02": 121_243,
    "2026-12-03": 41_448,
}
TARGET_DISCARDED = {
    "baseline_rb1100ahx4_20261125_224217.jsonl": "0 byte",
    "baseline_rb1100ahx4_20261203_141350.jsonl": "0 byte",
    "baseline_rb1100ahx4_20261203_141424.jsonl": "0 byte",
    "baseline_rb1100ahx4_20261203_151627_p16300.jsonl": "hanya 1 rekaman error",
    "baseline_rb1100ahx4_20261203_182104_p10392.jsonl": "hanya 1 rekaman error",
}

CSV_FIELDS = ["seq", "ts_utc", "date", "date_wib", "session", "interface",
              "target", "success", "rtt_ms", "packet_loss", "sent",
              "received", "error"]


def _wib_zone():
    """Zona Asia/Jakarta. Fallback: UTC+7 tetap.

    Indonesia tidak punya DST sejak 1988, jadi UTC+7 identik dengan
    Asia/Jakarta untuk seluruh tanggal di dataset ini (Nov-Des 2026).
    """
    if ZoneInfo is not None:
        try:
            return ZoneInfo("Asia/Jakarta")
        except Exception:
            pass
    return timezone(timedelta(hours=7), name="WIB")


Z_WIB = _wib_zone()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def classify(paths):
    """Pisahkan berkas valid vs dibuang; hitung isi sekali."""
    valid, discarded, hashes = [], {}, {}
    for p in sorted(paths):
        name = p.name
        if p.stat().st_size == 0:
            discarded[name] = "0 byte"
            hashes[name] = sha256(p)
            continue
        n = err = 0
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s:
                    continue
                try:
                    r = json.loads(s)
                except json.JSONDecodeError:
                    continue
                n += 1
                err += (r.get("kind") == "error")
        if n == 0:
            discarded[name] = "0 rekaman valid"
        elif n == 1 and err == 1:
            discarded[name] = "hanya 1 rekaman error"
        else:
            valid.append(p)
        hashes[name] = sha256(p)
    return valid, discarded, hashes


def enrich(r, session):
    ts = r.get("ts_utc")
    if not ts:
        raise ValueError("rekaman tanpa ts_utc")
    d = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    r["date"] = d.date().isoformat()                 # UTC
    r["date_wib"] = d.astimezone(Z_WIB).date().isoformat()
    r["session"] = session
    return r


def write_chunks(valid):
    """Pass 1: tulis baris ter-enrich ke chunk, urutkan tiap chunk di RAM."""
    if CHUNKS.exists():
        shutil.rmtree(CHUNKS)
    CHUNKS.mkdir(parents=True, exist_ok=True)
    buf, chunk_files, n = [], [], 0

    def flush():
        if not buf:
            return
        # urutkan stabilitas: (ts, session, indeks dalam sesi)
        buf.sort(key=lambda x: (x[0], x[1], x[2]))
        idx = len(chunk_files)
        path = CHUNKS / ("chunk_%03d.jsonl" % idx)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            for _, _, _, line in buf:
                fh.write(line + "\n")
        chunk_files.append(path)
        buf.clear()

    for p in valid:
        session = p.name
        with open(p, encoding="utf-8") as fh:
            i = 0
            for line in fh:
                s = line.strip()
                if not s:
                    continue
                try:
                    r = json.loads(s)
                except json.JSONDecodeError:
                    continue
                if "ts_utc" not in r:
                    continue
                r = enrich(r, session)
                line = json.dumps(r, ensure_ascii=False, default=str)
                buf.append((r["ts_utc"], session, i, line))
                i += 1
                n += 1
                if len(buf) >= CHUNK_SIZE:
                    flush()
        flush()
    return chunk_files, n


def iter_sorted(chunk_files):
    """Pass 2: k-way merge global berdasarkan ts_utc (stabil via session)."""
    handles = []
    try:
        for path in chunk_files:
            fh = open(path, encoding="utf-8")
            handles.append(fh)
        def gen(fh):
            for line in fh:
                line = line.strip()
                if line:
                    r = json.loads(line)
                    yield (r["ts_utc"], r["session"], r)
        streams = [gen(h) for h in handles]
        for ts, session, r in heapq.merge(*streams):
            yield r
    finally:
        for fh in handles:
            fh.close()


def merge():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = sorted(DATA.glob("*.jsonl"))
    if not paths:
        raise SystemExit("tidak ada berkas di %s" % DATA)

    valid, discarded, hashes = classify(paths)
    print("berkas masuk: %d | dibuang: %d" % (len(valid), len(discarded)))
    for k, v in sorted(discarded.items()):
        print("   buang %-46s %s" % (k, v))
    if dict(sorted(discarded.items())) != TARGET_DISCARDED:
        print("PERINGATAN: daftar buang berbeda dari target")
        print("  hitung :", dict(sorted(discarded.items())))

    chunk_files, n_read = write_chunks(valid)
    print("pass 1 selesai: %d baris, %d chunk" % (n_read, len(chunk_files)))

    tmp_merged = OUT / "baseline_merged.jsonl.part"
    tmp_csv = OUT / "probe_merged.csv.part"
    tmp_err = OUT / "errors_merged.jsonl.part"

    n_all = n_probe = n_err = 0
    per_date = Counter()
    seq = 0
    last_ts = None
    inversions = 0

    with open(tmp_merged, "w", encoding="utf-8", newline="\n") as fm, \
         open(tmp_csv, "w", encoding="utf-8", newline="") as fc, \
         open(tmp_err, "w", encoding="utf-8", newline="\n") as fe:
        w = csv.DictWriter(fc, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in iter_sorted(chunk_files):
            ts = r["ts_utc"]
            if last_ts is not None:
                if ts < last_ts:
                    inversions += 1
                    raise SystemExit("ts_utc tidak ascending: %s < %s (seq %d)"
                                     % (ts, last_ts, seq))
            last_ts = ts

            kind = r.get("kind")
            r["seq"] = seq
            line = json.dumps(r, ensure_ascii=False, default=str) + "\n"
            fm.write(line)
            per_date[r["date"]] += 1
            seq += 1
            n_all += 1

            if kind == "probe":
                n_probe += 1
                # kolom probe tersimpan di r["data"] (format asli collector)
                flat = {k: r.get(k) for k in ("seq", "ts_utc", "date",
                                              "date_wib", "session")}
                d = r.get("data")
                if not isinstance(d, dict):
                    raise SystemExit("data probe bukan dict pada seq %d" % seq)
                flat.update({k: d.get(k) for k in CSV_FIELDS if k not in flat})
                w.writerow(flat)
            elif kind == "error":
                n_err += 1
                fe.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")

    for p in chunk_files:
        p.unlink()

    print("\n=== HASIL ===")
    print("  rekaman : %d" % n_all)
    print("  probe   : %d" % n_probe)
    print("  error   : %d" % n_err)
    print("  pelanggaran urutan: %d" % inversions)
    print("  seq     : 0..%d" % (seq - 1))

    # ---- verifikasi keras pada keluaran sementara ----
    probe_per_date = Counter()
    last = None
    with open(tmp_merged, encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                raise SystemExit("BARIS ROBEK pada merged")
            if last is not None and r["ts_utc"] < last:
                raise SystemExit("ts_utc tidak ascending saat verifikasi")
            last = r["ts_utc"]
            if r["kind"] == "probe":
                probe_per_date[r["date"]] += 1

    fails = []
    if n_all != TARGET_RECORDS:
        fails.append("rekaman %d != %d" % (n_all, TARGET_RECORDS))
    if n_probe != TARGET_PROBE:
        fails.append("probe %d != %d" % (n_probe, TARGET_PROBE))
    if n_err != TARGET_ERROR:
        fails.append("error %d != %d" % (n_err, TARGET_ERROR))

    # CSV: jumlah baris data + isi kolom probe wajib terisi
    with open(tmp_csv, encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        if rd.fieldnames != CSV_FIELDS:
            fails.append("header CSV %r != %r" % (rd.fieldnames, CSV_FIELDS))
        csv_n = 0
        csv_empty = 0
        for row in rd:
            csv_n += 1
            # interface/target wajib ada; rtt_ms boleh null saat packet loss
            # (gotcha README: rtt_ms bisa null walau success=true)
            if not row.get("interface") or not row.get("target"):
                csv_empty += 1
    if csv_n != TARGET_PROBE:
        fails.append("baris CSV %d != %d" % (csv_n, TARGET_PROBE))
    if csv_empty:
        fails.append("CSV punya %d baris probe kosong" % csv_empty)

    # error file: jumlahnya persis
    with open(tmp_err, encoding="utf-8") as fh:
        err_n = sum(1 for line in fh if line.strip())
    if err_n != TARGET_ERROR:
        fails.append("errors_merged %d != %d" % (err_n, TARGET_ERROR))

    if dict(probe_per_date) != TARGET_PROBE_PER_DATE:
        for d in sorted(set(probe_per_date) | set(TARGET_PROBE_PER_DATE)):
            a, b = probe_per_date.get(d), TARGET_PROBE_PER_DATE.get(d)
            if a != b:
                fails.append("probe %s: %r != %r" % (d, a, b))

    if fails:
        for f in fails:
            print("GAGAL:", f)
        for t in (tmp_merged, tmp_csv, tmp_err):
            t.unlink(missing_ok=True)
        shutil.rmtree(CHUNKS, ignore_errors=True)
        return 1

    f_merged = OUT / "baseline_merged.jsonl"
    f_csv = OUT / "probe_merged.csv"
    f_err = OUT / "errors_merged.jsonl"
    f_man = OUT / "manifest.json"
    tmp_merged.replace(f_merged)
    tmp_csv.replace(f_csv)
    tmp_err.replace(f_err)
    shutil.rmtree(CHUNKS, ignore_errors=True)

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_dir": str(DATA),
        "sorted_by": "ts_utc (external sort, chunk=%d)" % CHUNK_SIZE,
        "columns_added": ["date", "date_wib", "session", "seq"],
        "timezone": {
            "date": "UTC (konsisten ts_utc)",
            "date_wib": "Asia/Jakarta = UTC+7 (tanpa DST sejak 1988)",
        },
        "records": n_all,
        "probe": n_probe,
        "error": n_err,
        "sessions": [
            {"session": p.name, "sha256": hashes[p.name]} for p in valid
        ],
        "discarded": dict(sorted(discarded.items())),
        "probe_per_date_utc": dict(sorted(per_date.items())),
        "outputs": {
            "baseline_merged.jsonl": sha256(f_merged),
            "probe_merged.csv": sha256(f_csv),
            "errors_merged.jsonl": sha256(f_err),
        },
    }
    f_man.write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                     encoding="utf-8")

    print("\n=== VERIFIKASI LULUS ===")
    print("  rekaman %d | probe %d | error %d" % (n_all, n_probe, n_err))
    for d in sorted(probe_per_date):
        print("    %s %d" % (d, probe_per_date[d]))
    print("\nKeluaran:")
    for p in (f_merged, f_csv, f_err, f_man):
        print("  %-40s %10d byte  %s" % (p.name, p.stat().st_size, sha256(p)))
    return 0


def check_only():
    f_merged = OUT / "baseline_merged.jsonl"
    if not f_merged.exists():
        raise SystemExit("belum ada %s" % f_merged)
    n = probe = err = 0
    per_date = Counter()
    last = None
    with open(f_merged, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            ts = r["ts_utc"]
            if last and ts < last:
                raise SystemExit("ts_utc tidak ascending pada seq=%s" % r["seq"])
            last = ts
            if r["seq"] != n:
                raise SystemExit("seq tidak berurutan: %s != %s" % (r["seq"], n))
            n += 1
            if r.get("kind") == "probe":
                probe += 1
                per_date[r["date"]] += 1
            elif r.get("kind") == "error":
                err += 1
    print("rekaman %d | probe %d | error %d" % (n, probe, err))
    print("per tanggal:", dict(sorted(per_date.items())))
    if (n, probe, err) == (TARGET_RECORDS, TARGET_PROBE, TARGET_ERROR) and \
            dict(per_date) == TARGET_PROBE_PER_DATE:
        print("LULUS")
        return 0
    print("GAGAL")
    return 1


def main():
    ap = argparse.ArgumentParser(description="Gabung data baseline bertanggal")
    ap.add_argument("--check", action="store_true",
                    help="verifikasi ulang keluaran, tidak menghitung ulang")
    args = ap.parse_args()
    return check_only() if args.check else merge()


if __name__ == "__main__":
    sys.exit(main())