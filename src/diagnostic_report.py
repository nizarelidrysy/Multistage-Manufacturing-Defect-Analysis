"""Diagnostic analysis & visualization script (Member 2: Mohamed Lamrani Hnini).

Uses only standard library + numpy + matplotlib (no pandas required).
Reads cleaned_manufacturing.csv and Member 1 output tables, computes
root-cause correlations, and generates pie charts and pillar (bar) charts.
"""

import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_FILE = PROJECT_ROOT / "data" / "processed" / "cleaned_manufacturing.csv"
ERRORS_SUMMARY = PROJECT_ROOT / "outputs" / "tables" / "errors_summary.csv"
TOLERANCE_FILE = PROJECT_ROOT / "outputs" / "tables" / "out_of_tolerance.csv"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"

BLUE = "#257de0"
ORANGE = "#f47230"
GREEN = "#2ea043"
RED = "#d93f3c"
AMBER = "#e3a008"
GRAY = "#8c959f"
GRID = "#e7e7e7"


def load_csv_columns(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = {name: [] for name in reader.fieldnames}
        for row in reader:
            for name in reader.fieldnames:
                cols[name].append(row[name])
    return cols


def to_float_array(values):
    arr = np.empty(len(values), dtype=float)
    for i, v in enumerate(values):
        if v == "" or v is None:
            arr[i] = np.nan
        else:
            try:
                arr[i] = float(v)
            except ValueError:
                arr[i] = np.nan
    return arr


def pearson_corr(x, y):
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 50:
        return np.nan
    xm = x[mask]
    ym = y[mask]
    if np.std(xm) == 0 or np.std(ym) == 0:
        return np.nan
    return float(np.corrcoef(xm, ym)[0, 1])


def plot_pie_overview(tol_cols):
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # Pie 1: Cleaned output measurements validity (R4: 78,732 invalid of 422,640 output cells)
    total_output_cells = 14088 * 30
    invalid_r4 = 78732
    valid_cells = total_output_cells - invalid_r4
    axes[0].pie(
        [valid_cells, invalid_r4],
        labels=["Valid\n(81.37%)", "Invalid / NaN\n(18.63%)"],
        colors=[GREEN, RED],
        startangle=90,
        explode=(0, 0.05),
        autopct="%1.1f%%",
        textprops={"fontsize": 10},
    )
    axes[0].set_title("Output Measurements After Cleaning\n(422,640 total cells)", fontsize=11, fontweight="bold")

    # Pie 2: Stage 1 defect severity (provisional 5% tolerance, all 15 points)
    stages = tol_cols["stage"]
    out5 = [float(v) for v in tol_cols["out_5pct"]]
    valid_pct = [float(v) for v in tol_cols["valid_percent"]]

    def tier_counts(target_stage):
        low = mod = sev = unrel = 0
        for s, o, vp in zip(stages, out5, valid_pct):
            if s != target_stage:
                continue
            if vp < 50:
                unrel += 1
            elif o < 5:
                low += 1
            elif o < 75:
                mod += 1
            else:
                sev += 1
        return [low, mod, sev, unrel]

    s1_counts = tier_counts("Stage1")
    s2_counts = tier_counts("Stage2")
    pie_labels = ["Low (<5%)", "Moderate (5–75%)", "Severe (>75%)", "Low data (<50% valid)"]
    pie_colors = [GREEN, AMBER, RED, GRAY]

    def make_autopct(values):
        def autopct(pct):
            total = sum(values)
            val = int(round(pct * total / 100.0))
            return f"{val}" if val > 0 else ""
        return autopct

    axes[1].pie(
        s1_counts,
        labels=pie_labels,
        colors=pie_colors,
        startangle=90,
        autopct=make_autopct(s1_counts),
        textprops={"fontsize": 9},
    )
    axes[1].set_title("Stage 1 Defect Tiers\n(15 measurements, 5% tolerance)", fontsize=11, fontweight="bold")

    axes[2].pie(
        s2_counts,
        labels=pie_labels,
        colors=pie_colors,
        startangle=90,
        autopct=make_autopct(s2_counts),
        textprops={"fontsize": 9},
    )
    axes[2].set_title("Stage 2 Defect Tiers\n(15 measurements, 5% tolerance)", fontsize=11, fontweight="bold")

    fig.suptitle("Data Quality & Defect Severity Overview", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "defect_pie_overview.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_pillar_errors(err_cols):
    labels = [f"M{i}" for i in range(15)]
    s1_mae = []
    s2_mae = []
    s1_signed = []
    s2_signed = []
    for i in range(15):
        m = f"M{i}"
        for st, meas, mae, sgn in zip(
            err_cols["stage"],
            err_cols["measurement"],
            err_cols["mean_absolute_error"],
            err_cols["mean_signed_error"],
        ):
            if meas == m and st == "Stage1":
                s1_mae.append(float(mae))
                s1_signed.append(float(sgn))
            elif meas == m and st == "Stage2":
                s2_mae.append(float(mae))
                s2_signed.append(float(sgn))

    x = np.arange(15)
    w = 0.38

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Top pillar chart: MAE
    axes[0].bar(x - w / 2, s1_mae, w, color=BLUE, label="Stage 1")
    axes[0].bar(x + w / 2, s2_mae, w, color=ORANGE, label="Stage 2")
    axes[0].set_ylabel("Mean Absolute Error (mm)")
    axes[0].set_title("Pillar Chart: Mean Absolute Error by Measurement (Stage 1 vs Stage 2)", loc="left", fontweight="bold")
    axes[0].grid(axis="y", color=GRID)
    axes[0].set_axisbelow(True)
    axes[0].spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False)

    # Bottom pillar chart: Signed Error (shows bias direction)
    axes[1].bar(x - w / 2, s1_signed, w, color=BLUE, label="Stage 1")
    axes[1].bar(x + w / 2, s2_signed, w, color=ORANGE, label="Stage 2")
    axes[1].axhline(0, color="#333333", linewidth=0.8)
    axes[1].set_xticks(x, labels)
    axes[1].set_ylabel("Mean Signed Error (mm)")
    axes[1].set_title("Pillar Chart: Signed Error Bias (Actual − Setpoint) — Negative = Undersized", loc="left", fontweight="bold")
    axes[1].grid(axis="y", color=GRID)
    axes[1].set_axisbelow(True)
    axes[1].spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "defect_pillar_errors.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def short_name(col):
    return (
        col.replace("AmbientConditions.", "Ambient.")
        .replace("FirstStage.CombinerOperation.", "Combiner.")
        .replace(".U.Actual", "")
        .replace(".C.Actual", "")
        .replace("RawMaterialFeederParameter", "Feeder")
        .replace("RawMaterial.Property", "RawMat.Prop")
        .replace("MaterialTemperature", "MatTemp")
        .replace("MaterialPressure", "MatPress")
        .replace("ExitTemperature", "ExitTemp")
        .replace("MotorAmperage", "MotorAmp")
        .replace("Temperature", "Temp")
    )


def compute_and_plot_correlations(data_cols):
    feature_cols = [
        c for c in data_cols
        if c not in ("time_stamp", "is_duplicate_time")
        and ".Output." not in c
        and c.endswith(".Actual")
    ]
    features = {c: to_float_array(data_cols[c]) for c in feature_cols}

    target_points = [
        ("Stage1", "M1"),
        ("Stage1", "M14"),
        ("Stage1", "M6"),
        ("Stage1", "M2"),
        ("Stage1", "M10"),
        ("Stage1", "M0"),
        ("Stage2", "M1"),
        ("Stage2", "M14"),
    ]

    summary_rows = []
    top_by_target = {}
    for stage, meas in target_points:
        num = meas[1:]
        act_col = f"{stage}.Output.Measurement{num}.U.Actual"
        sp_col = f"{stage}.Output.Measurement{num}.U.Setpoint"
        err = to_float_array(data_cols[act_col]) - to_float_array(data_cols[sp_col])

        corrs = []
        for fc in feature_cols:
            # Stage 1 outputs should only correlate with Stage 1 + ambient + combiner features
            if stage == "Stage1" and (fc.startswith("Machine4") or fc.startswith("Machine5")):
                continue
            r = pearson_corr(features[fc], err)
            if np.isfinite(r):
                corrs.append((fc, r))

        corrs.sort(key=lambda t: abs(t[1]), reverse=True)
        top_by_target[(stage, meas)] = corrs[:8]
        for fc, r in corrs[:5]:
            summary_rows.append({
                "stage": stage,
                "measurement": meas,
                "feature": fc,
                "pearson_r": round(r, 4),
            })

    # Write CSV
    out_csv = TABLES_DIR / "top_defect_correlations.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["stage", "measurement", "feature", "pearson_r"])
        writer.writeheader()
        writer.writerows(summary_rows)

    # Pillar chart: top 8 drivers for Stage 1 M1 and Stage 1 M14
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    for ax, key, title in [
        (axes[0], ("Stage1", "M1"), "Stage 1 — M1 Error Drivers (MAE = 8.87 mm)"),
        (axes[1], ("Stage1", "M14"), "Stage 1 — M14 Error Drivers (MAE = 2.29 mm)"),
    ]:
        items = top_by_target[key]
        names = [short_name(fc) for fc, _ in items]
        vals = [r for _, r in items]
        colors = [RED if v < 0 else BLUE for v in vals]
        x = np.arange(len(names))
        ax.bar(x, vals, color=colors, width=0.6)
        ax.axhline(0, color="#333333", linewidth=0.8)
        ax.set_xticks(x, names, rotation=35, ha="right", fontsize=8.5)
        ax.set_ylabel("Pearson Correlation (r) with Signed Error")
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_ylim(-0.7, 0.7)
        ax.grid(axis="y", color=GRID)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)

    fig.suptitle("Pillar Chart: Top Sensor & Material Correlations with Major Stage 1 Defects", fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "defect_pillar_root_causes.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    # Print summary to console
    print("=== TOP CORRELATIONS WITH SIGNED ERROR ===")
    for row in summary_rows:
        print(f"{row['stage']} {row['measurement']:>3} | r={row['pearson_r']:+.4f} | {short_name(row['feature'])}")


if __name__ == "__main__":
    print("Loading data...")
    tol_cols = load_csv_columns(TOLERANCE_FILE)
    err_cols = load_csv_columns(ERRORS_SUMMARY)
    data_cols = load_csv_columns(CLEAN_FILE)

    print("Generating pie charts...")
    plot_pie_overview(tol_cols)
    print("Generating pillar error chart...")
    plot_pillar_errors(err_cols)
    print("Computing correlations and generating root-cause pillar chart...")
    compute_and_plot_correlations(data_cols)
    print("Done.")
