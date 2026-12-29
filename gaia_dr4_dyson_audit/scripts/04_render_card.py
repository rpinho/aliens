#!/usr/bin/env python3
"""Render a crisp 4:3 (1200x900) Warm Editorial scorecard (v3 — Refereed)
for the Gaia DR4 + LOFAR LoTSS DR3 + RACS + CatWISE2020 Dyson-Sphere Audit.
"""
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

BG = "#FAFAF7"
CARD_BG = "#F3F2EC"
INK = "#0F172A"
MUTED = "#475569"
BORDER = "#CBD5E1"
RED = "#B91C1C"
AMBER = "#B45309"
TEAL = "#0F766E"
TEAL_BG = "#CCFBF1"

def main():
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]

    fig = plt.figure(figsize=(12, 9), dpi=100, facecolor=BG)

    fig.text(0.045, 0.935, "DYSON SPHERE CANDIDATES: 7 VETOED, 1 NEW RADIO, 2 UNRESOLVED",
             fontsize=18.2, fontweight="bold", color=INK, ha="left", va="top")
    fig.text(0.045, 0.892,
             "Uniform Gaia DR4 + LOFAR LoTSS DR3 (144 MHz) + RACS audit of 393 unique mid-IR excess stars",
             fontsize=12.5, color=MUTED, ha="left", va="top")

    fig.add_artist(plt.Line2D([0.045, 0.955], [0.858, 0.858], color=BORDER, linewidth=1.2, transform=fig.transFigure))

    # Left panel: Project Hephaistos A-J
    ax1 = fig.add_axes([0.045, 0.11, 0.565, 0.72])
    ax1.set_facecolor(BG)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 11.2)
    ax1.axis("off")

    ax1.text(0.0, 10.85, "PROJECT HEPHAISTOS (10 PUBLISHED M-DWARFS)",
             fontsize=13, fontweight="bold", color=INK, va="center")
    ax1.text(0.0, 10.35, "Star        Status          Primary Archival Finding",
             fontsize=10.5, fontweight="bold", color=MUTED, va="center")
    ax1.plot([0, 9.8], [10.05, 10.05], color=BORDER, lw=1.0)

    rows = [
        ("A", "VETOED",     "RACS-low/mid/high radio counterpart (1.05\")", False),
        ("B", "VETOED",     "RACS-low/mid/high radio counterpart (0.41\")", False),
        ("C", "VETOED",     "3 Gaia DR4 beam neighbors + 3.5\" NIR blend", False),
        ("D", "NEW RADIO",  "LOFAR DR3 source 2.37\" NW (1.77 mJy; suggestive)", True),
        ("E", "UNRESOLVED", "No hard veto; outside LOFAR sky (Dec -11°)", "surv"),
        ("F", "UNRESOLVED", "No hard veto; outside LOFAR sky (Dec -25°)", "surv"),
        ("G", "VETOED",     "VLASS + LOFAR DR3 confirmed background AGN", False),
        ("H", "VETOED",     "Weak 12 µm signal (SNR 2.4 < 3.5)", False),
        ("I", "VETOED",     "Weak 12 µm (SNR 2.4) + Gaia DR4 beam neighbor", False),
        ("J", "VETOED",     "Weak 12 µm signal (SNR 2.2 < 3.5)", False),
    ]

    for i, (star, badge, reason, highlight) in enumerate(rows):
        y = 9.45 - i * 0.94
        if highlight == "surv":
            ax1.add_patch(mpatches.FancyBboxPatch((0.0, y - 0.36), 9.8, 0.74,
                                                  boxstyle="round,pad=0.02,rounding_size=0.12",
                                                  facecolor=TEAL_BG, edgecolor=TEAL, lw=1.3))
        elif highlight is True:
            ax1.add_patch(mpatches.FancyBboxPatch((0.0, y - 0.36), 9.8, 0.74,
                                                  boxstyle="round,pad=0.02,rounding_size=0.12",
                                                  facecolor="#FFF7ED", edgecolor="#FDBA74", lw=1.1))
        elif i % 2 == 1:
            ax1.add_patch(mpatches.Rectangle((0.0, y - 0.36), 9.8, 0.74, facecolor=CARD_BG, edgecolor="none"))

        ax1.text(0.20, y, f"Cand. {star}", fontsize=11.5, fontweight="bold", color=INK, va="center")

        if badge == "UNRESOLVED":
            p_bg = TEAL
        elif badge == "NEW RADIO":
            p_bg = AMBER
        else:
            p_bg = RED
        ax1.add_patch(mpatches.FancyBboxPatch((1.50, y - 0.25), 1.80, 0.50,
                                              boxstyle="round,pad=0.02,rounding_size=0.12",
                                              facecolor=p_bg, edgecolor="none"))
        ax1.text(2.40, y, badge, fontsize=9.0, fontweight="bold", color="#FFFFFF", ha="center", va="center")

        ax1.text(3.52, y, reason, fontsize=10.2,
                 fontweight="bold" if highlight in (True, "surv") else "normal",
                 color=INK if highlight in (True, "surv") else MUTED, va="center")

    # Right panel: All 3 Samples Audited
    ax2 = fig.add_axes([0.645, 0.11, 0.31, 0.72])
    ax2.set_facecolor(BG)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 11.2)
    ax2.axis("off")

    ax2.text(0.0, 10.85, "ALL 3 SAMPLES AUDITED", fontsize=13, fontweight="bold", color=INK, va="center")
    ax2.text(0.0, 10.35, "Hard-veto dual-band (12 + 22 µm) counts", fontsize=10.2, color=MUTED, va="center")
    ax2.plot([0, 9.8], [10.05, 10.05], color=BORDER, lw=1.0)

    cards = [
        ("Project Hephaistos (2024/26)", "2 / 10", "7 VETOED + 1 RADIO",
         "D has new LOFAR DR3 radio.\nE & F unresolved (Southern sky).", RED, 0.80),
        ("Contardo & Hogg (2024)", "1 / 53", "98.1% DUAL-BAND OUT",
         "13/53 pass W3-only checks;\n1 dual-band = known debris disk.", RED, 0.981),
        ("Fresh 150-pc Sweep (New)", "24 / 136", "82.4% AUTO-VETOED",
         "15/136 if H-alpha vetoed.\nFrom 158,870 WISE MS stars.", TEAL, 0.824),
    ]

    for idx, (title, big_num, sub, desc, col, frac) in enumerate(cards):
        y_top = 9.55 - idx * 3.15
        ax2.add_patch(mpatches.FancyBboxPatch((0.0, y_top - 2.65), 9.8, 2.65,
                                              boxstyle="round,pad=0.02,rounding_size=0.18",
                                              facecolor=CARD_BG, edgecolor=BORDER, lw=1.1))
        ax2.text(0.45, y_top - 0.38, title, fontsize=11, fontweight="bold", color=INK, va="center")
        ax2.text(0.45, y_top - 1.02, big_num, fontsize=21, fontweight="bold", color=col, va="center")
        ax2.text(9.35, y_top - 1.02, sub, fontsize=8.8, fontweight="bold", color=MUTED, ha="right", va="center")
        ax2.add_patch(mpatches.Rectangle((0.45, y_top - 1.55), 8.9, 0.22, facecolor="#E2E8F0", edgecolor="none"))
        ax2.add_patch(mpatches.Rectangle((0.45, y_top - 1.55), 8.9 * frac, 0.22, facecolor=col, edgecolor="none"))
        ax2.text(0.45, y_top - 2.12, desc, fontsize=9.8, color=MUTED, va="center", linespacing=1.28)

    fig.add_artist(plt.Line2D([0.045, 0.955], [0.088, 0.088], color=BORDER, linewidth=1.0, transform=fig.transFigure))
    fig.text(0.045, 0.056,
             "TAKEAWAY: LOFAR DR3 flags a suggestive 144 MHz source 2.37\" NW of Hephaistos D. E & F remain unresolved outside LOFAR sky.",
             fontsize=10.3, fontweight="bold", color=INK, ha="left", va="center")
    fig.text(0.045, 0.025,
             "Data: ESA Gaia DR4, LOFAR LoTSS DR3 (Shimwell+ 2026), RACS, VLASS, AllWISE, CatWISE2020, DES DR2, VHS  |  github.com/rpinho/aliens",
             fontsize=9.0, color=MUTED, ha="left", va="center")
    fig.text(0.955, 0.025, "@rpinho_sci", fontsize=10.5, fontweight="bold", color="#64748B", ha="right", va="center")

    raw_png = ASSETS / "dyson_zero_contamination_card_v3_raw.png"
    fig.savefig(raw_png, dpi=100, facecolor=BG)
    plt.close(fig)
    print(f"Rendered raw v3 PNG: {raw_png}")

if __name__ == "__main__":
    main()
