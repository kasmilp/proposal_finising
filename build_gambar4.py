#!/usr/bin/env python3
# language: Python 3.11, file: build_gambar4.py, runtime: Windows/Linux, dependency: matplotlib.
"""
Perbandingan tiga aturan histeresis (k-berturut, CUSUM simetris, CUSUM asimetris 4x)
pada seluruh data pengamatan nyata ketiga jalur WAN (13 November – 3 Desember 2026):
  - Starlink A (ether1-ISP-A) -> G/gambar4_perbandingan_histeresis.png
  - Starlink B (ether2-ISP-B) -> G/gambar4_starlink_b_perbandingan_histeresis.png
  - Fiber Optic / FO (ether3-ISP-C) -> G/gambar4_fo_perbandingan_histeresis.png

100% direproduksi dari dataset gabungan pengamatan nyata pada repositori:
  Kolektor_Baseline/merged/probe_merged.csv (19 sesi, 11 hari pengamatan,
  13 November 2026 04:43 WITA s.d. 3 Desember 2026 23:10 WITA, ~105,8 jam efektif).

Pipeline sesuai Subbab 2.5.3 proposal:
  Δt = 6 s, jendela median W = 900 s, buruk = loss atau RTT > med_W + 30 ms,
  kalibrasi q0(11) per jalur dari seluruh siklus bersih (mengeluarkan +-30 s
  di sekitar siklus berat, penghalusan Laplace), LLR dua nilai dengan p1 = 0,25.

Run:
  python build_gambar4.py
"""
import csv
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "pembahasan_cusum_kolektor_baseline"))
from cusum_dua_arah import RollingRTT, parse_ts  # noqa: E402

matplotlib.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
matplotlib.rcParams["font.family"] = "sans-serif"

CSV_PATH = ROOT / "Kolektor_Baseline" / "merged" / "probe_merged.csv"
OUT_DIR = ROOT / "G"

LINKS = [
    ("ether1-ISP-A", "Starlink A", "gambar4_perbandingan_histeresis.png", 12.0),
    ("ether2-ISP-B", "Starlink B", "gambar4_starlink_b_perbandingan_histeresis.png", 12.0),
    ("ether3-ISP-C", "Fiber Optic (FO)", "gambar4_fo_perbandingan_histeresis.png", 12.0),
]

CYCLE_SEC = 6.0
MEDIAN_WIN = 900.0
RTT_MARGIN = 30.0
HEAVY_MARGIN = 100.0
P1 = 0.25
RATIO = 4.0
K_RUN = 3
WITA = timezone(timedelta(hours=8))

BULAN_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}


def fmt_tgl_id(ts):
    dt = datetime.fromtimestamp(ts, WITA)
    return f"{dt.day} {BULAN_ID[dt.month]} {dt.year}"


def load_all_links():
    wanted = {iface for iface, _, _, _ in LINKS}
    med = {
        iface: {t: RollingRTT(MEDIAN_WIN) for t in ("1.1.1.1", "8.8.8.8")}
        for iface in wanted
    }
    sessions = {iface: defaultdict(list) for iface in wanted}

    with open(CSV_PATH, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            iface = row["interface"]
            if iface not in wanted:
                continue
            ts = parse_ts(row["ts_utc"])
            if ts is None:
                continue
            tg = row["target"]
            if tg not in med[iface]:
                continue
            succ = row["success"].lower() in ("true", "1", "yes")
            rtt_s = row["rtt_ms"]
            rtt = float(rtt_s) if rtt_s not in ("", None) else None
            m = med[iface][tg].median()
            if not succ:
                bad = True
            elif rtt is None or m is None:
                bad = False
            else:
                bad = rtt > m + RTT_MARGIN
            if rtt is not None:
                med[iface][tg].add(ts, rtt)
            heavy = (not succ) or (rtt is not None and m is not None and rtt > m + HEAVY_MARGIN)
            sessions[iface][row["session"]].append((ts, tg, bad, heavy))

    results = {}
    for iface in wanted:
        sdict = sessions[iface]
        ordered = sorted(sdict, key=lambda s: sdict[s][0][0])
        first_ts = sdict[ordered[0]][0][0]
        last_ts = sdict[ordered[-1]][-1][0]

        seq_by_sess = {}
        all_seq = []
        cum_sec = 0.0
        for sess in ordered:
            cy = defaultdict(lambda: defaultdict(list))
            for ts, tg, bad, heavy in sdict[sess]:
                slot = int(ts // CYCLE_SEC) * int(CYCLE_SEC)
                cy[slot][tg].append((bad, heavy))
            slots = sorted(cy)
            s_seq = []
            for idx_sl, sl in enumerate(slots):
                pt = cy[sl]
                if "1.1.1.1" in pt and "8.8.8.8" in pt:
                    b1 = sum(v[0] for v in pt["1.1.1.1"]) * 2 >= len(pt["1.1.1.1"])
                    b2 = sum(v[0] for v in pt["8.8.8.8"]) * 2 >= len(pt["8.8.8.8"])
                    heavy = any(v[1] for vals in pt.values() for v in vals)
                    pat = f"{int(b1)}{int(b2)}"
                    if idx_sl > 0:
                        dt = sl - slots[idx_sl - 1]
                        cum_sec += dt if dt <= 60.0 else CYCLE_SEC
                    rec = (cum_sec / 3600.0, pat, int(b1) + int(b2), heavy, sess)
                    s_seq.append(rec)
                    all_seq.append(rec)
            seq_by_sess[sess] = s_seq
            cum_sec += CYCLE_SEC

        pat_counts = defaultdict(int)
        n_clean = 0
        for s_seq in seq_by_sess.values():
            heavy_idx = {i for i, x in enumerate(s_seq) if x[3]}
            for i, (_, pat, _, _, _) in enumerate(s_seq):
                if any((i + d) in heavy_idx for d in range(-5, 6)):
                    continue
                pat_counts[pat] += 1
                n_clean += 1

        q0_4 = {k: (pat_counts[k] + 1) / (n_clean + 4) for k in ("00", "10", "01", "11")}
        results[iface] = (all_seq, seq_by_sess, q0_4, n_clean, first_ts, last_ts, cum_sec / 3600.0, len(ordered))
    return results


def run_rules(all_seq, l11, loth, h_down, h_up):
    st_k, st_sym, st_asy = [], [], []
    s_down_trace, s_up_trace = [], []
    n_k = n_sym = n_asy = 0
    cur_sess = None

    for _, pat, b, _, sess in all_seq:
        if sess != cur_sess:
            cur_sess = sess
            k_st, cb, cg = "SEHAT", 0, 0
            sym_st, sym_s = "SEHAT", 0.0
            asy_st, asy_s = "SEHAT", 0.0

        prev_k = k_st
        if b >= 1:
            cb += 1
            cg = 0
        else:
            cg += 1
            cb = 0
        if k_st == "SEHAT" and cb >= K_RUN:
            k_st = "DIEVAKUASI"
        elif k_st == "DIEVAKUASI" and cg >= K_RUN:
            k_st = "SEHAT"
        if k_st != prev_k:
            n_k += 1
        st_k.append(k_st)

        l = l11 if pat == "11" else loth

        prev_sym = sym_st
        if sym_st == "SEHAT":
            sym_s = max(0.0, sym_s + l)
            if sym_s >= h_down:
                sym_st, sym_s = "DIEVAKUASI", 0.0
        else:
            sym_s = max(0.0, sym_s - l)
            if sym_s >= h_down:
                sym_st, sym_s = "SEHAT", 0.0
        if sym_st != prev_sym:
            n_sym += 1
        st_sym.append(sym_st)

        prev_asy = asy_st
        if asy_st == "SEHAT":
            asy_s = max(0.0, asy_s + l)
            s_down_trace.append(asy_s)
            s_up_trace.append(float("nan"))
            if asy_s >= h_down:
                asy_st, asy_s = "DIEVAKUASI", 0.0
        else:
            asy_s = max(0.0, asy_s - l)
            s_down_trace.append(float("nan"))
            s_up_trace.append(asy_s)
            if asy_s >= h_up:
                asy_st, asy_s = "SEHAT", 0.0
        if asy_st != prev_asy:
            n_asy += 1
        st_asy.append(asy_st)

    return st_k, n_k, st_sym, n_sym, st_asy, n_asy, s_down_trace, s_up_trace


def plot_evac_bars(ax, hrs, states, y_center, bar_h=0.58):
    ax.axhline(y_center, color="#E0E0E0", lw=0.8, zorder=1)
    seg_start = 0
    dt_h = CYCLE_SEC / 3600.0
    for j in range(1, len(states) + 1):
        if j == len(states) or states[j] != states[seg_start]:
            if states[seg_start] == "DIEVAKUASI":
                x0 = hrs[seg_start]
                x1 = hrs[j - 1] + dt_h
                w = max(x1 - x0, 0.28)
                ax.broken_barh([(x0, w)], (y_center - bar_h / 2, bar_h),
                               facecolors="#000000", edgecolors="none", zorder=2)
            seg_start = j


def render_link(label, out_name, data, h_down):
    all_seq, seq_by_sess, q0_4, n_clean, first_ts, last_ts, total_hr, n_sess = data
    h_up = h_down * RATIO
    l11 = math.log(1.0 - P1 + P1 / q0_4["11"])
    loth = math.log(1.0 - P1)

    # Empirical FA/hr on clean cycles
    fa = 0
    for s_seq in seq_by_sess.values():
        hidx = {i for i, x in enumerate(s_seq) if x[3]}
        s = 0.0
        for i, (_, pat, _, _, _) in enumerate(s_seq):
            if any((i + d) in hidx for d in range(-5, 6)):
                s = 0.0
                continue
            s = max(0.0, s + (l11 if pat == "11" else loth))
            if s >= h_down:
                fa += 1
                s = 0.0
    fa_hr = fa / (n_clean * CYCLE_SEC / 3600.0)

    st_k, n_k, st_sym, n_sym, st_asy, n_asy, s_down, s_up = run_rules(all_seq, l11, loth, h_down, h_up)

    hrs = [x[0] for x in all_seq]
    both_x = [hrs[i] for i, x in enumerate(all_seq) if x[2] == 2]
    one_x = [hrs[i] for i, x in enumerate(all_seq) if x[2] == 1]

    tgl_awal = fmt_tgl_id(first_ts)
    tgl_akhir = fmt_tgl_id(last_ts)
    jam_str = f"{total_hr:.1f}".replace(".", ",")

    fig, axes = plt.subplots(
        3, 1, figsize=(9.0, 6.0), sharex=True,
        gridspec_kw={"height_ratios": [0.85, 1.55, 1.15], "hspace": 0.34},
    )
    fig.patch.set_facecolor("white")

    ax0 = axes[0]
    ax0.vlines(one_x, 0.0, 0.50, color="#9E9E9E", lw=0.45, alpha=0.85, zorder=2)
    ax0.vlines(both_x, 0.0, 1.00, color="#000000", lw=0.60, zorder=3)
    ax0.set_ylim(0.0, 1.08)
    ax0.set_yticks([])
    ax0.spines["top"].set_visible(False)
    ax0.spines["right"].set_visible(False)
    ax0.set_title(
        f"(a) Sampel probe buruk jalur {label} (hitam: kedua target buruk; abu-abu: satu target)",
        loc="left", fontsize=10.3, pad=6,
    )

    ax1 = axes[1]
    ax1.axhline(h_down, color="#666666", lw=0.9, ls=":", zorder=1)
    ax1.axhline(h_up, color="#666666", lw=0.9, ls=":", zorder=1)
    ax1.plot(hrs, s_down, color="#000000", lw=0.85,
             label=f"S↓ saat SEHAT (ambang h↓ = {h_down:.0f})")
    ax1.plot(hrs, s_up, color="#666666", lw=0.85, ls="--",
             label=f"S↑ saat DIEVAKUASI (ambang h↑ = {h_up:.0f})")
    ax1.set_ylabel("statistik (nat)", fontsize=10.3)
    ax1.set_ylim(0.0, h_up * 1.28)
    ax1.set_yticks([0, h_down, h_down * 2, h_up])
    ax1.set_yticklabels(["0", f"{h_down:.0f}", f"{h_down*2:.0f}", f"{h_up:.0f}"], fontsize=10)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", frameon=False, ncol=2, fontsize=9.4,
               bbox_to_anchor=(0.01, 1.00))
    ax1.set_title(
        "(b) Statistik CUSUM dua arah yang aktif, ambang asimetris h↑ = 4h↓",
        loc="left", fontsize=10.3, pad=6,
    )

    ax2 = axes[2]
    rows = [
        (2, f"k-berturut (k = {K_RUN})", st_k, n_k),
        (1, "CUSUM simetris", st_sym, n_sym),
        (0, "CUSUM asimetris", st_asy, n_asy),
    ]
    for y, _, states, cnt in rows:
        plot_evac_bars(ax2, hrs, states, y)
        ax2.text(total_hr + 1.8, y, f"{cnt} perubahan", va="center", ha="left", fontsize=9.8)

    ax2.set_yticks([0, 1, 2])
    ax2.set_yticklabels(["CUSUM asimetris", "CUSUM simetris", f"k-berturut (k = {K_RUN})"], fontsize=10)
    ax2.set_ylim(-0.55, 2.55)
    ax2.set_xlim(0, total_hr + 1.0)
    ax2.set_xticks([0, 20, 40, 60, 80, 100])
    ax2.tick_params(axis="x", labelsize=10)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_title(
        "(c) Periode jalur dievakuasi (hitam) menurut tiga aturan",
        loc="left", fontsize=10.3, pad=6,
    )
    ax2.set_xlabel(
        f"akumulasi waktu pengamatan (jam): {tgl_awal} s.d. {tgl_akhir} (total {jam_str} jam efektif, {n_sess} sesi)",
        fontsize=9.8, labelpad=6,
    )

    fig.subplots_adjust(left=0.18, right=0.84, top=0.94, bottom=0.11)
    out_path = OUT_DIR / out_name
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)

    print(
        f"[{label}] -> {out_path.name} | {total_hr:.2f}h ({n_sess} sesi) | "
        f"q0(11)={q0_4['11']:.5f} l(11)={l11:.3f} | h={h_down:.0f}/{h_up:.0f} (FA/h={fa_hr:.2f}) | "
        f"k=3:{n_k} ({n_k/total_hr:.2f}/h) | sym:{n_sym} ({n_sym/total_hr:.2f}/h) | asy:{n_asy} ({n_asy/total_hr:.2f}/h)"
    )


def main():
    all_data = load_all_links()
    for iface, label, out_name, h_down in LINKS:
        render_link(label, out_name, all_data[iface], h_down)


if __name__ == "__main__":
    main()
