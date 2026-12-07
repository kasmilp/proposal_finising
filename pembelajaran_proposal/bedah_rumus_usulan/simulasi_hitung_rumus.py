# -*- coding: utf-8 -*-
r"""Skrip Verifikasi Hitung Manual Seluruh Rumus Usulan (R1–R9).

Menjalankan seluruh formulasi pada `proposal_baru.docx` (Subbab 2.5.3–2.5.6 & 2.7.1)
terhadap data mentah riil `data_mentah_sampel.csv` (ether1-ISP-A, 13 Nov 2026)
serta Tabel 5–6 proposal, sehingga setiap angka pada modul belajar 00–05 dapat
diverifikasi ulang secara deterministik.

Run:
    .\.venv\Scripts\python.exe pembelajaran_proposal/bedah_rumus_usulan/simulasi_hitung_rumus.py
"""
import csv
import math
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE, "data_mentah_sampel.csv")

# Median jendela W=900 s tepat sebelum siklus 1 (dihitung dari 95 sampel 1.1.1.1 & 94 sampel 8.8.8.8 riil)
MED_1111 = 45.530
MED_8888 = 59.163
THRESH_DELTA = 30.0

# Tabel 5 proposal_baru.docx (kalibrasi q0 19 sesi, ~106 jam efektif)
TABEL_5 = {
    "LEO (Starlink A)": {"00": 0.98557, "10": 0.00384, "01": 0.00386, "11": 0.00674},
    "LEO (Starlink B)": {"00": 0.98645, "10": 0.00391, "01": 0.00359, "11": 0.00606},
    "FO":               {"00": 0.99627, "10": 0.00263, "01": 0.00105, "11": 0.00005},
}
P1 = 0.25
DT = 6.0
H_REF = 12.0


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def verify_tabel5_tabel6():
    section("1. VERIFIKASI R2, R3, R5 — TABEL 5 -> TABEL 6 (proposal_baru.docx)")
    print(f"Parameter acuan proposal: p1 = {P1}, h_ref = {H_REF}, dt = {DT} s\n")
    hdr = f"{'Jalur':<18} {'q1(11)':>8} {'l(11)':>7} {'l(lain)':>8} {'D_down':>7} {'D_up':>7} {'tau_ev(s)':>10} {'tau_pul(s)':>11} {'rasio':>6}"
    print(hdr)
    print("-" * len(hdr))
    for name, q0 in TABEL_5.items():
        q1 = {y: (P1 + (1 - P1) * p if y == "11" else (1 - P1) * p) for y, p in q0.items()}
        l11 = math.log(q1["11"] / q0["11"])
        l_other = math.log(1 - P1)
        d_down = sum(q1[y] * math.log(q1[y] / q0[y]) for y in q0)
        d_up = sum(q0[y] * math.log(q0[y] / q1[y]) for y in q0)
        tau_ev = (H_REF / d_down) * DT
        tau_up = (H_REF / d_up) * DT
        print(
            f"{name:<18} {q1['11']:8.5f} {l11:7.2f} {l_other:8.3f} "
            f"{d_down:7.2f} {d_up:7.2f} {tau_ev:10.1f} {tau_up:11.1f} {tau_up/tau_ev:5.1f}x"
        )


def verify_raw_trace():
    section("2. TELUSUR DATA MENTAH RIIL (R1 -> R2 -> R3 -> R4 -> R9)")
    with open(CSV_PATH, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # Kelompokkan per siklus (2 baris per siklus: 1.1.1.1 & 8.8.8.8)
    by_cyc = {}
    for r in rows:
        c = int(r["siklus"])
        by_cyc.setdefault(c, {})[r["target"]] = r

    # LLR Starlink A (Tabel 6 proposal)
    q0_sla = TABEL_5["LEO (Starlink A)"]
    l11 = math.log((P1 + (1 - P1) * q0_sla["11"]) / q0_sla["11"])  # ~3.633
    l_other = math.log(1 - P1)  # ~-0.2877

    # Simulasi CUSUM asimetris (h_down = 12.0, h_up = 24.0 untuk ilustrasi) vs k-sampel (k=3)
    h_down = 12.0
    h_up = 24.0
    s_down = 0.0
    s_up = 0.0
    status_d = "SEHAT"
    trans_d = 0

    status_b = "SEHAT"
    run_bad_b = 0
    run_good_b = 0
    trans_b = 0

    e_raw_a = u_raw_a = 0
    e_raw_b = u_raw_b = 0
    e_raw_d = u_raw_d = 0

    print(f"Median baseline: 1.1.1.1 = {MED_1111:.3f} ms (batas > {MED_1111+30:.3f} ms) | "
          f"8.8.8.8 = {MED_8888:.3f} ms (batas > {MED_8888+30:.3f} ms)")
    print(f"LLR Starlink A: l(11) = +{l11:.3f}, l(lainnya) = {l_other:.3f} | h_down = {h_down}, h_up = {h_up}\n")
    print(f"{'k':>2} {'UTC':>8} {'RTT_1':>7} {'RTT_2':>7} {'y':>3} {'LLR':>7} {'S_dn':>6} {'S_up':>6} {'Status_D':>10} {'Status_B':>10}")
    print("-" * 80)

    n_cyc = len(by_cyc)
    for k in sorted(by_cyc):
        r1_row = by_cyc[k]["1.1.1.1"]
        r2_row = by_cyc[k]["8.8.8.8"]
        ts = r1_row["ts_utc"][11:19]
        r1 = float(r1_row["rtt_ms"]) if r1_row["success"] == "True" and r1_row["rtt_ms"] else None
        r2 = float(r2_row["rtt_ms"]) if r2_row["success"] == "True" and r2_row["rtt_ms"] else None

        b1 = 1 if (r1 is None or (r1 - MED_1111) > THRESH_DELTA) else 0
        b2 = 1 if (r2 is None or (r2 - MED_8888) > THRESH_DELTA) else 0
        y = f"{b1}{b2}"
        link_bad = 1 if (b1 == 1 or b2 == 1) else 0
        llr = l11 if y == "11" else l_other

        # Hitung metrik E/U memakai status sebelum/pada siklus (konvensi evaluasi: status setelah keputusan siklus k)
        # Update CUSUM D
        ev_note = ""
        if status_d == "SEHAT":
            s_down = max(0.0, s_down + llr)
            if s_down >= h_down:
                status_d = "DIEVAKUASI"
                trans_d += 1
                ev_note = " <- EVAKUASI (reset)"
                s_down_disp = s_down
                s_down = 0.0
                s_up = 0.0
            else:
                s_down_disp = s_down
            s_up_disp = s_up
        else:
            s_up = max(0.0, s_up - llr)
            s_down_disp = s_down
            s_up_disp = s_up
            if s_up >= h_up:
                status_d = "SEHAT"
                trans_d += 1
                ev_note = " <- PULIH (reset)"
                s_down = 0.0
                s_up = 0.0

        # Update k-sampel B (k=3)
        if status_b == "SEHAT":
            run_bad_b = run_bad_b + 1 if link_bad else 0
            if run_bad_b >= 3:
                status_b = "DIEVAKUASI"
                trans_b += 1
                run_bad_b = 0
        else:
            run_good_b = run_good_b + 1 if not link_bad else 0
            if run_good_b >= 3:
                status_b = "SEHAT"
                trans_b += 1
                run_good_b = 0

        # Metrik E/U pada siklus k
        if link_bad:
            e_raw_a += 1
            if status_b == "SEHAT":
                e_raw_b += 1
            if status_d == "SEHAT":
                e_raw_d += 1
        else:
            if status_b == "DIEVAKUASI":
                u_raw_b += 1
            if status_d == "DIEVAKUASI":
                u_raw_d += 1

        print(
            f"{k:2d} {ts:>8} {r1:7.2f} {r2:7.2f} {y:>3} {llr:+7.3f} "
            f"{s_down_disp:6.2f} {s_up_disp:6.2f} {status_d:>10} {status_b:>10}{ev_note}"
        )

    dur_h = (n_cyc * DT) / 3600.0
    print(f"\nRingkasan Metrik pada jendela 30 siklus (durasi operasional {n_cyc*DT:.0f} s = {dur_h:.4f} jam):")
    print(f"  A (PCC Statis)     : E = {e_raw_a}/{n_cyc} ({e_raw_a/n_cyc*100:.2f}%), U = {u_raw_a}/{n_cyc} ({u_raw_a/n_cyc*100:.2f}%), transisi = 0")
    print(f"  B (k-sampel k=3)   : E = {e_raw_b}/{n_cyc} ({e_raw_b/n_cyc*100:.2f}%), U = {u_raw_b}/{n_cyc} ({u_raw_b/n_cyc*100:.2f}%), transisi = {trans_b}")
    print(f"  D (CUSUM Asim.)    : E = {e_raw_d}/{n_cyc} ({e_raw_d/n_cyc*100:.2f}%), U = {u_raw_d}/{n_cyc} ({u_raw_d/n_cyc*100:.2f}%), transisi = {trans_d}")


def verify_adaptive_threshold():
    section("3. VERIFIKASI R6 & R7 — HUKUM LITTLE, HEADROOM H(t), beta(H), h_down*, h_up*")
    # Parameter ilustratif realistis untuk RT/RW Net Desa Waeura (FO=82 Mbps, SL-A=100 Mbps, SL-B=100 Mbps)
    # Kapasitas agregat sehat awal C_sehat = 282 Mbps; Starlink A berkapasitas c_i = 100 Mbps, bobot w_i = 1/3
    K_aktif = 3600.0        # stok koneksi aktif di conntrack (RT/RW Net ~150-200 klien aktif)
    lam = 45.0              # laju koneksi baru: 45 koneksi/detik
    L = K_aktif / lam       # Hukum Little -> 80 detik
    G = 120.0               # sisa durasi degradasi rata-rata: 120 detik
    e_min_lg = min(L, G)    # pendekatan ilustrasi: 80 detik

    c_i = 100.0             # kapasitas Starlink A (Mbps)
    w_i = 1.0 / 3.0         # pangsa koneksi nominal (1/3)
    d_down = 0.71           # Tabel 6 Starlink A (nat/siklus)
    d_up = 0.26             # Tabel 6 Starlink A (nat/siklus)
    tau_fp = 276.0          # durasi rata-rata evakuasi palsu ~ tunda pulih (s)
    tau_ev = 101.0          # jendela paparan sebelum evakuasi ulang ~ tunda evakuasi (s)
    nu_down = 1.0 / 1800.0  # laju episode degradasi ~ 2 kali/jam (1/1800 per detik)
    nu_up = 1.0 / 1800.0
    beta_0 = 0.40           # skala konversi satuan kapasitas-detik <-> koneksi-detik
    eps_h = 0.05            # konstanta pengaman agar penyebut tetap > 0 saat H -> 0
    h_min, h_max = 6.0, 48.0

    print(f"Hukum Little: K = {K_aktif:.0f} koneksi, lambda = {lam:.1f} koneksi/s -> L = K/lambda = {L:.1f} detik")
    print(f"Parameter Starlink A: c_i = {c_i:.0f} Mbps, w_i = 1/3, D_dn = {d_down}, D_up = {d_up}, beta_0 = {beta_0}, eps_H = {eps_h}\n")

    scenarios = [
        ("Jam Normal (Headroom Longgar)",  282.0,  85.0),
        ("Jam Ramai (Headroom Sedang)",    282.0, 150.0),
        ("Jam Sibuk Puncak (174 Mbps)",    282.0, 174.0),
        ("Jam Sibuk + 1 SL Mati (Kritis)", 182.0, 174.0),
    ]
    print(f"{'Skenario':<32} {'C_sehat':>7} {'B(t)':>6} {'H(t)':>6} {'beta(H)':>8} {'h_dn_raw':>9} {'h_up_raw':>9} {'h_dn*':>7} {'h_up*':>7} {'Rasio':>6}")
    print("-" * 106)
    for lbl, c_sehat, beban in scenarios:
        H = max(0.0, (c_sehat - beban) / c_sehat)
        beta_h = beta_0 / (H + eps_h)
        num_dn = beta_h * c_i * tau_fp * d_down
        den_dn = nu_down * (DT ** 2) * lam * w_i * e_min_lg
        h_dn_raw = math.log(num_dn / den_dn)

        num_up = lam * w_i * tau_ev * e_min_lg * d_up
        den_up = nu_up * (DT ** 2) * beta_h * c_i
        h_up_raw = math.log(num_up / den_up)

        h_dn = min(h_max, max(h_min, h_dn_raw))
        h_up = min(h_max, max(h_min, h_up_raw))
        print(
            f"{lbl:<32} {c_sehat:7.0f} {beban:6.0f} {H:6.3f} {beta_h:8.3f} "
            f"{h_dn_raw:9.2f} {h_up_raw:9.2f} {h_dn:7.2f} {h_up:7.2f} {h_up/h_dn:5.2f}x"
        )


def verify_minimal_remap():
    section("4. VERIFIKASI R8 — PETA AKSI SRLG & MINIMAL-REMAP (N=3 dan N=6)")
    # N = 3 nominal 1:1:1
    m_prev = ["FO", "SL-A", "SL-B"]
    m_new = ["FO", "FO", "SL-B"]
    changed = sum(1 for a, b in zip(m_prev, m_new) if a != b)
    print(f"N = 3 | Awal: {m_prev} -> SL-A DIEVAKUASI -> Baru: {m_new} | Berubah = {changed}/3 bucket")

    # N = 6 nominal 2:2:2 (FO, SL-A, SL-B)
    m6_prev = ["FO", "FO", "SL-A", "SL-A", "SL-B", "SL-B"]
    # Kasus 1: SL-A dievakuasi -> porsi SL-A (2 bucket) dialihkan ke FO (bukan ke SL-B karena SRLG!)
    m6_new_sla = ["FO", "FO", "FO", "FO", "SL-B", "SL-B"]
    chg_sla = sum(1 for a, b in zip(m6_prev, m6_new_sla) if a != b)
    # Kasus 2: FO dievakuasi -> porsi FO (2 bucket) dibagi merata ke SL-A dan SL-B (1 ke SL-A, 1 ke SL-B)
    m6_new_fo = ["SL-A", "SL-B", "SL-A", "SL-A", "SL-B", "SL-B"]
    chg_fo = sum(1 for a, b in zip(m6_prev, m6_new_fo) if a != b)
    print(f"N = 6 | Awal: {m6_prev}")
    print(f"  SL-A DIEVAKUASI -> {m6_new_sla} | Berubah = {chg_sla}/6 bucket (batas bawah teoretis N - sum min = {6 - (2+0+2)})")
    print(f"  FO   DIEVAKUASI -> {m6_new_fo} | Berubah = {chg_fo}/6 bucket (batas bawah teoretis N - sum min = {6 - (0+2+2)})")


if __name__ == "__main__":
    verify_tabel5_tabel6()
    verify_raw_trace()
    verify_adaptive_threshold()
    verify_minimal_remap()
