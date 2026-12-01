#!/usr/bin/env python3
# language: Python 3.11, file: cusum_dua_arah.py, runtime: Windows/Linux, stdlib only.
"""
Pengolahan data Kolektor_Baseline dengan CUSUM dua arah.

Membaca JSONL hasil `Kolektor_Baseline/collector.py`, lalu:
  1. memfilter record `probe` (dan `interface` untuk bobot E/U),
  2. membinerisasi tiap sampel memakai median RTT bergulir
     (buruk = paket hilang ATAU RTT > median + margin),
  3. mengagregasi ke siklus Δt dan membentuk pola y dari M target per jalur,
  4. mengkalibrasi model observasi (q0 normal, q1 siklus berat) menjadi LLR,
  5. menjalankan CUSUM dua arah S↓/S↑ dengan ambang asimetris h↓/h↑;
     h↓ dipilih lewat sapuan ARL pada jendela kalibrasi,
  6. membandingkan empat kebijakan (A statis, B k-sampel, C simetris,
     D asimetris) pada siklus yang sama — replay deterministik,
  7. menghitung metrik E, U, F, tunda deteksi, dan alarm palsu,
  8. menulis CSV per-siklus + JSON ringkasan.

Run:
  python cusum_dua_arah.py --data ../Kolektor_Baseline/data/baseline_rb1100ahx4_20261113_050431.jsonl
  python cusum_dua_arah.py --data ../Kolektor_Baseline/data --cycle 6 --asym 4
Out:
  hasil/<stem>_per_siklus.csv
  hasil/<stem>_ringkasan.json

Gotcha terukur (dari file nyata):
  - File terbesar 143 MB; parser memakai streaming per baris, tidak memuat
    seluruh record ke memori (hanya probe + ujung counter interface).
  - `/ping` RouterOS mencatat `packet_loss` sebagai string ("0", "100") dan
    `rtt_ms` bisa null walau sukses tangani sebelum dipakai.
  - Counter `rx-byte/tx-byte` reset saat reboot; bobot dihitung dari delta
    pertama→terakhir yang masih monotonik per antarmuka.
  - Probe terkirim berurutan antar interface (bukan serentak); agregasi per
    siklus Δt ≥ 3× probe_interval mencegah bias urutan.
"""
import argparse
import bisect
import csv
import glob
import json
import math
import os
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_OUT = Path(__file__).resolve().parent / "hasil"

POLICIES = ("A", "B", "C", "D")
POLICY_NAMES = {
    "A": "PCC statis (selalu SEHAT)",
    "B": "Histeresis k-sampel-berturut",
    "C": "CUSUM dua arah simetris (h = h)",
    "D": "CUSUM dua arah asimetris (hup = asym*hdown) - usulan",
}


# ---------------------------------------------------------------------------
# Utilitas dasar (konsisten dengan analyze_baseline.py)
# ---------------------------------------------------------------------------
def parse_ts(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def iso(epoch):
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat()


def percentile(values, p):
    if not values:
        return None
    data = sorted(values)
    if len(data) == 1:
        return data[0]
    rank = (len(data) - 1) * p
    lo, hi = math.floor(rank), math.ceil(rank)
    if lo == hi:
        return data[lo]
    return data[lo] + (data[hi] - data[lo]) * (rank - lo)


def expand_paths(specs):
    paths = []
    for spec in specs:
        if os.path.isdir(spec):
            paths.extend(sorted(glob.glob(os.path.join(spec, "*.jsonl"))))
        else:
            paths.extend(sorted(glob.glob(spec)) or [spec])
    paths = [p for p in paths if os.path.isfile(p)]
    if not paths:
        raise SystemExit(f"Tidak ada file cocok: {specs}")
    return paths


# ---------------------------------------------------------------------------
# Median RTT bergulir per (interface, target)
# ---------------------------------------------------------------------------
class RollingRTT:
    """Median RTT pada jendela `window_s` belakang, tanpa numpy."""

    def __init__(self, window_s):
        self.window_s = window_s
        self.stamps = deque()      # (ts, rtt) urut waktu
        self.sorted_vals = []      # nilai terurut sinkron dengan stamps

    def _prune(self, now):
        limit = now - self.window_s
        while self.stamps and self.stamps[0][0] < limit:
            _, val = self.stamps.popleft()
            i = bisect.bisect_left(self.sorted_vals, val)
            if i < len(self.sorted_vals) and self.sorted_vals[i] == val:
                del self.sorted_vals[i]

    def add(self, ts, rtt):
        self._prune(ts)
        self.stamps.append((ts, rtt))
        bisect.insort(self.sorted_vals, rtt)

    def median(self):
        return percentile(self.sorted_vals, 0.50)


# ---------------------------------------------------------------------------
# Pembersih: streaming record -> siklus biner per interface
# ---------------------------------------------------------------------------
def collect_cycles(paths, cycle_s, median_window_s, rtt_margin_ms,
                   heavy_rtt_ms, heavy_loss_pct, interfaces_filter):
    medians = defaultdict(lambda: RollingRTT(median_window_s))
    # cycles[iface][cycle_ts][target] -> [(bad, heavy), ...]
    cycles = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    first_iface, last_iface = {}, {}
    probe_count = probe_kept = 0

    for path in paths:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                kind = rec.get("kind")
                data = rec.get("data")
                if kind == "probe" and isinstance(data, dict):
                    probe_count += 1
                    iface = data.get("interface")
                    if interfaces_filter and iface not in interfaces_filter:
                        continue
                    ts = parse_ts(rec.get("ts_utc"))
                    if ts is None:
                        continue
                    target = str(data.get("target"))
                    success = bool(data.get("success"))
                    try:
                        loss = float(str(data.get("packet_loss", "0") or "0"))
                    except (TypeError, ValueError):
                        loss = 100.0 if not success else 0.0
                    rtt = data.get("rtt_ms")
                    try:
                        rtt = float(rtt) if rtt is not None else None
                    except (TypeError, ValueError):
                        rtt = None

                    med = medians[(iface, target)].median()
                    # aturan buruk (proposal 1.2.1): hilang paket ATAU
                    # RTT > median bergulir + margin
                    if not success:
                        bad = True
                    elif rtt is None:
                        bad = False       # sukses tanpa RTT: netral
                    elif med is None:
                        bad = False       # jendela masih kosong: netral
                    else:
                        bad = rtt > med + rtt_margin_ms
                    # penanda degradasi berat (untuk estimasi q1)
                    if not success or loss >= heavy_loss_pct:
                        heavy = True
                    elif rtt is not None and med is not None:
                        heavy = rtt > med + heavy_rtt_ms
                    else:
                        heavy = False
                    if rtt is not None:
                        medians[(iface, target)].add(ts, rtt)

                    slot = int(ts // cycle_s) * cycle_s
                    cycles[iface][slot][target].append((bad, heavy))
                    probe_kept += 1
                elif kind == "interface" and isinstance(data, list):
                    ts = parse_ts(rec.get("ts_utc"))
                    if ts is None:
                        continue
                    for item in data:
                        name = item.get("name")
                        if interfaces_filter and name not in interfaces_filter:
                            continue
                        try:
                            rx = int(str(item.get("rx-byte", "0")))
                            tx = int(str(item.get("tx-byte", "0")))
                        except ValueError:
                            continue
                        if name not in first_iface:
                            first_iface[name] = (ts, rx, tx)
                        last_iface[name] = (ts, rx, tx)
    return cycles, first_iface, last_iface, probe_count, probe_kept


def byte_shares(first_iface, last_iface):
    """Pangsa byte (rx+tx) per interface sebagai bobot nominal w_l."""
    deltas = {}
    for name, (t0, r0, x0) in first_iface.items():
        t1, r1, x1 = last_iface.get(name, (t0, r0, x0))
        if t1 <= t0:
            continue
        dr, dx = r1 - r0, x1 - x0
        if dr < 0 or dx < 0:          # counter reset (reboot) -> lewati
            continue
        deltas[name] = dr + dx
    total = sum(deltas.values())
    if total <= 0:
        return {}
    return {k: v / total for k, v in deltas.items()}


# ---------------------------------------------------------------------------
# Model observasi: pola -> LLR
# ---------------------------------------------------------------------------
def bern_part(b, q, M):
    """log P(pola dengan b dari M bit buruk | model Bernoulli(q))."""
    q = min(max(q, 1e-9), 1 - 1e-9)
    return b * math.log(q) + (M - b) * math.log(1 - q)


def estimate_q(seq, calib_n):
    """q0 dari jendela kalibrasi; q1 dari siklus berat (heavy)."""
    calib = seq[:calib_n] if calib_n > 0 else seq[:1]
    pairs_calib = sum(s["pairs"] for s in calib)
    bad_calib = sum(s["pairs_bad"] for s in calib)
    q0 = (bad_calib / pairs_calib) if pairs_calib else 0.5

    heavy = [s for s in seq if s["heavy"]]
    if len(heavy) >= 5:
        pairs_h = sum(s["pairs"] for s in heavy)
        bad_h = sum(s["pairs_bad"] for s in heavy)
        q1 = bad_h / pairs_h if pairs_h else 1.0
    else:
        # fallback: decile terburuk dari fraksi buruk
        ordered = sorted(seq, key=lambda s: s["bad_frac"], reverse=True)
        top = ordered[: max(1, len(seq) // 10)]
        q1 = sum(s["bad_frac"] for s in top) / len(top)
    q1 = min(0.99, max(q1, q0 + 0.05))   # penjaga pemisahan mode
    q0 = min(q0, 0.95)
    return q0, q1, len(heavy)


def llr_table(q0, q1, M, mode):
    """b -> LLR (mode 'pola'), atau dua nilai (mode 'dua')."""
    if mode == "dua":
        return {"11": bern_part(M, q1, M) - bern_part(M, q0, M),
                "lainnya": bern_part(max(M - 1, 0), q1, M)
                - bern_part(max(M - 1, 0), q0, M)}
    return {b: bern_part(b, q1, M) - bern_part(b, q0, M)
            for b in range(0, M + 1)}


def llr_of(b, M, table, mode):
    if mode == "dua":
        return table["11"] if b >= M else table["lainnya"]
    return table[b]


# ---------------------------------------------------------------------------
# Sapuan ARL pada jendela kalibrasi
# ---------------------------------------------------------------------------
def sweep_h_down(llrs, candidates, target_arl):
    best, results = None, []
    for h in candidates:
        s, run, runs = 0.0, 0, []
        for x in llrs:
            s = max(0.0, s + x)
            run += 1
            if s >= h:
                runs.append(run)
                s, run = 0.0, 0
        arl = (sum(runs) / len(runs)) if runs else float("inf")
        results.append({"h": h,
                        "arl": None if math.isinf(arl) else round(arl, 1),
                        "alarms": len(runs)})
        if arl >= target_arl and best is None:
            best = h
    if best is None:
        best = max(candidates)
    return best, results


# ---------------------------------------------------------------------------
# Simulasi kebijakan
# ---------------------------------------------------------------------------
def run_policies(seq, h_down, h_up, k_samples):
    """Status per siklus untuk kebijakan A/B/C/D + jejak statistik C/D."""
    out = {p: [] for p in POLICIES}
    traces = {p: {"s_down": [], "s_up": [], "transisi": []}
              for p in ("C", "D")}
    sd_c = su_c = sd_d = su_d = 0.0
    st_c = st_d = "SEHAT"
    cnt_bad = cnt_good = 0
    st_b = "SEHAT"

    for i, s in enumerate(seq):
        llr = s["llr"]

        out["A"].append("SEHAT")

        if s["link_bad"]:
            cnt_bad += 1
            cnt_good = 0
        else:
            cnt_good += 1
            cnt_bad = 0
        if st_b == "SEHAT" and cnt_bad >= k_samples:
            st_b = "DIEVAKUASI"
        elif st_b == "DIEVAKUASI" and cnt_good >= k_samples:
            st_b = "SEHAT"
        out["B"].append(st_b)

        if st_c == "SEHAT":
            sd_c = max(0.0, sd_c + llr)
            if sd_c >= h_down:
                st_c = "DIEVAKUASI"
                traces["C"]["transisi"].append((i, st_c))
                sd_c = su_c = 0.0
        else:
            su_c = max(0.0, su_c - llr)
            if su_c >= h_down:
                st_c = "SEHAT"
                traces["C"]["transisi"].append((i, st_c))
                sd_c = su_c = 0.0
        traces["C"]["s_down"].append(sd_c)
        traces["C"]["s_up"].append(su_c)
        out["C"].append(st_c)

        if st_d == "SEHAT":
            sd_d = max(0.0, sd_d + llr)
            if sd_d >= h_down:
                st_d = "DIEVAKUASI"
                traces["D"]["transisi"].append((i, st_d))
                sd_d = su_d = 0.0
        else:
            su_d = max(0.0, su_d - llr)
            if su_d >= h_up:
                st_d = "SEHAT"
                traces["D"]["transisi"].append((i, st_d))
                sd_d = su_d = 0.0
        traces["D"]["s_down"].append(sd_d)
        traces["D"]["s_up"].append(su_d)
        out["D"].append(st_d)

    return out, traces


def episodes(link_bad, ep_min):
    """Run buruk >= ep_min siklus -> episode (start, end)."""
    eps, start = [], None
    for i, bad in enumerate(link_bad):
        if bad and start is None:
            start = i
        elif not bad and start is not None:
            if i - start >= ep_min:
                eps.append((start, i - 1))
            start = None
    if start is not None and len(link_bad) - start >= ep_min:
        eps.append((start, len(link_bad) - 1))
    return eps


def policy_metrics(statuses, link_bad, enters, eps, hours, cycle_s):
    """enters: indeks siklus transisi masuk DIEVAKUASI."""
    n = len(statuses)
    if n == 0 or hours <= 0:
        return {"E_raw": 0, "U_raw": 0, "n": n}
    false_alarms = sum(1 for i in enters
                       if not any(a <= i <= b for a, b in eps))
    delays, missed = [], 0
    for a, b in eps:
        hit = next((i for i in enters if a <= i <= b), None)
        if hit is None:
            missed += 1
        else:
            delays.append((hit - a) * cycle_s)
    return {
        "E_raw": sum(1 for st, bad in zip(statuses, link_bad)
                     if st == "SEHAT" and bad),
        "U_raw": sum(1 for st, bad in zip(statuses, link_bad)
                     if st == "DIEVAKUASI" and not bad),
        "n": n,
        "transisi": len(enters),
        "alarm_palsu": false_alarms,
        "episode": len(eps),
        "episode_terdeteksi": len(eps) - missed,
        "tunda_rata2_detik": round(sum(delays) / len(delays), 1)
        if delays else None,
        "F_per_jam": round(len(enters) / hours, 3),
    }


def enters_from(statuses):
    """Indeks siklus transisi masuk DIEVAKUASI (dari status apa pun)."""
    return [i for i in range(1, len(statuses))
            if statuses[i] == "DIEVAKUASI" and statuses[i - 1] != "DIEVAKUASI"]


# ---------------------------------------------------------------------------
# Pipeline utama
# ---------------------------------------------------------------------------
def process(args):
    paths = expand_paths(args.data)
    ifaces_filter = set(args.interfaces.split(",")) if args.interfaces else None
    cycle_s = args.cycle

    print(f"Memuat {len(paths)} file JSONL ...")
    cycles, first_iface, last_iface, n_probe, n_kept = collect_cycles(
        paths, cycle_s, args.median_window, args.rtt_margin,
        args.heavy_rtt_margin, args.heavy_loss, ifaces_filter)
    if not cycles:
        raise SystemExit("Tidak ada record probe pada data tersebut.")
    total_cycles = sum(len(v) for v in cycles.values())
    print(f"probe terbaca: {n_probe} · terpakai: {n_kept} · siklus: {total_cycles}")

    weights_all = byte_shares(first_iface, last_iface)
    # bobot hanya antarmuka objek probe (jalur WAN), ternormalisasi ke 1.0
    weights = {k: v for k, v in weights_all.items() if k in cycles}
    w_sum = sum(weights.values())
    if w_sum > 0:
        weights = {k: v / w_sum for k, v in weights.items()}
    summary = {
        "file": [os.path.basename(p) for p in paths],
        "parameter": {
            "cycle_s": cycle_s,
            "median_window_s": args.median_window,
            "rtt_margin_ms": args.rtt_margin,
            "heavy_rtt_margin_ms": args.heavy_rtt_margin,
            "heavy_loss_pct": args.heavy_loss,
            "calib_cycles": args.calib,
            "target_arl_cycles": args.target_arl,
            "asym": args.asym,
            "k_samples": args.k,
            "ep_min": args.ep_min,
            "llr_mode": args.llr_mode,
        },
        "probe": {"terbaca": n_probe, "terpakai": n_kept},
        "bobot_byte": {k: round(v, 4) for k, v in weights.items()} or None,
        "antarmuka": {},
    }
    all_rows = []
    agg = {p: {"E_num": 0.0, "U_num": 0.0, "w_den": 0.0, "transisi": 0,
               "alarm_palsu": 0, "episode": 0, "terdeteksi": 0,
               "tunda_sum": 0.0}
           for p in POLICIES}
    t_first = t_last = None

    for iface in sorted(cycles):
        slots = sorted(cycles[iface])
        seq = []
        for t in slots:
            per_target = cycles[iface][t]
            bits, heavies = {}, {}
            for tg, vals in per_target.items():
                bits[tg] = sum(v[0] for v in vals) * 2 >= len(vals)
                heavies[tg] = any(v[1] for v in vals)
            pairs = len(bits)
            b = sum(1 for v in bits.values() if v)
            seq.append({
                "ts": t, "b": b, "M": pairs, "pairs": pairs,
                "pairs_bad": b,
                "bad_frac": (b / pairs) if pairs else 0.0,
                "heavy": any(heavies.values()),
                "link_bad": b >= 1,
            })
        M = max(s["M"] for s in seq)
        if len(seq) < max(10, args.calib // 2):
            print(f"  {iface}: {len(seq)} siklus — dilewati (terlalu pendek)")
            continue

        q0, q1, n_heavy = estimate_q(seq, args.calib)
        table = llr_table(q0, q1, M, args.llr_mode)
        for s in seq:
            s["llr"] = llr_of(s["b"], M, table, args.llr_mode)

        calib_llrs = [s["llr"] for s in seq[:args.calib]]
        candidates = [round(0.5 * i, 2) for i in range(2, 121)]  # 1 .. 60
        h_down, sweep = sweep_h_down(calib_llrs, candidates, args.target_arl)
        h_up = round(args.asym * h_down, 2)

        statuses, traces = run_policies(seq, h_down, h_up, args.k)
        link_bad = [s["link_bad"] for s in seq]
        eps = episodes(link_bad, args.ep_min)
        hours = (seq[-1]["ts"] - seq[0]["ts"]) / 3600.0
        w = weights.get(iface)
        w_eff = w if w is not None else 1.0 / max(1, len(cycles))

        pol_metrics = {}
        for p in POLICIES:
            if p in traces:
                enters = [i for i, st in traces[p]["transisi"]
                          if st == "DIEVAKUASI"]
            else:
                enters = enters_from(statuses[p])
            pol_metrics[p] = policy_metrics(statuses[p], link_bad, enters,
                                            eps, hours, cycle_s)
            a = agg[p]
            m = pol_metrics[p]
            a["E_num"] += w_eff * m["E_raw"]
            a["U_num"] += w_eff * m["U_raw"]
            a["w_den"] += w_eff * m["n"]
            a["transisi"] += m["transisi"]
            a["alarm_palsu"] += m["alarm_palsu"]
            a["episode"] += m["episode"]
            a["terdeteksi"] += m["episode_terdeteksi"]
            if m["tunda_rata2_detik"] is not None:
                a["tunda_sum"] += m["tunda_rata2_detik"] * m["episode_terdeteksi"]

        summary["antarmuka"][iface] = {
            "siklus": len(seq),
            "rentang": [iso(seq[0]["ts"]), iso(seq[-1]["ts"])],
            "M_target": M,
            "siklus_berat": n_heavy,
            "model_observasi": {
                "q0": round(q0, 4), "q1": round(q1, 4),
                "llr": ({k: round(v, 3) for k, v in table.items()}
                        if args.llr_mode == "dua"
                        else {f"b={k}": round(v, 3)
                              for k, v in table.items()}),
            },
            "ambang": {
                "h_down": h_down, "h_up": h_up,
                "arl_terukur": next((r["arl"] for r in sweep
                                      if r["h"] == h_down), None),
                "sapuan": sweep[:12],
            },
            "episode": len(eps),
            "metrik": pol_metrics,
            "bobot_byte": round(w, 4) if w is not None else None,
        }

        for i, s in enumerate(seq):
            all_rows.append({
                "ts_utc": iso(s["ts"]),
                "interface": iface,
                "M": s["M"],
                "b": s["b"],
                "buruk": int(s["link_bad"]),
                "llr": round(s["llr"], 4),
                "S_down_D": round(traces["D"]["s_down"][i], 4),
                "S_up_D": round(traces["D"]["s_up"][i], 4),
                "status_D": statuses["D"][i],
                "status_C": statuses["C"][i],
                "status_B": statuses["B"][i],
                "status_A": statuses["A"][i],
            })
        if t_first is None:
            t_first = seq[0]["ts"]
        t_last = seq[-1]["ts"]

    if not summary["antarmuka"]:
        raise SystemExit("Tidak ada antarmuka dengan siklus cukup.")

    hours_total = (t_last - t_first) / 3600.0 if t_last and t_first else 0.0
    agg_out = {}
    for p, a in agg.items():
        agg_out[p] = {
            "nama": POLICY_NAMES[p],
            "E": round(a["E_num"] / a["w_den"], 5) if a["w_den"] else None,
            "U": round(a["U_num"] / a["w_den"], 5) if a["w_den"] else None,
            "F_per_jam": round(a["transisi"] / hours_total, 2)
            if hours_total > 0 else None,
            "transisi": a["transisi"],
            "alarm_palsu": a["alarm_palsu"],
            "episode": a["episode"],
            "episode_terdeteksi": a["terdeteksi"],
            "tunda_rata2_detik": round(a["tunda_sum"] / a["terdeteksi"], 1)
            if a["terdeteksi"] else None,
        }
    summary["metrik_agregat"] = agg_out
    summary["durasi_jam"] = round(hours_total, 2)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(paths[0]).stem
    if len(paths) > 1:
        stem = f"{stem}_+{len(paths) - 1}"
    csv_path = out_dir / f"{stem}_per_siklus.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)
    json_path = out_dir / f"{stem}_ringkasan.json"
    with json_path.open("w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)

    print(f"\nCSV   : {csv_path}")
    print(f"JSON  : {json_path}")
    print(f"Durasi: {hours_total:.2f} jam · siklus {cycle_s} s")
    print(f"Bobot : {summary['bobot_byte'] or 'seragam (counter tak tersedia)'}")
    print("\nMetrik agregat (semua antarmuka, masukan identik = replay):")
    print(f"{'Kebijakan':46} {'E':>9} {'U':>9} {'F/jam':>7} {'trans':>6} "
          f"{'alarm':>6} {'tunda':>7}")
    for p in POLICIES:
        m = agg_out[p]
        print(f"{m['nama'][:46]:46} {str(m['E']):>9} {str(m['U']):>9} "
              f"{str(m['F_per_jam']):>7} {str(m['transisi']):>6} "
              f"{str(m['alarm_palsu']):>6} "
              f"{str(m['tunda_rata2_detik']):>7}")
    for iface, blk in summary["antarmuka"].items():
        mo, am = blk["model_observasi"], blk["ambang"]
        print(f"\n[{iface}] q0={mo['q0']} q1={mo['q1']} · "
              f"h_down={am['h_down']} h_up={am['h_up']} · "
              f"ARL={am['arl_terukur']} · {blk['siklus']} siklus · "
              f"{blk['episode']} episode · bobot={blk['bobot_byte']}")
    return summary


def main():
    ap = argparse.ArgumentParser(
        description="Pengolahan data Kolektor_Baseline dengan CUSUM dua arah")
    ap.add_argument("--data", nargs="+", required=True,
                    help="file JSONL / folder / glob")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="folder keluaran")
    ap.add_argument("--cycle", type=int, default=6,
                    help="detik per siklus (default 6 = 3x probe_interval)")
    ap.add_argument("--median-window", type=int, default=900,
                    help="jendela median RTT bergulir (detik)")
    ap.add_argument("--rtt-margin", type=float, default=30.0,
                    help="margin ms di atas median -> buruk (proposal 1.2.1)")
    ap.add_argument("--heavy-rtt-margin", type=float, default=100.0,
                    help="margin ms penanda degradasi berat (estimasi q1)")
    ap.add_argument("--heavy-loss", type=float, default=50.0,
                    help="loss % penanda degradasi berat")
    ap.add_argument("--calib", type=int, default=600,
                    help="siklus awal untuk kalibrasi q0 & sapuan ARL")
    ap.add_argument("--target-arl", type=float, default=1440,
                    help="ARL target alarm palsu (siklus)")
    ap.add_argument("--asym", type=float, default=4.0,
                    help="rasio h_up/h_down (studi pendahuluan: 4x)")
    ap.add_argument("--k", type=int, default=3,
                    help="k kebijakan B (k-sampel berturut)")
    ap.add_argument("--ep-min", type=int, default=3,
                    help="panjang minimum siklus agar dihitung episode")
    ap.add_argument("--llr-mode", choices=("pola", "dua"), default="pola",
                    help="'pola' = LLR per b (0..M); 'dua' = l(11)/l(lainnya)")
    ap.add_argument("--interfaces", default=None,
                    help="filter interface, mis. ether1-ISP-A,ether2-ISP-B")
    args = ap.parse_args()
    process(args)


if __name__ == "__main__":
    main()