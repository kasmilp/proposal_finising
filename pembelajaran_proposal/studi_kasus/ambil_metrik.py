# language: Python, file: ambil_metrik.py, runtime: Python 3.11+, platform: Windows/Linux
# Fungsi : mengekstrak metrik terukur dari hasil kolektor baseline menjadi CSV,
#          lalu memverifikasi silang rumus (pembelajaran_proposal/03,04,05,06)
#          terhadap data mentah (ringkasan JSON + CSV per siklus).
# Jalankan: python pembelajaran_proposal/studi_kasus/ambil_metrik.py
# Output  : metrik_terukur.csv, metrik_per_jalur.csv, verifikasi_rumus.csv
#
# * Sumber data utama: pembahasan_cusum_kolektor_baseline/hasil/*_ringkasan.json
#   dan pasangan *_per_siklus.csv (ada 3 pasang run: 20261113_050431,
#   20261117_181759, 20261130_185345).
# * Kolom CSV per siklus: ts_utc, interface, M, b, buruk, llr, S_down_D,
#   S_up_D, status_D, status_C, status_B, status_A — hanya jejak CUSUM
#   kebijakan D yang direkam (S_down_D/S_up_D).
# * Rumus yang diverifikasi:
#   V1  struktur linear LLR pola      l(b) = b*al + (M-b)*be
#   V2  al = ln(q1/q0), be = ln((1-q1)/(1-q0))
#   V3  h_up = asym * h_down
#   V4  rekurensi CUSUM D: SEHAT -> S_d = max(0, S_d + l);
#                          DIEVAKUASI -> S_u = max(0, S_u - l); reset saat alarm
#   V5  E_raw = #(status SEHAT dan buruk)   U_raw = #(DIEVAKUASI dan tidak buruk)
#   V6  F = transisi / durasi_jam
#   V7  episode = run buruk >= ep_min; tunda = rata2 (hit-awal)*cycle_s;
#       alarm_palsu = transisi masuk di luar episode
#   V8  E/U agregat = SUM(w*raw) / SUM(w*n); F agregat = transisi/durasi;
#       tunda agregat = SUM(tunda*terdeteksi)/SUM(terdeteksi)

import csv
import json
import math
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(BASE))
HASIL = os.path.join(ROOT, "pembahasan_cusum_kolektor_baseline", "hasil")

POLICIES = ["A", "B", "C", "D"]
TOL_F = 0.002      # toleransi F (durasi_jam dibulatkan 2 desimal di JSON)
TOL_LL = 0.01      # toleransi perbandingan LLR (q dibulatkan 4 desimal)


def load_runs():
    """Kembalikan daftar (run_id, ringkasan dict, path csv per_siklus|None)."""
    runs = []
    for name in sorted(os.listdir(HASIL)):
        if not name.endswith("_ringkasan.json"):
            continue
        run_id = name[:-len("_ringkasan.json")]
        with open(os.path.join(HASIL, name), encoding="utf-8") as fh:
            summ = json.load(fh)
        csv_path = os.path.join(HASIL, run_id + "_per_siklus.csv")
        if not os.path.exists(csv_path):
            csv_path = None
        runs.append((run_id, summ, csv_path))
    return runs


def read_per_siklus(csv_path):
    """Baca CSV per siklus -> {interface: [row, ...]} terurut waktu."""
    by_iface = {}
    with open(csv_path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            by_iface.setdefault(row["interface"], []).append(row)
    return by_iface


def parse_ts(s):
    """'2026-11-30T10:53:48+00:00' -> epoch detik."""
    from datetime import datetime
    return datetime.fromisoformat(s).timestamp()


# ---------------------------------------------------------------------------
# Hitung ulang metrik dari CSV per siklus (padanan policy_metrics skrip asli)
# ---------------------------------------------------------------------------
def recompute_policy(rows, ep_min, cycle_s):
    """rows: list dict CSV satu interface. -> {P: metrik mentah}."""
    statuses = {p: [r["status_" + p] for r in rows] for p in POLICIES}
    buruk = [int(r["buruk"]) for r in rows]
    n = len(rows)

    eps, start = [], None
    for i, b in enumerate(buruk):
        if b and start is None:
            start = i
        elif not b and start is not None:
            if i - start >= ep_min:
                eps.append((start, i - 1))
            start = None
    if start is not None and n - start >= ep_min:
        eps.append((start, n - 1))

    out = {}
    for p in POLICIES:
        st = statuses[p]
        enters = [i for i in range(1, n)
                  if st[i] == "DIEVAKUASI" and st[i - 1] != "DIEVAKUASI"]
        false_alarms = sum(1 for i in enters
                           if not any(a <= i <= b for a, b in eps))
        delays, missed = [], 0
        for a, b in eps:
            hit = next((i for i in enters if a <= i <= b), None)
            if hit is None:
                missed += 1
            else:
                delays.append((hit - a) * cycle_s)
        out[p] = {
            "E_raw": sum(1 for s, b in zip(st, buruk) if s == "SEHAT" and b),
            "U_raw": sum(1 for s, b in zip(st, buruk)
                         if s == "DIEVAKUASI" and not b),
            "n": n,
            "transisi": len(enters),
            "alarm_palsu": false_alarms,
            "episode": len(eps),
            "episode_terdeteksi": len(eps) - missed,
            "tunda_rata2_detik": round(sum(delays) / len(delays), 1)
            if delays else None,
        }
    return out


def recompute_cusum_d(rows, h_down, h_up):
    """Rekurensi CUSUM D baris demi baris dari kolom CSV.

    Mengembalikan (jumlah_baris, jumlah_selisih, selisih_maks).
    """
    checked = mism = 0
    worst = 0.0
    sd = su = 0.0
    st = "SEHAT"
    since_reset = 0
    for i, r in enumerate(rows):
        llr = float(r["llr"])
        exp_sd, exp_su, exp_st = sd, su, st
        if st == "SEHAT":
            cand = max(0.0, sd + llr)
            if cand >= h_down:
                exp_sd, exp_su, exp_st = 0.0, 0.0, "DIEVAKUASI"
            else:
                exp_sd = cand
        else:
            cand = max(0.0, su - llr)
            if cand >= h_up:
                exp_sd, exp_su, exp_st = 0.0, 0.0, "SEHAT"
            else:
                exp_su = cand
        if i > 0:  # baris pertama = kondisi awal, tidak dihitung
            # toleransi dinamis: llr di CSV dibulatkan 4 desimal -> drift
            # maksimum 5e-5 per siklus sejak reset terakhir
            tol = 0.005 + 5e-5 * since_reset
            d_sd = abs(exp_sd - float(r["S_down_D"]))
            d_su = abs(exp_su - float(r["S_up_D"]))
            ok = d_sd <= tol and d_su <= tol and exp_st == r["status_D"]
            checked += 1
            if not ok:
                mism += 1
                worst = max(worst, d_sd, d_su)
        sd, su, st = exp_sd, exp_su, exp_st
        since_reset = 0 if (exp_sd == 0.0 and exp_su == 0.0) else since_reset + 1
    return checked, mism, worst


# ---------------------------------------------------------------------------
# Tulis CSV keluaran
# ---------------------------------------------------------------------------
def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", path)


def main():
    runs = load_runs()
    if not runs:
        raise SystemExit("Tidak ada *_ringkasan.json di " + HASIL)

    metrik_rows, jalur_rows, verif_rows = [], [], []

    def v(check, scope, expected, measured, status):
        verif_rows.append([check, scope, expected, measured, status])

    for run_id, summ, csv_path in runs:
        par = summ["parameter"]
        durasi = summ.get("durasi_jam")
        agg = summ["metrik_agregat"]

        # --- CSV agregat ---------------------------------------------------
        for p in POLICIES:
            m = agg[p]
            metrik_rows.append([
                run_id, durasi, par.get("target_arl_cycles"), par.get("cycle_s"),
                par.get("asym"), p, m["nama"], m["E"], m["U"], m["F_per_jam"],
                m["transisi"], m["alarm_palsu"], m["episode"],
                m["episode_terdeteksi"],
                "" if m["tunda_rata2_detik"] is None else m["tunda_rata2_detik"],
            ])

        # --- CSV per jalur + verifikasi rumus per jalur ---------------------
        for iface, iv in summ["antarmuka"].items():
            amb, mo = iv["ambang"], iv["model_observasi"]
            llr = mo["llr"]
            jalur_rows.append([
                run_id, iface, iv["siklus"], iv.get("M_target"),
                iv.get("siklus_berat"), iv.get("bobot_byte"),
                mo["q0"], mo["q1"],
                llr.get("b=0"), llr.get("b=1"), llr.get("b=2"),
                amb["h_down"], amb["h_up"],
                round(amb["h_up"] / amb["h_down"], 3),
                "" if amb["arl_terukur"] is None else amb["arl_terukur"],
                par.get("target_arl_cycles"),
            ])
            M = iv.get("M_target") or 2

            # V3 h_up = asym * h_down
            exp_hu = round(par["asym"] * amb["h_down"], 2)
            v("V3_hup_asym", run_id + "/" + iface, exp_hu, amb["h_up"],
              "COCOK" if abs(exp_hu - amb["h_up"]) < 1e-9 else "BEDA")

            # V1 struktur linear LLR pola: l(b) = b*al + (M-b)*be
            if llr.get("b=0") is not None and llr.get("b=%d" % M) is not None:
                al = llr["b=%d" % M] / M
                be = llr["b=0"] / M
                for b in range(M + 1):
                    pred = b * al + (M - b) * be
                    got = llr.get("b=%d" % b)
                    if got is None:
                        continue
                    d = abs(pred - got)
                    v("V1_llr_linear", "%s/%s/b=%d" % (run_id, iface, b),
                      round(pred, 3), got,
                      "COCOK" if d <= TOL_LL else "BEDA(%.3f)" % d)

            # V2 al = ln(q1/q0), be = ln((1-q1)/(1-q0))  (q0 dicek aman)
            # Toleransi skala: q di JSON dibulatkan 4 desimal -> galat ln
            # ~ 5e-5/k (k = q terdekat dengan batas 0/1).
            q0, q1 = mo["q0"], mo["q1"]
            if q0 > 1e-6 and q1 < 1 - 1e-6 and q0 < 1 - 1e-6:
                k = min(q0, 1 - q0, q1, 1 - q1)
                tol_q = TOL_LL + 5e-5 / k
                al_exp = math.log(q1 / q0)
                be_exp = math.log((1 - q1) / (1 - q0))
                al_got = llr["b=%d" % M] / M
                be_got = llr["b=0"] / M
                d1, d2 = abs(al_exp - al_got), abs(be_exp - be_got)
                v("V2_llr_dari_q", run_id + "/" + iface,
                  "al=%.3f,be=%.3f" % (al_exp, be_exp),
                  "al=%.3f,be=%.3f" % (al_got, be_got),
                  "COCOK" if max(d1, d2) <= tol_q else "BEDA(%.3f)" % d1)

            if not csv_path:
                continue
            rows = read_per_siklus(csv_path).get(iface, [])
            if not rows:
                continue

            # V5 hitung ulang E_raw/U_raw per kebijakan
            recom = recompute_policy(rows, par["ep_min"], par["cycle_s"])
            for p in POLICIES:
                ref = iv["metrik"][p]
                for key in ("E_raw", "U_raw", "transisi", "alarm_palsu",
                            "episode", "episode_terdeteksi"):
                    ok = recom[p][key] == ref[key]
                    v("V5_%s" % key, "%s/%s/%s" % (run_id, iface, p),
                      ref[key], recom[p][key], "COCOK" if ok else "BEDA")
                for key in ("tunda_rata2_detik",):
                    a, b = recom[p][key], ref[key]
                    ok = (a is None and b is None) or \
                         (a is not None and b is not None and abs(a - b) <= 0.1)
                    v("V7_%s" % key, "%s/%s/%s" % (run_id, iface, p),
                      b, a, "COCOK" if ok else "BEDA")

            # V6 F = transisi / durasi (per jalur)
            hours = (parse_ts(rows[-1]["ts_utc"]) - parse_ts(rows[0]["ts_utc"])) / 3600.0
            for p in POLICIES:
                f_exp = iv["metrik"][p]["F_per_jam"]
                f_got = round(recom[p]["transisi"] / hours, 3) if hours > 0 else 0.0
                ok = abs(f_exp - f_got) <= TOL_F
                v("V6_F_per_jam", "%s/%s/%s" % (run_id, iface, p),
                  f_exp, f_got, "COCOK" if ok else "BEDA")

            # V4 rekurensi CUSUM D
            checked, mism, worst = recompute_cusum_d(
                rows, amb["h_down"], amb["h_up"])
            v("V4_cusum_D_rekurensi", run_id + "/" + iface,
              "0 selisih dari %d baris" % checked,
              "%d selisih (maks %.4f)" % (mism, worst),
              "COCOK" if mism == 0 else "BEDA")

        # --- V8 agregat dari per-jalur -------------------------------------
        w = summ.get("bobot_byte") or {}
        if all(i in summ["antarmuka"] for i in w):
            den = sum(w[i] * summ["antarmuka"][i]["siklus"] for i in w)
            for p in POLICIES:
                num_e = sum(w[i] * summ["antarmuka"][i]["metrik"][p]["E_raw"]
                            for i in w)
                num_u = sum(w[i] * summ["antarmuka"][i]["metrik"][p]["U_raw"]
                            for i in w)
                e_got = num_e / den if den else 0.0
                u_got = num_u / den if den else 0.0
                # tol 2e-5: bobot_byte di JSON dibulatkan 4 desimal
                ok_e = abs(e_got - agg[p]["E"]) <= 2e-5
                ok_u = abs(u_got - agg[p]["U"]) <= 2e-5
                v("V8_E_agregat", "%s/%s" % (run_id, p),
                  agg[p]["E"], round(e_got, 5), "COCOK" if ok_e else "BEDA")
                v("V8_U_agregat", "%s/%s" % (run_id, p),
                  agg[p]["U"], round(u_got, 5), "COCOK" if ok_u else "BEDA")

                # tol 1% relatif: durasi_jam di JSON dibulatkan 2 desimal
                f_exp = agg[p]["F_per_jam"]
                f_got = round(agg[p]["transisi"] / durasi, 3) if durasi else 0.0
                ok_f = abs(f_exp - f_got) <= max(TOL_F, 0.01 * abs(f_got))
                v("V8_F_agregat", "%s/%s" % (run_id, p),
                  f_exp, f_got, "COCOK" if ok_f else "BEDA")

            # tunda agregat = SUM(tunda*terdeteksi)/SUM(terdeteksi)
            for p in POLICIES:
                det = agg[p]["episode_terdeteksi"]
                if det:
                    num = sum(
                        iv["metrik"][p]["tunda_rata2_detik"] *
                        iv["metrik"][p]["episode_terdeteksi"]
                        for iv in summ["antarmuka"].values()
                        if iv["metrik"][p]["tunda_rata2_detik"] is not None)
                    got = round(num / det, 1)
                    ok = abs(got - (agg[p]["tunda_rata2_detik"] or 0)) <= 0.1
                    v("V7_tunda_agregat", "%s/%s" % (run_id, p),
                      agg[p]["tunda_rata2_detik"], got,
                      "COCOK" if ok else "BEDA")

    out_dir = BASE
    write_csv(os.path.join(out_dir, "metrik_terukur.csv"),
              ["run", "durasi_jam", "target_arl_cycles", "cycle_s", "asym",
               "kebijakan", "nama", "E", "U", "F_per_jam", "transisi",
               "alarm_palsu", "episode", "episode_terdeteksi",
               "tunda_rata2_detik"], metrik_rows)
    write_csv(os.path.join(out_dir, "metrik_per_jalur.csv"),
              ["run", "interface", "siklus", "M_target", "siklus_berat",
               "bobot_byte", "q0", "q1", "llr_b0", "llr_b1", "llr_b2",
               "h_down", "h_up", "rasio_hup_hdown", "arl_terukur",
               "target_arl_cycles"], jalur_rows)
    write_csv(os.path.join(out_dir, "verifikasi_rumus.csv"),
              ["cek", "cakupan", "harusnya", "terukur", "status"], verif_rows)

    n_ok = sum(1 for r in verif_rows if r[4] == "COCOK")
    n_all = len(verif_rows)
    print("\nVerifikasi: %d/%d COCOK" % (n_ok, n_all))
    for r in verif_rows:
        if r[4] != "COCOK":
            print("  BEDA:", r)
    return 0 if n_ok == n_all else 1


if __name__ == "__main__":
    sys.exit(main())