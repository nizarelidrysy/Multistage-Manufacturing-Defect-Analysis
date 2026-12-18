import matplotlib.pyplot as plt
import pandas as pd

from config import FIGURES_DIR, TABLES_DIR
from load_data import load_clean_data

BLUE = "#257de0"
ORANGE = "#f47230"
GRID = "#e7e7e7"

TIME_COLUMNS = {
    "AmbientConditions.AmbientHumidity.U.Actual": "Ambient humidity",
    "AmbientConditions.AmbientTemperature.U.Actual": "Ambient temperature",
    "Machine1.MaterialPressure.U.Actual": "Machine 1 - Material pressure",
    "Machine3.MotorAmperage.U.Actual": "Machine 3 - Motor amperage",
    "FirstStage.CombinerOperation.Temperature2.U.Actual": "Combiner - Temperature 2",
    "Machine4.ExitTemperature.U.Actual": "Machine 4 - Exit temperature",
}


def plot_stage_bars(labels, stage1, stage2, title, x_label, file_name):
    """Draw horizontal bars to compare Stage 1 and Stage 2."""
    positions = range(len(labels))
    fig, ax = plt.subplots(figsize=(9, 8))

    ax.barh([p - 0.2 for p in positions], stage1, height=0.36,
            color=BLUE, label="Stage 1")
    ax.barh([p + 0.2 for p in positions], stage2, height=0.36,
            color=ORANGE, label="Stage 2")

    ax.set_yticks(positions, labels)
    ax.invert_yaxis()
    ax.set_title(title, loc="left")
    ax.set_xlabel(x_label + "\n* less than 50 % valid values in at least one stage")
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0.75, 1.0), ncols=2, frameon=False)

    fig.savefig(FIGURES_DIR / file_name, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_over_time(df):
    """Draw the one-minute mean of six variables over time."""
    minute = df.set_index("time_stamp")[list(TIME_COLUMNS)].resample("1min").mean()
    hours = minute.index.hour + minute.index.minute / 60
    fig, axes = plt.subplots(3, 2, figsize=(12, 9), sharex=True)

    for ax, column in zip(axes.flat, TIME_COLUMNS):
        ax.plot(hours, minute[column], color=BLUE, linewidth=1.5)
        ax.set_title(TIME_COLUMNS[column], loc="left")
        ax.grid(color=GRID)
        ax.spines[["top", "right"]].set_visible(False)

    for ax in axes[-1]:
        ax.set_xlabel("Hour of the day (6 March 2019)")

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "machines_over_time.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    comparison = pd.read_csv(TABLES_DIR / "stage_comparison.csv")
    tolerance = pd.read_csv(TABLES_DIR / "out_of_tolerance.csv")

    labels = []
    for name, reliable in zip(comparison["measurement"], comparison["reliable"]):
        labels.append(name if reliable else name + " *")

    rate1 = tolerance.loc[tolerance["stage"] == "Stage1", "out_5pct"]
    rate2 = tolerance.loc[tolerance["stage"] == "Stage2", "out_5pct"]

    plot_stage_bars(labels, rate1, rate2,
                    "Out-of-tolerance rate (provisional 5 %)",
                    "% of valid measurements", "out_of_tolerance.png")
    plot_stage_bars(labels, comparison["Stage1_error_mm"],
                    comparison["Stage2_error_mm"],
                    "Mean absolute error by point",
                    "mm", "stage_comparison.png")
    plot_over_time(load_clean_data())

    print("Figures saved :", len(list(FIGURES_DIR.glob("*.png"))))