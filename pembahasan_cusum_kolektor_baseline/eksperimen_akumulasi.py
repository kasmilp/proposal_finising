#!/usr/bin/env python3
# language: Python 3.11, file: eksperimen_akumulasi.py, runtime: Windows/Linux.
"""
Eksperimen provenansi gambar: tingkat akumulasi mana yang mereproduksi klaim
pada gambar (k=5 -> 44 perubahan · CUSUM simetris 24,5 -> 20 · asimetris
24,5/98 -> 2) pada file baseline_rb1100ahx4_20261113_050431.jsonl?

Kandidat:
  slot 2 s   : akumulasi per epoch probe (M sampel target tiap 2 detik)
  siklus 6 s : akumulasi per siklus (mesin utama cusum_dua_arah.py)

Buruk per sampel memakai aturan identik dengan mesin utama: success=false
ATAU rtt > median bergulir 900 s + 30 ms. LLR memakai kalibrasi q0/q1 hasil
run utama pada file ini (0,1541 / 0,4643).

Run: python eksperimen_akumulasi.py
"""
import bisect
import json
import sys
from collections import defaultdict, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cusum_dua_arah import parse_ts, bern_part  # noqa: E402

DATA = str(HERE.parent / "Kolektor_Baseline" / "data"
           / "baseline_rb1100ahx4_20261113_050431.jsonl")
IFACE = "ether1-ISP-A"
Q0, Q1, M = 0.1541, 0.4643, 2
H_DOWN, H_UP, K = 24.5, 98.0, 5
KLAIM = {"k": 44, "sym": 20, "asy": 2}

LLR = {b: bern_part(b, Q1, M) - bern_part(b, Q0, M) for b in range(M + 1)}


def count_changes(states):
    return sum(1 for i in range(1, len(states)) if states[i] != states[i - 1])


def rule_cusum(llrs, h_down, h_up):
    st, s, out = "SEHAT", 0.0, []
    for x in llrs:
        if st == "SEHAT":
            s = max(0.0, s + x)
            if s >= h_down:
                st, s = "DIEVAKUASI", 0.0
        else:
            s = max(0.0, s - x)
            if s >= h_up:
                st, s = "SEHAT", 0.0
        out.append(st)
    return out


def rule_k(bad, k):
    st, cb, cg, out = "SEHAT", 0, 0, []
    for b in bad:
        if b:
            cb += 1
            cg = 0
        else:
            cg += 1
            cb = 0
        if st == "SEHAT" and cb >= k:
            st = "DIEVAKUASI"
        elif st == "DIEVAKUASI" and cg >= k:
            st = "SEHAT"
        out.append(st)
    return out


def build_slots():
    """Daftar slot 2 s + b_slot (0/1/2 target buruk) dengan aturan buruk
    identik mesin utama (median bergulir 900 s + margin 30 ms)."""
    times = defaultdict(deque)     # target -> deque[(ts, rtt)]
    vals = defaultdict(list)       # target -> sorted rtt
    per_slot = defaultdict(lambda: [False, False])

    with open(DATA, encoding="utf-8") as fh:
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
            if not isinstance(d, dict) or d.get("interface") != IFACE:
                continue
            ts = parse_ts(rec.get("ts_utc"))
            if ts is None:
                continue
            t = str(d.get("target"))
            if t not in ("1.1.1.1", "8.8.8.8"):
                continue
            idx = 0 if t == "1.1.1.1" else 1
            success = bool(d.get("success"))
            rtt = d.get("rtt_ms")
            try:
                rtt = float(rtt) if rtt is not None else None
            except (TypeError, ValueError):
                rtt = None

            # median jendela belakang 900 s (belum termasuk sampel ini)
            while times[t] and times[t][0][0] < ts - 900:
                _, v = times[t].popleft()
                i = bisect.bisect_left(vals[t], v)
                if i < len(vals[t]) and vals[t][i] == v:
                    del vals[t][i]
            med = None
            if vals[t]:
                n = len(vals[t])
                med = (vals[t][n // 2] if n % 2
                       else (vals[t][n // 2 - 1] + vals[t][n // 2]) / 2)

            if not success:
                bad = True
            elif rtt is None or med is None:
                bad = False
            else:
                bad = rtt > med + 30.0
            if rtt is not None:
                times[t].append((ts, rtt))
                bisect.insort(vals[t], rtt)

            slot = int(ts // 2) * 2
            per_slot[slot][idx] = per_slot[slot][idx] or bad

    order = sorted(per_slot)
    b_slot = [int(per_slot[s][0]) + int(per_slot[s][1]) for s in order]
    return order, b_slot


def main():
    order, b_slot = build_slots()
    bad_slot = [b >= 1 for b in b_slot]
    llr_slot = [LLR[b] for b in b_slot]

    # agregasi 6 detik (pendekatan b_siklus = max dari 3 slot berturut —
    # batas atas; mesin utama memakai mayoritas per target, angka mendekati)
    b_cycle = [max(b_slot[i:i + 3]) for i in range(0, len(b_slot), 3)]
    bad_cycle = [b >= 1 for b in b_cycle]
    llr_cycle = [LLR[b] for b in b_cycle]

    # siklus mayoritas-per-target persis seperti mesin utama
    from cusum_dua_arah import collect_cycles, estimate_q, llr_table, llr_of
    cycles, _, _, _, _ = collect_cycles([DATA], 6, 900, 30.0, 100.0, 50.0,
                                        {IFACE})
    seq = []
    for t in sorted(cycles[IFACE]):
        pt = cycles[IFACE][t]
        bits = {tg: sum(v[0] for v in vals) * 2 >= len(vals)
                for tg, vals in pt.items()}
        pairs = len(bits)
        b = sum(1 for v in bits.values() if v)
        seq.append({"b": b, "M": pairs, "pairs": pairs, "pairs_bad": b,
                    "bad_frac": (b / pairs) if pairs else 0,
                    "heavy": any(any(v[1] for v in vals)
                                 for vals in pt.values()),
                    "link_bad": b >= 1})
    M_maj = max(s["M"] for s in seq)
    bad_maj = [s["link_bad"] for s in seq]

    span_min = (order[-1] - order[0]) / 60.0
    print(f"slot 2 s: {len(b_slot)} · rentang {span_min:.1f} menit · "
          f"slot buruk {sum(bad_slot)} ({100 * sum(bad_slot) / len(bad_slot):.1f}%)")
    print(f"siklus 6 s (max): {len(b_cycle)} · buruk {sum(bad_cycle)}")
    print(f"siklus 6 s (mayoritas, mesin): {len(seq)} · buruk {sum(bad_maj)}")
    print(f"klaim gambar: k={KLAIM['k']} · simetris={KLAIM['sym']} · "
          f"asimetris={KLAIM['asy']}\n")

    # ---- tabel LLR kandidat ----
    q0b, q1b, _ = estimate_q(seq, 300)
    tables = {
        f"file ini calib300 ({q0b:.4f}/{q1b:.4f})": llr_table(q0b, q1b, 2, "pola"),
        "kalibrasi bersih (0,0147/0,4457)": llr_table(0.0147, 0.4457, 2, "pola"),
        "kalibrasi bersih (0,0013/0,9765)": llr_table(0.0013, 0.9765, 2, "pola"),
    }

    series = {
        "slot 2 s": ([LLR[b] for b in b_slot], bad_slot),
        "siklus max": ([LLR[b] for b in b_cycle], bad_cycle),
    }

    print("=== CUSUM: perubahan status (klaim: simetris 20 · asimetris 2) ===")
    hdr = f"{'tabel LLR':38} {'tingkat':12} {'sim':>5} {'asy':>5}"
    print(hdr)
    for tname, tab in tables.items():
        for sname, (bseries, _) in series.items():
            llrs = [tab[b] for b in
                    (b_slot if sname == "slot 2 s" else b_cycle)]
            sym = count_changes(rule_cusum(llrs, H_DOWN, H_DOWN))
            asy = count_changes(rule_cusum(llrs, H_DOWN, H_UP))
            mark_s = "v" if sym == KLAIM["sym"] else " "
            mark_a = "v" if asy == KLAIM["asy"] else " "
            print(f"{tname:38} {sname:12} {sym:>4}{mark_s} {asy:>4}{mark_a}")

    print("\n=== hitungan berturut k=5 (klaim 44) ===")
    for sname, bad in (("slot 2 s", bad_slot), ("siklus max", bad_cycle),
                       ("siklus mayoritas (mesin)", bad_maj)):
        n = count_changes(rule_k(bad, K))
        print(f"{sname:26} {n:>5} {'v' if n == KLAIM['k'] else 'x'}")

    print("\n=== k grid pada slot (2 s) ===")
    for k in (3, 4, 5):
        for nm, bad in (("b>=1", bad_slot),
                        ("b>=2", [b >= 2 for b in b_slot])):
            print(f"k={k} {nm}: {count_changes(rule_k(bad, k)):>4}")


if __name__ == "__main__":
    main()