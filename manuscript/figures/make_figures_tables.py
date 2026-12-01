#!/usr/bin/env python
"""Workstream F: figures and tables for the Undula NISAR manuscript.

Every number is read from the frozen results files in results/tables/
(and data/derived/ for rice shares and mask coverage). Nothing is
re-derived except display means of per-fold values stored in
ml_benchmark.json (permutation importance) and the mask-coverage
fractions stored in the common-mask npz files.

Outputs: manuscript/figures/figN_*.png|pdf, manuscript/tables/tableN_*.csv|md
British spelling throughout.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TAB = ROOT / "results" / "tables"
FIGDIR = ROOT / "manuscript" / "figures"
TBLDIR = ROOT / "manuscript" / "tables"
FIGDIR.mkdir(parents=True, exist_ok=True)
TBLDIR.mkdir(parents=True, exist_ok=True)

# Okabe-Ito colourblind-safe palette
OI = dict(orange="#E69F00", sky="#56B4E9", green="#009E73", yellow="#F0E442",
          blue="#0072B2", vermillion="#D55E00", purple="#CC79A7", black="#000000")

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.titlesize": 10, "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.3, "grid.linewidth": 0.5,
    "savefig.bbox": "tight",
})

SITES = ["S0", "S1", "S2", "S3", "S4"]
SITE_NAME = {"S0": "Kafr El Sheikh", "S1": "Dakahlia (Mansoura–Belqas)",
             "S2": "Damietta (Kafr Saad–Faraskur)",
             "S3": "Beheira (Damanhur–Nubaria fringe)",
             "S4": "Menoufia (Shibin El Kom–Quesna)"}
SITE_SHORT = {"S0": "Kafr El Sheikh", "S1": "Dakahlia", "S2": "Damietta",
              "S3": "Beheira", "S4": "Menoufia"}
CENTRE = {"S0": (31.10, 30.95), "S1": (31.08, 31.42), "S2": (31.28, 31.70),
          "S3": (30.95, 30.42), "S4": (30.62, 30.95)}  # (lat, lon)
RICE_SHARE = {"S0": 0.443, "S1": 0.333, "S2": 0.184, "S3": 0.068, "S4": 0.089}
PRIMARY_TRACK = {"S0": "129_A", "S1": "129_A", "S2": "007_D",
                 "S3": "129_A", "S4": "129_A"}
S1_GEOM = {"S0": ("relative orbit 58, ascending", 25, 51),
           "S1": ("relative orbit 58, ascending", 26, 29),
           "S2": ("relative orbit 58, ascending", 26, 29),
           "S3": ("relative orbit 131, ascending", 26, 77),
           "S4": ("relative orbit 58, ascending", 25, 51)}


def load(name):
    return json.loads((TAB / name).read_text())


pooled = load("pooled_panel.json")
audits = {s: load(f"panel_audit_{s}.json") for s in SITES}
dtests = {s: load(f"d_tests_{s}.json") for s in SITES}
dtests["pooled"] = load("d_tests_pooled.json")
ml = load("ml_benchmark.json")
meta = pd.read_csv(TAB / "pooled_e1_meta.csv")


def save(fig, name):
    fig.savefig(FIGDIR / f"{name}.png", dpi=300)
    fig.savefig(FIGDIR / f"{name}.pdf")
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- Fig. 1
def fig1():
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    # Schematic coastline (lon, lat), west to east
    coast = [(29.70, 31.02), (29.90, 31.20), (30.10, 31.38), (30.42, 31.57),
             (30.75, 31.52), (31.05, 31.56), (31.45, 31.60), (31.83, 31.62),
             (32.05, 31.47), (32.30, 31.27), (32.45, 31.18)]
    xs = [c[0] for c in coast]; ys = [c[1] for c in coast]
    ax.fill_between(xs, ys, 31.95, color="#dceef7", zorder=0)
    ax.plot(xs, ys, color=OI["blue"], lw=1.2, zorder=2)
    ax.text(31.05, 31.80, "Mediterranean Sea", ha="center", color=OI["blue"],
            style="italic", fontsize=10)
    # Nile branches from the Delta apex
    apex = (31.24, 30.02)
    ax.plot([apex[0], 30.42], [apex[1], 31.55], color=OI["blue"], lw=1.0, zorder=1)
    ax.plot([apex[0], 31.82], [apex[1], 31.60], color=OI["blue"], lw=1.0, zorder=1)
    ax.plot(*apex, marker="o", ms=3, color=OI["blue"], zorder=2)
    ax.annotate("Rosetta branch", xy=(30.78, 30.85), rotation=73, fontsize=8,
                color=OI["blue"])
    ax.annotate("Damietta branch", xy=(31.48, 30.48), rotation=66, fontsize=8,
                color=OI["blue"])
    ax.annotate("Delta apex", xy=(31.28, 30.03), fontsize=8, color=OI["blue"])
    # Site windows: 20 x 20 km ~ 0.21 deg lon x 0.18 deg lat at 31 N
    label_off = {"S0": (-0.06, 0.26), "S1": (0.10, -0.30), "S2": (0.15, 0.05),
                 "S3": (-0.52, -0.16), "S4": (-0.10, -0.30)}
    for s in SITES:
        lat, lon = CENTRE[s]
        ax.add_patch(Rectangle((lon - 0.105, lat - 0.09), 0.21, 0.18,
                               facecolor=OI["orange"], alpha=0.30,
                               edgecolor=OI["vermillion"], lw=1.2, zorder=3))
        ax.plot(lon, lat, marker="s", ms=4, color=OI["vermillion"], zorder=4)
        dx, dy = label_off[s]
        ax.annotate(f"{s} {SITE_SHORT[s]}\nrice share {RICE_SHARE[s]:.2f}",
                    xy=(lon, lat), xytext=(lon + dx, lat + dy), fontsize=8.5,
                    zorder=5,
                    arrowprops=dict(arrowstyle="-", color="0.35", lw=0.7))
    # North arrow and scale bar (50 km ~ 0.52 deg lon at 31 N)
    ax.add_patch(FancyArrowPatch((32.28, 31.62), (32.28, 31.82),
                                 arrowstyle="-|>", mutation_scale=13,
                                 color="black"))
    ax.text(32.28, 31.86, "N", ha="center", fontsize=10)
    ax.plot([29.85, 30.37], [30.08, 30.08], color="black", lw=2.5)
    ax.text(30.11, 30.12, "50 km", ha="center", fontsize=8.5)
    ax.set_xlim(29.70, 32.45); ax.set_ylim(29.95, 31.95)
    ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
    ax.set_title("Study sites in the Nile Delta (schematic coastline)")
    save(fig, "fig1_study_area")


# ---------------------------------------------------------------- Fig. 2
def fig2():
    fig, axes = plt.subplots(5, 1, figsize=(7.2, 8.2), sharex=True)
    for ax, s in zip(axes, SITES):
        df = pd.read_csv(TAB / f"regional_db_{s}_{PRIMARY_TRACK[s]}.csv",
                         parse_dates=["date_radar"])
        ax.plot(df["date_radar"], df["hh_db"], color=OI["blue"], marker="o",
                ms=3.5, lw=1.2, label="HH (dB)")
        ax.plot(df["date_radar"], df["hv_db"], color=OI["orange"], marker="s",
                ms=3.5, lw=1.2, label="HV (dB)")
        ax.set_ylabel("γ⁰ (dB)")
        ax2 = ax.twinx()
        ax2.plot(df["date_radar"], df["ndvi"], color=OI["green"], marker="^",
                 ms=3.5, lw=1.2, label="NDVI")
        ax2.set_ylabel("NDVI", color=OI["green"])
        ax2.tick_params(axis="y", labelcolor=OI["green"])
        ax2.spines["top"].set_visible(False)
        # D3 flooding window (left-censored): shade to last in-window date
        win = dtests[s]["D3_flooding_window"]["window_dates"]
        last = pd.Timestamp(max(win)) + pd.Timedelta(days=6)
        ax.axvspan(df["date_radar"].min() - pd.Timedelta(days=3), last,
                   color=OI["sky"], alpha=0.25, zorder=0)
        ax.set_title(f"{s} {SITE_SHORT[s]} — NISAR track {PRIMARY_TRACK[s]}",
                     loc="left", fontsize=9.5)
        if s == "S0":
            from matplotlib.transforms import blended_transform_factory
            bt = blended_transform_factory(ax.transData, ax.transAxes)
            ax.text(df["date_radar"].min() + pd.Timedelta(days=2), 0.5,
                    "D3 flooding window", transform=bt,
                    rotation=90, fontsize=7.5, color=OI["blue"],
                    ha="center", va="center")
            handles = (ax.get_legend_handles_labels()[0]
                       + ax2.get_legend_handles_labels()[0])
            labels = (ax.get_legend_handles_labels()[1]
                      + ax2.get_legend_handles_labels()[1])
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    axes[-1].set_xlabel("Date (2026)")
    fig.suptitle("Seasonal trajectories of regional medians, summer 2026",
                 fontsize=11, y=0.995)
    fig.legend(handles, labels, loc="upper center", ncol=3,
               bbox_to_anchor=(0.5, 0.972), frameon=False)
    fig.tight_layout(rect=[0, 0, 1, 0.955])
    save(fig, "fig2_seasonal_trajectories")


# ---------------------------------------------------------------- Fig. 3
def forest_panel(ax, var, title, show_labels=False):
    rows = []
    for s in SITES:
        e = pooled["per_site_E1"][s][var]
        rows.append((f"{s} {SITE_SHORT[s]}", e["random_effects_rho"],
                     e["random_effects_95ci"]))
    m = meta[(meta.estimand == "E1") & (meta.variable == var)].iloc[0]
    y = np.arange(len(rows) + 1)[::-1]
    for yi, (lab, rho, ci) in zip(y[1:], rows):
        ax.errorbar(rho, yi, xerr=[[rho - ci[0]], [ci[1] - rho]], fmt="o",
                    color=OI["blue"], ecolor=OI["blue"], ms=4.5, capsize=3,
                    lw=1.1)
        ax.text(1.08, yi, f"{rho:.3f} [{ci[0]:.3f}, {ci[1]:.3f}]",
                va="center", fontsize=8)
    # pooled diamond: vertices (lo, y), (mid, y+0.28), (hi, y), (mid, y-0.28)
    lo, hi, mid = m.ci_lo, m.ci_hi, m.pooled_rho
    ax.fill([lo, mid, hi, mid], [y[0], y[0] + 0.28, y[0], y[0] - 0.28],
            color=OI["vermillion"], alpha=0.85)
    ax.text(1.08, y[0], f"{mid:.3f} [{lo:.3f}, {hi:.3f}]", va="center",
            fontsize=8, fontweight="bold")
    ax.axvline(0, color="0.4", lw=0.9, ls="--")
    ax.set_xlim(-1.05, 1.95); ax.set_ylim(-0.6, len(rows) + 0.6)
    labels = ["Pooled (k = 5)"] + [r[0] for r in rows]
    ax.set_yticks(y, labels if show_labels else [])
    for tick, lab in zip(ax.get_yticklabels(), labels):
        if lab.startswith("Pooled"):
            tick.set_fontweight("bold")
    ax.set_title(title, loc="left")
    ax.set_xlabel("Spearman ρ (RE, 95% CI)", fontsize=9)


def fig3():
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.6),
                             gridspec_kw={"wspace": 0.22})
    forest_panel(axes[0], "hh_db", "(a) HH", show_labels=True)
    forest_panel(axes[1], "hv_db", "(b) HV")
    forest_panel(axes[2], "rvi", "(c) RVI")
    fig.suptitle("E1 within-block temporal association with NDVI, by site",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save(fig, "fig3_forest_e1")


# ---------------------------------------------------------------- Fig. 4
def fig4():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.4),
                                 gridspec_kw={"width_ratios": [1, 1.25],
                                              "wspace": 0.32})
    d1 = dtests["pooled"]["D1_ratio_trajectories_by_stratum"]
    strata = [("rice_dominant", "Rice-dominant"), ("mixed", "Mixed"),
              ("low_rice", "Low-rice")]
    y = np.arange(3)[::-1]
    for yi, (key, lab) in zip(y, strata):
        r = d1[key]["rvi"]
        rho, ci = r["random_effects_rho"], r["random_effects_95ci"]
        a1.errorbar(rho, yi, xerr=[[rho - ci[0]], [ci[1] - rho]], fmt="o",
                    color=OI["blue"], ecolor=OI["blue"], ms=5, capsize=3)
        a1.text(ci[1] + 0.03, yi, f"n = {r['n_blocks']:,}", va="center",
                fontsize=8)
    a1.set_yticks(y, [lab for _, lab in strata])
    a1.set_ylim(-0.6, 2.6)
    a1.set_xlim(-0.78, 0.10)
    a1.axvline(0, color="0.4", lw=0.9, ls="--")
    a1.set_xlabel("RVI–NDVI Spearman ρ (RE, 95% CI)")
    a1.set_title("(a) Pooled, by block rice stratum", loc="left")
    for s in SITES:
        e = pooled["per_site_E1"][s]["rvi"]
        rho, ci = e["random_effects_rho"], e["random_effects_95ci"]
        a2.errorbar(RICE_SHARE[s], rho, yerr=[[rho - ci[0]], [ci[1] - rho]],
                    fmt="o", color=OI["vermillion"], ecolor=OI["vermillion"],
                    ms=5.5, capsize=3)
        a2.annotate(s, (RICE_SHARE[s], rho), textcoords="offset points",
                    xytext=(6, 6), fontsize=9, fontweight="bold")
    a2.axhline(0, color="0.4", lw=0.9, ls="--")
    a2.set_xlabel("Site rice share (2023 map)")
    a2.set_ylabel("E1 RVI–NDVI ρ (RE, 95% CI)")
    a2.set_title("(b) By site", loc="left")
    fig.suptitle("The RVI anomaly follows the rice gradient", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "fig4_rice_gradient")


# ---------------------------------------------------------------- Fig. 5
def bench_panel(ax, variant, title, show_labels=False):
    data = pooled["paired_benchmark"][variant]
    rows = []
    for s in SITES:
        r = data["per_site"][s]
        if r["status"] == "paired":
            rows.append((f"{s} {SITE_SHORT[s]}", r["paired_fisher_z_diff_mean"],
                         r["paired_fisher_z_diff_bootstrap_95ci"],
                         r["n_paired_blocks"], True))
        else:
            rows.append((f"{s} {SITE_SHORT[s]}", None, None, None, False))
    y = np.arange(len(rows) + 1)[::-1]
    for yi, (lab, est, ci, n, ok) in zip(y[1:], rows):
        if ok:
            ax.errorbar(est, yi, xerr=[[est - ci[0]], [ci[1] - est]], fmt="o",
                        color=OI["blue"], ecolor=OI["blue"], ms=4.5,
                        capsize=3, lw=1.1)
            ax.text(0.44, yi, f"{est:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]"
                    f"  (n = {n:,})", va="center", fontsize=7.8)
        else:
            ax.text(0.0, yi, "not estimable", va="center", ha="center",
                    fontsize=8.5, style="italic", color="0.45")
    est = data["pooled_mean_fisher_z_diff"]; ci = data["pooled_bootstrap_95ci"]
    ax.fill([ci[0], est, ci[1], est], [y[0], y[0] + 0.28, y[0], y[0] - 0.28],
            color=OI["vermillion"], alpha=0.85)
    ax.text(0.44, y[0], f"{est:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]"
            f"  (n = {data['n_paired_blocks_total']:,})",
            va="center", fontsize=7.8, fontweight="bold")
    ax.axvline(0, color="0.4", lw=0.9, ls="--")
    ax.set_xlim(-0.65, 1.30); ax.set_ylim(-0.6, len(rows) + 0.6)
    labels = ["Pooled"] + [r[0] for r in rows]
    ax.set_yticks(y, labels if show_labels else [])
    for tick, lab in zip(ax.get_yticklabels(), labels):
        if lab == "Pooled":
            tick.set_fontweight("bold")
    ax.set_title(title, loc="left")
    ax.set_xlabel("Paired Fisher-z difference (NISAR HV − Sentinel-1 VH)")


def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.4),
                             gridspec_kw={"wspace": 0.30})
    bench_panel(axes[0], "primary", "(a) Primary Sentinel-1 geometry",
                show_labels=True)
    bench_panel(axes[1], "all", "(b) All processed dates (sensitivity)")
    fig.suptitle("Paired benchmark: NISAR HV vs Sentinel-1 VH on identical "
                 "block-dates", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "fig5_paired_benchmark")


# ---------------------------------------------------------------- Fig. 6
def delta_bars(ax, task, metric, title, legend=False):
    d = ml["tasks"][task]["loso"]["deltas"]
    keys = [("C_minus_A", "C − A\n(+ NISAR)"), ("D_minus_C", "D − C\n(+ confounders)")]
    models = [("ridge", "Ridge", OI["blue"]), ("hgb", "HGB", OI["orange"])]
    x = np.arange(2); w = 0.36
    all_vals = []
    for i, (mk, lab, col) in enumerate(models):
        vals = [d[f"{k}|{mk}"][f"delta_{metric}_mean"] for k, _ in keys]
        all_vals += vals
        bars = ax.bar(x + (i - 0.5) * w, vals, width=w, color=col, label=lab)
        for b, v in zip(bars, vals):
            ax.annotate(f"{v:+.3f}", xy=(b.get_x() + b.get_width() / 2, v),
                        xytext=(0, 3 if v >= 0 else -3),
                        textcoords="offset points", ha="center",
                        va="bottom" if v >= 0 else "top", fontsize=8)
    lo, hi = min(all_vals + [0]), max(all_vals + [0])
    pad = 0.35 * (hi - lo) + 1e-9
    ax.set_ylim(lo - pad, hi + pad)
    ax.axhline(0, color="0.4", lw=0.9)
    ax.set_xticks(x, [lab for _, lab in keys])
    ax.set_title(title, loc="left")
    if legend:
        ax.legend(framealpha=0.9)


def fig6():
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 6.4))
    delta_bars(axes[0, 0], "ndvi_anomaly", "r2", "(a) NDVI anomaly: ΔR² (LOSO)",
               legend=True)
    axes[0, 0].set_ylabel("ΔR²")
    delta_bars(axes[0, 1], "ndvi_anomaly", "rmse", "(b) NDVI anomaly: ΔRMSE (LOSO)")
    axes[0, 1].set_ylabel("ΔRMSE")
    # Permutation importance: mean over LOSO folds of per-fold group means
    pi = ml["tasks"]["ndvi_anomaly"]["loso"]["permutation_importance"]
    groups = ["confounders", "sentinel1", "nisar"]
    labels = ["Confounders", "Sentinel-1", "NISAR"]
    means = [np.mean([f["groups"][g]["delta_rmse_mean"] for f in pi["per_fold"]])
             for g in groups]
    sds = [np.std([f["groups"][g]["delta_rmse_mean"] for f in pi["per_fold"]],
                  ddof=1) for g in groups]
    bars = axes[1, 0].barh(labels[::-1], means[::-1],
                           xerr=sds[::-1],
                           color=[OI["green"], OI["sky"], OI["vermillion"]],
                           capsize=3)
    for b, v, sd in zip(bars, means[::-1], sds[::-1]):
        axes[1, 0].text(v + sd + 0.002, b.get_y() + b.get_height() / 2,
                        f"{v:.3f}", va="center", fontsize=8.5)
    axes[1, 0].set_xlim(0, max(m + s for m, s in zip(means, sds)) * 1.25)
    axes[1, 0].set_xlabel("Permutation importance (ΔRMSE, full model, HGB)")
    axes[1, 0].set_title("(c) Group importance, NDVI anomaly", loc="left")
    delta_bars(axes[1, 1], "d_ndvi", "r2",
               "(d) First differences: ΔR² (LOSO, near-null)")
    axes[1, 1].set_ylabel("ΔR²")
    fig.suptitle("Machine-learning benchmark: added value of NISAR features",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    save(fig, "fig6_ml_benchmark")


# ---------------------------------------------------------------- tables
def fmt_rho(v):
    return f"{v:.3f}"


def fmt_ci(ci):
    return f"[{ci[0]:.3f}, {ci[1]:.3f}]"


def _md_table(df):
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |",
             "|" + "|".join(" --- " for _ in cols) + "|"]
    for _, row in df.iterrows():
        cells = [str(v).replace("|", "\\|") for v in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def write_table(df, name, md_title):
    df.to_csv(TBLDIR / f"{name}.csv", index=False)
    md = [f"# {md_title}", "", _md_table(df), ""]
    (TBLDIR / f"{name}.md").write_text("\n".join(md))
    print("wrote", name)


def table1():
    flows = pooled["analysis_set_flows"]
    mask_cov = {}
    for s in SITES:
        z = np.load(ROOT / "data" / "derived" / f"common_mask_{s}_optical.npz")
        mask_cov[s] = 100.0 * float(z["common"].mean())
        n_opt = len(z["dates"])
        flows[s]["n_optical_dates"] = n_opt
    rows = []
    for s in SITES:
        f = flows[s]
        geom, n_geom, n_s1 = S1_GEOM[s]
        lat, lon = CENTRE[s]
        rows.append({
            "Site": s, "Area": SITE_NAME[s],
            "Centre": f"{lat:.2f}°N, {lon:.2f}°E",
            "Rice share 2023": f"{RICE_SHARE[s]:.3f}",
            "Common-mask coverage (%)": f"{mask_cov[s]:.1f}",
            "Optical dates (Sentinel-2)": f["n_optical_dates"],
            "NISAR primary track": f["primary_track"],
            "NISAR primary-track dates": f["dates_primary"],
            "Sentinel-1 primary geometry": geom,
            "Sentinel-1 dates (primary geometry / all processed)":
                f"{n_geom} / {n_s1}",
            "Crop-panel blocks": f["blocks_crop_panel"],
            "Crop-panel block-dates": f["block_dates_primary"],
        })
    write_table(pd.DataFrame(rows), "table1_sites_inventory",
                "Table 1. Study sites and data inventory.")


def table2():
    rows = []
    for s in SITES:
        f = pooled["analysis_set_flows"][s]
        ess = audits[s]["ESS_ndvi"]
        for var, lab in [("hv_db", "HV"), ("hh_db", "HH"), ("rvi", "RVI")]:
            e = pooled["per_site_E1"][s][var]
            da = pooled["per_site_E1_double_anomaly"][s][var]
            rows.append({
                "Site": s, "Variable": lab, "Blocks": e["n_blocks"],
                "Block-dates": f["block_dates_primary"],
                "E1 median rho": fmt_rho(e["median_rho"]),
                "E1 random-effects rho": fmt_rho(e["random_effects_rho"]),
                "E1 RE 95% CI": fmt_ci(e["random_effects_95ci"]),
                "Double-anomaly RE rho": fmt_rho(da["random_effects_rho"]),
                "Double-anomaly RE 95% CI": fmt_ci(da["random_effects_95ci"]),
                "NDVI lag-1 autocorr.": f"{ess['mean_lag1_autocorr']:.3f}",
                "Mean T_eff per block": f"{ess['mean_T_eff_per_block']:.2f}",
                "Panel ESS (blocks x T_eff)":
                    f"{ess['n_blocks_used'] * ess['mean_T_eff_per_block']:.0f}",
            })
    for var, lab in [("hv_db", "HV"), ("hh_db", "HH"), ("rvi", "RVI")]:
        m1 = meta[(meta.estimand == "E1") & (meta.variable == var)].iloc[0]
        m2 = meta[(meta.estimand == "E1_double_anomaly")
                  & (meta.variable == var)].iloc[0]
        rows.append({
            "Site": "Pooled", "Variable": lab, "Blocks": "",
            "Block-dates": "",
            "E1 median rho": "",
            "E1 random-effects rho": fmt_rho(m1.pooled_rho),
            "E1 RE 95% CI": fmt_ci([m1.ci_lo, m1.ci_hi]),
            "Double-anomaly RE rho": fmt_rho(m2.pooled_rho),
            "Double-anomaly RE 95% CI": fmt_ci([m2.ci_lo, m2.ci_hi]),
            "NDVI lag-1 autocorr.": "", "Mean T_eff per block": "",
            "Panel ESS (blocks x T_eff)": "",
        })
    write_table(pd.DataFrame(rows), "table2_e1_panel",
                "Table 2. E1 within-block temporal association with NDVI "
                "per site and pooled.")


def _d1_cell(d):
    parts = []
    for key, lab in [("rice_dominant", "rice-dominant"), ("mixed", "mixed"),
                     ("low_rice", "low-rice")]:
        r = d["D1_ratio_trajectories_by_stratum"][key]["rvi"]
        parts.append(f"{lab} {r['random_effects_rho']:+.3f} "
                     f"{fmt_ci(r['random_effects_95ci'])} (n={r['n_blocks']:,})")
    return "; ".join(parts)


def _d2_cell(d):
    h = d["D2_moisture_attenuation"]["hh_db"]
    ci = h.get("attenuation_bootstrap_95ci")
    txt = f"HH attenuation {h['attenuation_frac']:.3f}"
    if ci and np.all(np.isfinite(ci)):
        txt += f" {fmt_ci(ci)}"
    if abs(h["beta_unadjusted"]) < 0.005:
        txt += " (unstable: near-zero unadjusted beta)"
    return txt


def _d3_cell(d):
    t = d["D3_flooding_window"]
    return (f"HH excess in-window minus outside {t['in_minus_out_db']:+.2f} dB "
            f"(bounded consistency only; left-censored; "
            f"{t['n_rice_blocks']} rice blocks)")


def _d5_cell(d):
    dd = d["D5_non_crop_controls"]
    if "per_site" in dd:  # pooled file nests per-site panels
        panel_sets = list(dd["per_site"].items())
    else:  # per-site file: the dict itself holds water/urban panels
        panel_sets = [("", dd)]
    fails, notes = [], []
    for site, pp in panel_sets:
        if not isinstance(pp, dict):
            continue
        for kind in ["water", "urban"]:
            p = pp.get(kind, {})
            if p.get("fail"):
                fails.append(f"{site} {kind}".strip())
            n = p.get("n_blocks")
            if n:
                rng = p.get("rvi_regional_range")
                lab = f"{site} {kind}".strip()
                if rng is not None and rng == rng:
                    notes.append(f"{lab}: n={n}, RVI range {rng:.3f}")
                else:
                    notes.append(f"{lab}: n={n}")
    if fails:
        return "FAIL: " + ", ".join(fails)
    return "Controls pass (no failure). " + "; ".join(notes)


def _d6_cell(d):
    dd = d["D6_wcm_term_shares"]
    hv_soil = []
    for key in ["low_rice", "mixed", "rice_dominant"]:
        if key in dd and "hv_lin" in dd[key]:
            hv_soil.append(dd[key]["hv_lin"]["peak_soil_share"])
    return (f"HV peak-season soil share {min(hv_soil):.2f}–{max(hv_soil):.2f} "
            "across strata (soil-dominant)")


def table3():
    rows = []
    for s in SITES + ["pooled"]:
        d = dtests[s]
        rows.append({
            "Scope": "Pooled (5 sites)" if s == "pooled" else s,
            "D1 ratio trajectories (RVI rho by stratum)": _d1_cell(d),
            "D2 moisture attenuation": _d2_cell(d),
            "D3 flooding window": _d3_cell(d),
            "D4 band comparison":
                "Paired benchmark, primary geometry — see Table 4",
            "D5 non-crop controls": _d5_cell(d),
            "D6 WCM term shares": _d6_cell(d),
            "Decision-table row matched":
                ("Row 2" if d["decision_table"]["conclusion"].startswith(
                    "Row 2") else "No row"),
        })
    write_table(pd.DataFrame(rows), "table3_d_tests",
                "Table 3. Discriminating tests D1–D6 per site and pooled.")


def table4():
    rows = []
    for variant, lab in [("primary", "Primary geometry"),
                         ("all", "All dates (sensitivity)")]:
        data = pooled["paired_benchmark"][variant]
        for s in SITES:
            r = data["per_site"][s]
            if r["status"] == "paired":
                rows.append({
                    "Variant": lab, "Site": s, "Status": "paired",
                    "Paired blocks": r["n_paired_blocks"],
                    "Paired block-dates": r["n_paired_block_dates"],
                    "NISAR HV median rho": fmt_rho(r["nisar_hv_median_rho"]),
                    "Sentinel-1 VH median rho": fmt_rho(r["s1_vh_median_rho"]),
                    "Paired Fisher-z difference":
                        f"{r['paired_fisher_z_diff_mean']:+.3f}",
                    "Bootstrap 95% CI":
                        fmt_ci(r["paired_fisher_z_diff_bootstrap_95ci"]),
                })
            else:
                rows.append({
                    "Variant": lab, "Site": s, "Status": "not estimable",
                    "Paired blocks": "", "Paired block-dates": "",
                    "NISAR HV median rho": "", "Sentinel-1 VH median rho": "",
                    "Paired Fisher-z difference": "", "Bootstrap 95% CI": "",
                })
        rows.append({
            "Variant": lab, "Site": "Pooled", "Status": "paired",
            "Paired blocks": data["n_paired_blocks_total"],
            "Paired block-dates": "",
            "NISAR HV median rho": "", "Sentinel-1 VH median rho": "",
            "Paired Fisher-z difference":
                f"{data['pooled_mean_fisher_z_diff']:+.3f}",
            "Bootstrap 95% CI": fmt_ci(data["pooled_bootstrap_95ci"]),
        })
    write_table(pd.DataFrame(rows), "table4_paired_benchmark",
                "Table 4. Paired NISAR vs Sentinel-1 benchmark.")


def table5():
    rows = []
    task_lab = {"ndvi_anomaly": "NDVI anomaly", "d_ndvi": "First differences"}
    abl_lab = {"A_s1_only": "A: Sentinel-1 only", "B_nisar_only": "B: NISAR only",
               "C_s1_nisar": "C: Sentinel-1 + NISAR",
               "D_full": "D: C + confounders"}
    for task in ["ndvi_anomaly", "d_ndvi"]:
        loso = ml["tasks"][task]["loso"]
        for model in ["ridge", "hgb"]:
            for abl in ["A_s1_only", "B_nisar_only", "C_s1_nisar", "D_full"]:
                r = loso["ablations"][f"{abl}|{model}"]
                rows.append({
                    "Task (LOSO)": task_lab[task],
                    "Model": "Ridge" if model == "ridge" else "HGB",
                    "Ablation": abl_lab[abl],
                    "RMSE (mean over 5 folds)": f"{r['rmse_mean']:.4f}",
                    "R2 (mean over 5 folds)": f"{r['r2_mean']:.3f}",
                    "Delta R2 vs A": "", "Delta RMSE vs A": "",
                })
            d = loso["deltas"]
            for key, lab in [("C_minus_A", "Delta C − A (adding NISAR)"),
                             ("D_minus_C", "Delta D − C (adding confounders)")]:
                dd = d[f"{key}|{model}"]
                rows.append({
                    "Task (LOSO)": task_lab[task],
                    "Model": "Ridge" if model == "ridge" else "HGB",
                    "Ablation": lab, "RMSE (mean over 5 folds)": "",
                    "R2 (mean over 5 folds)": "",
                    "Delta R2 vs A": f"{dd['delta_r2_mean']:+.3f}",
                    "Delta RMSE vs A": f"{dd['delta_rmse_mean']:+.4f}",
                })
    write_table(pd.DataFrame(rows), "table5_ml_benchmark",
                "Table 5. Machine-learning benchmark (leave-one-site-out).")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    print("figures done")
    table1(); table2(); table3(); table4(); table5()
    print("tables done")
