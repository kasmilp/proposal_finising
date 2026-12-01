#!/usr/bin/env python3
# language: Python 3.11, file: replika_gambar_probe_cusum.py, runtime: Windows/Linux.
"""
Replika gambar "Probe → CUSUM dua arah → tiga aturan" dari data Kolektor_Baseline.

Tujuan: memverifikasi provenansi gambar (panel a/b/c dengan h↓=24,5, h↑=98,
k-berurutan=5, rekaman 13 Nov 2026 05:04 WITA) terhadap file data nyata:
  Kolektor_Baseline/data/baseline_rb1100ahx4_20261113_050431.jsonl

Pipeline memakai modul yang sama dengan mesin utama (cusum_dua_arah.py):
median bergulir 900 s → buruk = hilang ATAU RTT > median + 30 ms → siklus 6 s
→ pola M=2 → LLR dari kalibrasi q0/q1 (jendela 300 siklus) → CUSUM dua arah.

Perbedaan: ambang dan k diambil dari teks gambar (bukan sapuan ARL otomatis).

Run:
  python replika_gambar_probe_cusum.py
Out:
  gambar_replika.png          — replika tiga panel
  (tabel perbandingan ke klaim gambar dicetak ke stdout)
"""
import os
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from cusum_dua_arah import (  # noqa: E402
    RollingRTT, collect_cycles, estimate_q, llr_table, llr_of, parse_ts,
    expand_paths, DEFAULT_OUT,
)
import json  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DATA = str(HERE.parent / "Kolektor_Baseline" / "data"
           / "baseline_rb1100ahx4_20261113_050431.jsonl")
IFACE = "ether1-ISP-A"          # "Starlink A" pada gambar
CYCLE = 6                       # detik
MEDIAN_WIN = 900
RTT_MARGIN = 30.0
PROBE_INTERVAL = 2              # detik (meta: probe_interval = 2.0)

# parameter yang tertulis di gambar
H_DOWN = 24.5
H_UP = 98.0                     # = 4 x h_down
K_RUN = 5

# klaim pada gambar (panel c)
KLAIM = {"k": 44, "simetris": 20, "asimetris": 2}


# ---------------------------------------------------------------------------
# 1) panel (a): sampel per 2 detik, buruk per target (aturan yang sama)
# ---------------------------------------------------------------------------
def sample_epochs(path, iface):
    med = {t: RollingRTT(MEDIAN_WIN) for t in ("1.1.1.1", "8.8.8.8")}
    epochs = defaultdict(lambda: [False, False])   # ts2 -> [bad_t1, bad_t2]
    order = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("kind") != "probe":
                continue
            d = rec.get("data")
            if not isinstance(d, dict) or d.get("interface") != iface:
                continue
            ts = parse_ts(rec.get("ts_utc"))
            if ts is None:
                continue
            t = str(d.get("target"))
            if t not in med:
                continue
            success = bool(d.get("success"))
            rtt = d.get("rtt_ms")
            try:
                rtt = float(rtt) if rtt is not None else None
            except (TypeError, ValueError):
                rtt = None
            m = med[t].median()
            if not success:
                bad = True
            elif rtt is None or m is None:
                bad = False
            else:
                bad = rtt > m + RTT_MARGIN
            if rtt is not None:
                med[t].add(ts, rtt)
            slot = int(ts // PROBE_INTERVAL) * PROBE_INTERVAL
            if slot not in epochs:
                order.append(slot)
            idx = 0 if t == "1.1.1.1" else 1
            epochs[slot][idx] = epochs[slot][idx] or bad
    return order, epochs


# ---------------------------------------------------------------------------
# 2) aturan: hitungan berturut / CUSUM simetris / CUSUM asimetris
# ---------------------------------------------------------------------------
def run_rule(llrs, link_bad, h_down=None, h_up=None, k=None):
    """Kembalikan (statuses, jumlah_perubahan_status)."""
    st = "SEHAT"
    s = 0.0
    cnt_bad = cnt_good = 0
    out = []
    for llr, bad in zip(llrs, link_bad):
        if k is not None:                       # aturan hitungan berturut
            if bad:
                cnt_bad += 1
                cnt_good = 0
            else:
                cnt_good += 1
                cnt_bad = 0
            if st == "SEHAT" and cnt_bad >= k:
                st = "DIEVAKUASI"
            elif st == "DIEVAKUASI" and cnt_good >= k:
                st = "SEHAT"
        else:                                   # CUSUM dua arah
            if st == "SEHAT":
                s = max(0.0, s + llr)
                if s >= h_down:
                    st, s = "DIEVAKUASI", 0.0
            else:
                s = max(0.0, s - llr)
                if s >= h_up:
                    st, s = "SEHAT", 0.0
        out.append(st)
    changes = sum(1 for i in range(1, len(out)) if out[i] != out[i - 1])
    return out, changes


# ---------------------------------------------------------------------------
def main():
    import argparse
    p = argparse.ArgumentParser(description="Replika gambar probe/CUSUM dua arah")
    p.add_argument("--tabel", choices=["file", "bersih"], default="file",
                   help="file = kalibrasi mesin pada file ini (jendela 300 siklus);"
                        "bersih = q0=0,0147 q1=0,4457 (jendela tanpa degradasi)")
    args = p.parse_args()

    paths = expand_paths([DATA])
    print("Memuat:", os.path.basename(paths[0]))

    t0, epochs = sample_epochs(paths[0], IFACE)
    cycles, _, _, n_probe, _ = collect_cycles(
        paths, CYCLE, MEDIAN_WIN, RTT_MARGIN, 100.0, 50.0, {IFACE})

    # deret siklus + LLR (kalibrasi ulang konsisten dengan mesin utama)
    slots = sorted(cycles[IFACE])
    seq = []
    for t in slots:
        pt = cycles[IFACE][t]
        bits = {tg: sum(v[0] for v in vals) * 2 >= len(vals)
                for tg, vals in pt.items()}
        pairs = len(bits)
        b = sum(1 for v in bits.values() if v)
        seq.append({"ts": t, "b": b, "M": pairs, "pairs": pairs,
                    "pairs_bad": b, "bad_frac": (b / pairs) if pairs else 0,
                    "heavy": any(any(v[1] for v in vals)
                                 for vals in pt.values()),
                    "link_bad": b >= 1})
    M = max(s["M"] for s in seq)
    if args.tabel == "bersih":
        q0, q1 = 0.0147, 0.4457
    else:
        q0, q1, _ = estimate_q(seq, 300)
    table = llr_table(q0, q1, M, "pola")
    llrs = [llr_of(s["b"], M, table, "pola") for s in seq]
    link_bad = [s["link_bad"] for s in seq]
    print(f"q0={q0:.4f} q1={q1:.4f} llr={{{', '.join(f'b={k}: {v:.3f}' for k, v in table.items())}}}")

    st_k, n_k = run_rule(llrs, link_bad, k=K_RUN)
    st_sym, n_sym = run_rule(llrs, link_bad, h_down=H_DOWN, h_up=H_DOWN)
    st_asy, n_asy = run_rule(llrs, link_bad, h_down=H_DOWN, h_up=H_UP)

    # statistik untuk panel (b) — aturan asimetris (jejak S↓/S↑ yang aktif)
    s_down, s_up, st_a = [], [], []
    s = 0.0
    st = "SEHAT"
    for llr in llrs:
        if st == "SEHAT":
            s = max(0.0, s + llr)
            if s >= H_DOWN:
                st, s = "DIEVAKUASI", 0.0
        else:
            s = max(0.0, s - llr)
            if s >= H_UP:
                st, s = "SEHAT", 0.0
        s_down.append(s if st == "SEHAT" else 0.0)
        s_up.append(s if st == "DIEVAKUASI" else 0.0)
        st_a.append(st)

    mins = [(s["ts"] - seq[0]["ts"]) / 60.0 for s in seq]

    print("\n=== Perbandingan terhadap klaim pada gambar ===")
    print(f"{'Aturan':22} {'klaim':>6} {'replika':>8} {'selisih':>8}")
    for name, claim, got in (("k-berurutan k=5", KLAIM["k"], n_k),
                             ("CUSUM simetris 24,5", KLAIM["simetris"], n_sym),
                             ("CUSUM asimetris 24,5/98", KLAIM["asimetris"],
                              n_asy)):
        print(f"{name:22} {claim:>6} {got:>8} {got - claim:>+8}")

    # ---- panel (a): sampel 2 detik ----
    both, one = [], []
    for t in t0:
        a, b = epochs[t]
        if a and b:
            both.append((t - t0[0]) / 60.0)
        elif a or b:
            one.append((t - t0[0]) / 60.0)

    fig, axes = plt.subplots(3, 1, figsize=(11, 8.4), sharex=True,
                             gridspec_kw={"height_ratios": [1.0, 1.3, 0.8]})
    fig.suptitle(f"Replika — Probe & CUSUM dua arah · {IFACE} · "
                 f"rekaman 13 Nov 2026 05:04 WITA · tabel {args.tabel}\n"
                 f"{os.path.basename(paths[0])} · siklus {CYCLE} s · "
                 f"q0={q0:.4f} q1={q1:.4f}", fontsize=11)

    ax = axes[0]
    ax.vlines(one, 0, 1, color="#9e9e9e", linewidth=0.7,
              label="satu target buruk")
    ax.vlines(both, 0, 1, color="#111111", linewidth=0.7,
              label="kedua target buruk")
    ax.set_ylabel("sampel probe\nburuk (2 s)")
    ax.set_yticks([])
    ax.legend(loc="upper right", fontsize=8, ncol=2)

    ax = axes[1]
    ax.plot(mins, s_down, color="#444444", lw=1.0,
            label=r"$S_\downarrow$ saat SEHAT (h$_\downarrow$ = 24,5)")
    ax.plot(mins, s_up, color="#444444", lw=1.0, ls=":",
            label=r"$S_\uparrow$ saat DIEVAKUASI (h$_\uparrow$ = 98)")
    ax.axhline(H_DOWN, color="#888888", lw=0.9, ls="--")
    ax.axhline(H_UP, color="#888888", lw=0.9, ls="--")
    ax.annotate(r"$h_\downarrow$ = 24,5", xy=(mins[-1], H_DOWN),
                xytext=(-4, -10), textcoords="offset points", ha="right",
                fontsize=8, color="#555555")
    ax.annotate(r"$h_\uparrow$ = 98", xy=(mins[-1], H_UP),
                xytext=(-4, -10), textcoords="offset points",
                ha="right", fontsize=8, color="#555555",
                va="top")
    ax.set_ylabel("statistik CUSUM")
    ax.set_ylim(0, 105)
    ax.legend(loc="upper left", fontsize=8)

    ax = axes[2]
    rows = (("k-berurutan (k = 5)", st_k, "#c62828"),
            ("CUSUM simetris (24,5)", st_sym, "#ef6c00"),
            ("CUSUM asimetris (24,5 / 98)", st_asy, "#1565c0"))
    for i, (name, sts, evak_color) in enumerate(rows):
        y = len(rows) - 1 - i
        seg_start = 0
        for j in range(1, len(sts) + 1):
            if j == len(sts) or sts[j] != sts[seg_start]:
                if sts[seg_start] == "DIEVAKUASI":
                    ax.plot([mins[seg_start], mins[j - 1]], [y, y],
                            color=evak_color, lw=5, solid_capstyle="butt")
                seg_start = j
        ax.text(mins[0] - 1.5, y, name, ha="right", va="center", fontsize=8)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([])
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel("menit sejak awal rekaman")
    ax.set_xlim(0, max((t0[-1] - t0[0]) / 60.0, mins[-1]) + 2)

    fig.tight_layout(rect=(0.06, 0, 1, 1))
    out = HERE / (f"gambar_replika_kalibrasi_{args.tabel}.png")
    fig.savefig(out, dpi=150)
    print(f"\nGambar: {out}")
    print(f"sampel 2 s: {len(t0)} slot · {len(one)} satu-buruk · "
          f"{len(both)} dua-buruk · siklus {CYCLE} s: {len(seq)}")


if __name__ == "__main__":
    main()