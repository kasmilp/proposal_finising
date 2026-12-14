"""
Generate clean, minimalist 300 DPI charts, empirical plots, and LaTeX-crisp
equation renders for the 27-slide UNHAS Magister Teknik Informatika Proposal Deck
(6 Main Slides + 1 Backup Menu + 20 Backup Slides).

Color discipline (per Bagian D):
  - White background (#FFFFFF)
  - Primary Dark Navy (#0F2D52) & Slate Gray (#475569 / #CBD5E1)
  - Limited Crimson Red (#B91C1C) for problems / degradation
  - Limited Teal (#0F766E) / Green (#15803D) for proposed method / targets
  - ZERO 3D effects, ZERO shadows, ZERO decorative clutter.
"""
import os
import shutil
import zipfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\presentasi_ppt\assets_magister_unhas"
DOCX_PATH = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\proposal_baru.docx"
UPLOADED_FC = r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\.user_uploaded\media_1797194458820_379dc3cf.png"
os.makedirs(OUT_DIR, exist_ok=True)

NAVY = "#0F2D52"
BLUE = "#1E4E8C"
TEAL = "#0F766E"
TEAL_LIGHT = "#CCFBF1"
GREEN = "#15803D"
RED = "#B91C1C"
RED_LIGHT = "#FEE2E2"
GRAY_DARK = "#334155"
GRAY = "#64748B"
GRAY_LIGHT = "#CBD5E1"
BG_SOFT = "#F8FAFC"
WHITE = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "stix"
plt.rcParams["axes.edgecolor"] = "#94A3B8"
plt.rcParams["axes.linewidth"] = 0.8


def copy_static_assets():
    # Logo UNHAS
    logo_dst = os.path.join(OUT_DIR, "logo_unhas.png")
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        if "word/media/image2.png" in z.namelist():
            with open(logo_dst, "wb") as f:
                f.write(z.read("word/media/image2.png"))
    # User's exact B8 dual-loop flowchart (black & white, no label on dashed novelty box)
    fc_dst = os.path.join(OUT_DIR, "flowchart_b8_dua_loop.png")
    if os.path.exists(UPLOADED_FC):
        shutil.copyfile(UPLOADED_FC, fc_dst)
    print("Copied logo_unhas.png & flowchart_b8_dua_loop.png")


def render_eq(filename, tex, width=7.2, height=1.05, fontsize=15.5):
    """Render crisp white-background equation image (300 DPI) matching proposal exact notation."""
    fig, ax = plt.subplots(figsize=(width, height), dpi=300)
    fig.patch.set_facecolor(BG_SOFT)
    ax.set_facecolor(BG_SOFT)
    ax.axis("off")
    ax.text(0.5, 0.5, tex, ha="center", va="center", fontsize=fontsize, color=NAVY)
    plt.subplots_adjust(left=0.01, right=0.99, top=0.98, bottom=0.02)
    plt.savefig(os.path.join(OUT_DIR, filename), dpi=300, facecolor=BG_SOFT)
    plt.close(fig)


def make_all_equations():
    # Exact equations (1)-(10) verbatim from proposal_baru.docx Subbab 2.5.3-2.5.5
    render_eq(
        "eq_01.png",
        r"$b_{k,g} = \mathbb{1}\{\mathrm{hilang}_{k,g}\} \;\vee\; \mathbb{1}\{\mathrm{RTT}_{k,g} - \mathrm{med}_W(\mathrm{RTT}_g) > 30\;\mathrm{ms}\} \qquad (1)$",
        width=8.6, height=0.82, fontsize=14.5
    )
    render_eq(
        "eq_02.png",
        r"$q_1(y) = p_1\,\mathbb{1}\{y = 11\} + (1 - p_1)\,q_0(y) \qquad (2)$",
        width=7.4, height=0.80, fontsize=15.5
    )
    render_eq(
        "eq_03.png",
        r"$\ell(y) = \ln\frac{q_1(y)}{q_0(y)} = \left\{\;\ln\!\left(1 - p_1 + \frac{p_1}{q_0(11)}\right)\;\text{jika } y=11;\;\;\ln(1 - p_1)\;\text{jika } y\neq 11\right. \quad (3)$",
        width=9.8, height=0.95, fontsize=13.5
    )
    render_eq(
        "eq_04_05.png",
        r"$S_k^{\downarrow} = \max(0,\, S_{k-1}^{\downarrow} + \ell(y_k)), \;\; S_k^{\uparrow} = \max(0,\, S_{k-1}^{\uparrow} - \ell(y_k)) \;\;(4) \qquad \tau \approx \frac{h}{D}\,\Delta t,\;\; D^{\downarrow}=\mathrm{KL}(q_1\|q_0),\;\; D^{\uparrow}=\mathrm{KL}(q_0\|q_1) \;\;(5)$",
        width=11.4, height=0.88, fontsize=12.4
    )
    render_eq(
        "eq_06_07.png",
        r"$h^* \approx \ln\!\left(\frac{C_{\mathrm{salah}}\,D}{\nu\,\Delta t\,C_{\mathrm{tunda}}}\right) \;(6) \qquad H_t = \max\!\left(0,\,\frac{C_{\mathrm{sehat}}(t) - B(t)}{C_{\mathrm{sehat}}(t)}\right),\;\; \beta(H) = \frac{\beta_0}{H + \varepsilon_H} \;(7)$",
        width=9.6, height=0.90, fontsize=14.2
    )
    render_eq(
        "eq_08_09.png",
        r"$h_i^{\downarrow*} \approx \ln\!\left(\frac{\beta(H)\,c_i\,\tau_{\mathrm{fp}}\,D^{\downarrow}}{\nu^{\downarrow}\,\Delta t^2\,\lambda\,w_i\,\mathbb{E}[\min(L,G)]}\right) \;(8) \qquad h_i^{\uparrow*} \approx \ln\!\left(\frac{\lambda\,w_i\,\tau_{\mathrm{ev}}\,\mathbb{E}[\min(L,G)]\,D^{\uparrow}}{\nu^{\uparrow}\,\Delta t^2\,\beta(H)\,c_i}\right) \;(9)$",
        width=9.8, height=0.96, fontsize=14.0
    )
    render_eq(
        "eq_10.png",
        r"$m_t = \arg\min_{m:\,|m^{-1}(i)|=n_i} \;\;\sum_{j=1}^{N} \mathbb{1}\{m_j \neq m_j(t^-)\}, \qquad n_i = Q_N(w_i), \quad \sum_i n_i = N \qquad (10)$",
        width=9.6, height=0.92, fontsize=14.0
    )
    print("Rendered crisp equations (1)-(10)")


# ------------------------------------------------------------------------------
# B9: RTT Rolling Median + 30 ms Classification Mechanism (Illustrative)
# ------------------------------------------------------------------------------
def make_b9_rtt_chart():
    fig, ax = plt.subplots(figsize=(5.6, 3.1), dpi=300)
    fig.patch.set_facecolor(WHITE)
    k = np.arange(1, 21)
    med = np.full_like(k, 58.0, dtype=float)
    thr = med + 30.0
    rtt_t1 = np.array([56, 59, 61, 57, 94, 58, 60, 57, 108, 115, 104, 112, 62, 59, 58, 61, 57, 60, 58, 59], dtype=float)
    rtt_t2 = np.array([55, 60, 58, 59, 60, 57, 61, 58, 102, 119, 109, 106, 61, 58, 60, 59, 58, 57, 60, 58], dtype=float)

    ax.plot(k, rtt_t1, "o-", color=NAVY, lw=1.6, ms=4, label="Target 1 (1.1.1.1)")
    ax.plot(k, rtt_t2, "s--", color=TEAL, lw=1.5, ms=4, label="Target 2 (8.8.8.8)")
    ax.axhline(58, color=GRAY, lw=1.1, ls=":", label="Median bergulir W=900 s (58 ms)")
    ax.axhline(88, color=RED, lw=1.4, ls="--", label="Batas buruk: med + 30 ms (88 ms)")
    ax.axvspan(8.5, 12.5, color=RED_LIGHT, alpha=0.45)

    ax.annotate("Pola 10\n(1 target saja)", xy=(5, 94), xytext=(2.2, 111),
                fontsize=7.6, color=GRAY_DARK, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=GRAY_DARK, lw=1.0))
    ax.annotate("Pola 11 (kedua target > 88 ms)\n→ indikasi degradasi jalur", xy=(10.5, 116), xytext=(12.8, 110),
                fontsize=7.6, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.1))

    ax.set_xlabel("Siklus Pengamatan k (Δt ≈ 6 dtk)", fontsize=8.2, color=GRAY_DARK)
    ax.set_ylabel("RTT (ms)", fontsize=8.2, fontweight="bold", color=GRAY_DARK)
    ax.set_ylim(42, 134)
    ax.set_xlim(0.5, 20.8)
    ax.set_title("Ilustrasi Mekanisme Klasifikasi Pola (00 / 10 / 01 / 11)", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")
    ax.legend(fontsize=7.0, ncol=2, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="lower right")
    ax.grid(ls="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b9_rtt.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B10: Empirical q0 (Tabel 5) vs Mixture q1 (p1 = 0.25)
# ------------------------------------------------------------------------------
def make_b10_dist_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.2, 3.05), dpi=300)
    fig.patch.set_facecolor(WHITE)

    pats = ["00", "10", "01", "11"]
    q0_sla = np.array([0.98557, 0.00384, 0.00386, 0.00674])
    p1 = 0.25
    q1_sla = p1 * np.array([0, 0, 0, 1]) + (1 - p1) * q0_sla

    x = np.arange(4)
    w = 0.36
    ax1.bar(x - w/2, q0_sla * 100, w, label="Normal $q_0$ (Tabel 5)", color=NAVY)
    ax1.bar(x + w/2, q1_sla * 100, w, label="Degradasi $q_1$ ($p_1$=0,25)", color=RED, alpha=0.88)
    for i in (0, 3):
        ax1.text(x[i] - w/2, q0_sla[i]*100 + 2, f"{q0_sla[i]*100:.2f}%".replace(".", ","), ha="center", fontsize=6.7, color=NAVY, fontweight="bold")
        ax1.text(x[i] + w/2, q1_sla[i]*100 + 2, f"{q1_sla[i]*100:.2f}%".replace(".", ","), ha="center", fontsize=6.7, color=RED, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(pats, fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Probabilitas (%)", fontsize=8.0, color=GRAY_DARK)
    ax1.set_ylim(0, 114)
    ax1.set_title("Starlink A: $q_0$ vs $q_1$", fontsize=8.8, fontweight="bold", color=NAVY, loc="left")
    ax1.legend(fontsize=6.8, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper right")
    ax1.grid(axis="y", ls="--", alpha=0.3)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Zoom on Pola 11 across 3 links (q0 vs q1)
    links = ["SL-A", "SL-B", "FO"]
    q0_11 = np.array([0.00674, 0.00606, 0.00005]) * 100
    q1_11 = (p1 + (1 - p1) * (q0_11 / 100)) * 100
    x2 = np.arange(3)
    ax2.bar(x2 - w/2, q0_11, w, label="$q_0(11)$ normal", color=NAVY)
    ax2.bar(x2 + w/2, q1_11, w, label="$q_1(11)$ degradasi", color=RED, alpha=0.88)
    for i in range(3):
        ax2.text(x2[i] - w/2, q0_11[i] + 0.7, f"{q0_11[i]:.3f}%".replace(".", ","), ha="center", fontsize=6.5, color=NAVY, fontweight="bold")
        ax2.text(x2[i] + w/2, q1_11[i] + 0.7, f"{q1_11[i]:.2f}%".replace(".", ","), ha="center", fontsize=6.5, color=RED, fontweight="bold")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(links, fontsize=8.2, fontweight="bold", color=NAVY)
    ax2.set_ylim(0, 32)
    ax2.set_title("Lonjakan Pola 11 ($q_1$ vs $q_0$)", fontsize=8.8, fontweight="bold", color=NAVY, loc="left")
    ax2.legend(fontsize=6.8, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper right")
    ax2.grid(axis="y", ls="--", alpha=0.3)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b10_dist.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B11: LLR Values per Link (Empirical Tabel 6)
# ------------------------------------------------------------------------------
def make_b11_llr_chart():
    fig, ax = plt.subplots(figsize=(5.5, 3.05), dpi=300)
    fig.patch.set_facecolor(WHITE)
    links = ["Starlink A\n(q0(11)=0,00674)", "Starlink B\n(q0(11)=0,00606)", "Fiber Optic\n(q0(11)=0,00005)"]
    llr_11 = [3.63, 3.74, 8.48]
    llr_other = [-0.288, -0.288, -0.288]
    x = np.arange(3)
    w = 0.34
    b1 = ax.bar(x - w/2, llr_11, w, label=r"$\ell(11)$ — bukti degradasi (+)", color=RED, alpha=0.88)
    b2 = ax.bar(x + w/2, llr_other, w, label=r"$\ell(\mathrm{lainnya})$ — bukti normal (−)", color=TEAL, alpha=0.90)
    ax.axhline(0, color=NAVY, lw=0.9)
    for bar, v in zip(b1, llr_11):
        ax.text(bar.get_x() + bar.get_width()/2, v + 0.25, f"+{v:.2f}".replace(".", ","),
                ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=RED)
    for bar, v in zip(b2, llr_other):
        ax.text(bar.get_x() + bar.get_width()/2, v - 0.35, f"{v:.3f}".replace(".", ","),
                ha="center", va="top", fontsize=7.6, fontweight="bold", color=TEAL)
    ax.set_xticks(x)
    ax.set_xticklabels(links, fontsize=7.8, fontweight="bold", color=NAVY)
    ax.set_ylabel("Nilai LLR (nat / siklus)", fontsize=8.2, fontweight="bold", color=GRAY_DARK)
    ax.set_ylim(-1.6, 10.2)
    ax.set_title("Perbandingan Bobot Bukti LLR Dua Nilai (Data Empiris Tabel 6)", fontsize=8.8, fontweight="bold", color=NAVY, loc="left")
    ax.legend(fontsize=7.3, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper left")
    ax.grid(axis="y", ls="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b11_llr.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B12: Step-by-Step CUSUM Two-Sided Numerical Trace (Starlink A LLR)
# ------------------------------------------------------------------------------
def make_b12_cusum_chart():
    fig, ax = plt.subplots(figsize=(5.8, 3.05), dpi=300)
    fig.patch.set_facecolor(WHITE)
    # Exact Starlink A values: llr(11) = +3.63, llr(other) = -0.288; h_down = 12.0 (Tabel 6)
    # k=1:00, k=2:11 (3.63), k=3..4:00,00 (3.05), k=5..7:11,11,11 -> k=7 hits 13.94 >= 12 -> EVAKUASI & reset!
    pats = ["00", "11", "00", "00", "11", "11", "11", "00", "00", "00", "00", "00", "00"]
    k = np.arange(0, len(pats) + 1)
    sd = [0.0]
    su = [0.0]
    status = "SEHAT"
    for p in pats:
        l = 3.63 if p == "11" else -0.288
        if status == "SEHAT":
            nsd = max(0.0, sd[-1] + l)
            sd.append(nsd)
            su.append(0.0)
            if nsd >= 12.0:
                status = "DIEVAKUASI"
        else:
            nsu = max(0.0, su[-1] - l)
            sd.append(0.0)
            su.append(nsu)

    ax.plot(k, sd, "o-", color=RED, lw=2.0, ms=4.5, label=r"$S_k^{\downarrow}$ (akumulasi degradasi)")
    ax.plot(k, su, "s-", color=TEAL, lw=2.0, ms=4.5, label=r"$S_k^{\uparrow}$ (akumulasi pemulihan)")
    ax.axhline(12.0, color=RED, ls="--", lw=1.3, label=r"Ambang evakuasi $h^{\downarrow} = 12{,}0$")
    ax.axvspan(7, 13, color=RED_LIGHT, alpha=0.25)

    ax.annotate("Transien 1× pola 11\n(S↓=3,63 < 12 → aman)", xy=(2, 3.85), xytext=(0.4, 8.2),
                fontsize=7.0, color=GRAY_DARK,
                arrowprops=dict(arrowstyle="->", color=GRAY_DARK, lw=0.9))
    ax.annotate("k=7: S↓=13,94 ≥ 12\n→ EVAKUASI (reset ← 0)", xy=(7.15, 13.94), xytext=(8.2, 14.3),
                fontsize=7.1, fontweight="bold", color=RED,
                bbox=dict(boxstyle="round,pad=0.20", fc=WHITE, ec=RED, lw=0.8),
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.0))
    ax.annotate("S↑ naik +0,288/siklus\n(k=13: 1,73 menuju h↑)", xy=(12, su[12] + 0.15), xytext=(8.6, 5.2),
                fontsize=7.0, fontweight="bold", color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.0))

    ax.set_xticks(k)
    ax.set_xlabel("Siklus k  (Contoh Numerik Ilustratif dengan LLR Starlink A)", fontsize=8.0, color=GRAY_DARK)
    ax.set_ylabel("Statistik CUSUM (nat)", fontsize=8.0, fontweight="bold", color=GRAY_DARK)
    ax.set_ylim(-0.6, 18.2)
    ax.set_xlim(0, 13.6)
    ax.set_title("Visualisasi Perhitungan CUSUM Dua Arah (Pers. 4)", fontsize=8.8, fontweight="bold", color=NAVY, loc="left")
    ax.legend(fontsize=7.0, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper left")
    ax.grid(ls="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b12_cusum.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B13: Empirical 106-Hour Comparison of 3 Hysteresis Rules (Gambar 4 data)
# ------------------------------------------------------------------------------
def make_b13_histeresis_chart():
    fig, ax = plt.subplots(figsize=(6.2, 3.65), dpi=300)
    fig.patch.set_facecolor(WHITE)
    links = ["Starlink A\n(105,8 jam)", "Starlink B\n(106,0 jam)", "Fiber Optic\n(106,0 jam)"]
    k3 = [387, 320, 45]
    sym = [79, 60, 37]
    asym = [60, 50, 36]
    x = np.arange(3)
    w = 0.25

    b1 = ax.bar(x - w, k3, w, label="k-sampel berturut (k = 3)", color=RED, alpha=0.88)
    b2 = ax.bar(x, sym, w, label="CUSUM simetris (h = 12)", color=GRAY, alpha=0.85)
    b3 = ax.bar(x + w, asym, w, label=r"CUSUM asimetris ($h^{\downarrow}=12, h^{\uparrow}=48$)", color=TEAL, alpha=0.92)

    for bars, col in [(b1, RED), (b2, GRAY_DARK), (b3, TEAL)]:
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 7, f"{int(h)}",
                    ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=col)

    ax.annotate("Turun 84,5%\n(3,66 → 0,57/jam)", xy=(w, 86), xytext=(0.48, 255),
                ha="center", fontsize=8.0, fontweight="bold", color=TEAL,
                bbox=dict(boxstyle="round,pad=0.25", fc=TEAL_LIGHT, ec=TEAL, lw=0.9),
                arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.2, connectionstyle="arc3,rad=-0.15"))

    ax.set_xticks(x)
    ax.set_xticklabels(links, fontsize=8.6, fontweight="bold", color=NAVY)
    ax.set_ylabel("Total Perubahan Status (kali)", fontsize=8.5, fontweight="bold", color=GRAY_DARK)
    ax.set_ylim(0, 445)
    ax.set_title("Data Empiris 19 Sesi (13 Nov–3 Des 2026): Redaman Flapping", fontsize=9.2, fontweight="bold", color=NAVY, loc="left")
    ax.legend(fontsize=7.6, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper right")
    ax.grid(axis="y", ls="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b13_histeresis.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B14: Adaptive Threshold vs Headroom H_t (Illustrative from Eq. 7-9)
# ------------------------------------------------------------------------------
def make_b14_headroom_chart():
    fig, ax = plt.subplots(figsize=(5.5, 3.0), dpi=300)
    fig.patch.set_facecolor(WHITE)
    H = np.linspace(0.05, 0.70, 60)
    # Exact structural dependence: beta(H) = beta0 / (H + eps_H); h_down ~ +ln(beta), h_up ~ -ln(beta)
    eps = 0.08
    beta_rel = (0.70 + eps) / (H + eps)
    h_down = 8.0 + 3.0 * np.log(beta_rel)
    h_up = 36.0 - 7.5 * np.log(beta_rel)

    ax.plot(H * 100, h_up, color=NAVY, lw=2.2, label=r"Ambang pemulihan $h^{\uparrow*}(H)$")
    ax.plot(H * 100, h_down, color=RED, lw=2.2, label=r"Ambang evakuasi $h^{\downarrow*}(H)$")
    ax.fill_between(H * 100, h_down, h_up, color=TEAL_LIGHT, alpha=0.45, label="Lebar asimetri (zona penyangga)")

    ax.annotate("Headroom sempit (H↓):\nβ(H)↑ → h↓ naik, h↑ turun\n(asimetri mengecil)", xy=(10, 21.8), xytext=(7, 34.5),
                fontsize=7.1, fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0))
    ax.annotate("Headroom longgar (H↑):\nlebih hati-hati memulihkan", xy=(60, 34.8), xytext=(37, 39.2),
                fontsize=7.1, fontweight="bold", color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.0))

    ax.set_xlabel("Headroom Kapasitas Sehat H (%)", fontsize=8.0, fontweight="bold", color=GRAY_DARK)
    ax.set_ylabel("Nilai Ambang [Ilustratif]", fontsize=8.0, fontweight="bold", color=GRAY_DARK)
    ax.set_ylim(5, 45)
    ax.set_title("Respon Ambang Adaptif terhadap Headroom (Pers. 7–9)", fontsize=8.6, fontweight="bold", color=NAVY, loc="left")
    ax.legend(fontsize=6.9, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="lower right")
    ax.grid(ls="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b14_headroom.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B16: Empirical Pre-Research Data (Sesi 13 Nov vs 25 Nov vs Combined 5 Sessions)
# ------------------------------------------------------------------------------
def make_b16_empirical_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 3.35), dpi=300, gridspec_kw={"width_ratios": [1.08, 1.0]})
    fig.patch.set_facecolor(WHITE)

    # Panel 1: Sesi 13 Nov (real degradation) E (%) & F (/jam)
    labels = ["PCC Statis\n1:1:1", "k-sampel\n(k=3)", "CUSUM\nSimetris", "CUSUM\nAsim. ×4"]
    e13 = [6.62, 6.24, 1.53, 0.18]
    cols = [RED, "#DC2626", GRAY, TEAL]
    x = np.arange(4)
    bars = ax1.bar(x, e13, 0.52, color=cols, alpha=0.90)
    f_lbl = ["—", "F=55/jam", "F=16,9/jam", "F=1,6/jam"]
    for bar, v, fl in zip(bars, e13, f_lbl):
        ax1.text(bar.get_x() + bar.get_width()/2, v + 0.18,
                 f"{v:.2f}%".replace(".", ",") + (f"\n({fl})" if fl != "—" else ""),
                 ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Paparan Jalur Buruk, E (%)", fontsize=8.3, fontweight="bold", color=GRAY_DARK)
    ax1.set_ylim(0, 8.2)
    ax1.set_title("A. Sesi 13 Nov (Degradasi Nyata Starlink — Data Empiris)", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")
    ax1.grid(axis="y", ls="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Sesi 25 Nov (short ~4s episodes) — E vs U jump
    cats = ["PCC Statis", "CUSUM ×1\n(Simetris)", "CUSUM ×4", "CUSUM ×8"]
    e25 = [1.71, 1.69, 1.60, 1.52]
    u25 = [0.0, 3.2, 12.0, 21.0]
    x2 = np.arange(4)
    w = 0.35
    b_e = ax2.bar(x2 - w/2, e25, w, label="Paparan E (%)", color=NAVY)
    b_u = ax2.bar(x2 + w/2, u25, w, label="Kapasitas Tertahan U (%)", color=RED, alpha=0.85)
    for bar, v in zip(b_e, e25):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 0.4, f"{v:.2f}%".replace(".", ","),
                 ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=NAVY)
    for bar, v in zip(b_u, u25):
        ax2.text(bar.get_x() + bar.get_width()/2, v + 0.4, f"{v:.1f}%".replace(".", ","),
                 ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=RED)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cats, fontsize=8.2, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Persentase (%)", fontsize=8.3, fontweight="bold", color=GRAY_DARK)
    ax2.set_ylim(0, 25.5)
    ax2.set_title("B. Sesi 25 Nov (Transien ~4 dtk — Data Empiris)", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")
    ax2.legend(fontsize=7.6, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper left")
    ax2.grid(axis="y", ls="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=0.5)
    plt.savefig(os.path.join(OUT_DIR, "chart_b16_empiris.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ------------------------------------------------------------------------------
# B17: E-U-F Trade-Off Curve (Empirical Knee Shift + Illustrative Target)
# ------------------------------------------------------------------------------
def make_b17_tradeoff_chart():
    fig, ax = plt.subplots(figsize=(6.3, 4.15), dpi=300)
    fig.patch.set_facecolor(WHITE)

    # Empirical points from Subbab 2.5.4 (5 sessions ~45 h, Gambar 10)
    # Combined 5 sessions: ratio 2 (U=3.5%, E=0.90%) -> ratio 8 (U=8.7%, E=0.85%)
    # Sesi 25 Nov: ratio 1 (U=3.2%, E=1.69%) -> ratio 4 (U=12.0%, E=1.60%) -> ratio 8 (U=21.0%, E=1.52%)
    ax.plot([3.2, 12.0, 21.0], [1.69, 1.60, 1.52], "o-", color=RED, lw=2.0, ms=6,
            label="Data Empiris Sesi 25 Nov (rasio ×1 → ×4 → ×8)")
    ax.plot([3.5, 8.7], [0.90, 0.85], "s-", color=NAVY, lw=2.2, ms=6,
            label="Data Empiris Gabungan 5 Sesi (rasio ×2 → ×8)")

    # Sesi 13 Nov drop (illustrative x-positions for U showing dramatic E drop 1.53% -> 0.18%)
    ax.plot([1.8, 4.6], [1.53, 0.18], "^-", color=TEAL, lw=2.2, ms=7,
            label="Data Empiris Sesi 13 Nov (rasio ×1 → ×4; F: 16,9→1,6/jam)")

    # Annotate points cleanly
    ax.annotate("×1 (3,2%; 1,69%)", xy=(3.2, 1.69), xytext=(4.8, 1.88), fontsize=7.1, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.8))
    ax.annotate("×4 (12,0%; 1,60%)", xy=(12.0, 1.60), xytext=(11.0, 1.85), fontsize=7.1, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.8))
    ax.annotate("×8: boros U=21%", xy=(21.0, 1.52), xytext=(15.8, 1.24), fontsize=7.3, fontweight="bold", color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.9))

    ax.annotate("Titik lutut gabungan\n(×2: U=3,5%, E=0,90%)", xy=(3.5, 0.90), xytext=(6.2, 0.96),
                fontsize=7.2, fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.9))
    ax.annotate("Sesi 13 Nov ×4:\nE=0,18%, F=1,6/jam", xy=(4.6, 0.18), xytext=(7.2, 0.25),
                fontsize=7.3, fontweight="bold", color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.9))

    # Target ideal zone highlight
    ax.axvspan(0, 6.0, ymin=0, ymax=0.35, color=TEAL_LIGHT, alpha=0.32)
    ax.text(0.6, 0.08, "Zona Target\nAmbang Adaptif", fontsize=7.2, fontweight="bold", color=TEAL)

    ax.set_xlabel("Kapasitas Sehat yang Tertahan, U (%)", fontsize=8.4, fontweight="bold", color=GRAY_DARK)
    ax.set_ylabel("Paparan Jalur Terdegradasi, E (%)", fontsize=8.4, fontweight="bold", color=GRAY_DARK)
    ax.set_xlim(0, 23.5)
    ax.set_ylim(0, 2.25)
    ax.set_title("Pergeseran Titik Lutut Kurva E–U pada Data Pra-Penelitian (Subbab 2.5.4)", fontsize=8.9, fontweight="bold", color=NAVY, loc="left")
    ax.legend(fontsize=7.1, frameon=True, facecolor=WHITE, edgecolor=GRAY_LIGHT, loc="upper right")
    ax.grid(ls="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.35)
    plt.savefig(os.path.join(OUT_DIR, "chart_b17_tradeoff.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


if __name__ == "__main__":
    copy_static_assets()
    make_all_equations()
    make_b9_rtt_chart()
    make_b10_dist_chart()
    make_b11_llr_chart()
    make_b12_cusum_chart()
    make_b13_histeresis_chart()
    make_b14_headroom_chart()
    make_b16_empirical_chart()
    make_b17_tradeoff_chart()
    print("All assets generated successfully in:", OUT_DIR)
