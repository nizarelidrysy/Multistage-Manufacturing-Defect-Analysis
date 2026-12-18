import pandas as pd

from config import TABLES_DIR
from load_data import load_clean_data

MIN_VALID_PERCENT = 50


def describe_columns(df):
    """Calculate descriptive statistics for each Actual column."""
    actuals = [c for c in df.columns if c.endswith(".Actual")]
    stats = df[actuals].agg(["mean", "median", "std", "min", "max"])
    return stats.T.round(2)


def compare_stages(df):
    """Compare the errors of Stage 1 and Stage 2 for each measurement."""
    rows = []
    for number in range(15):
        row = {"measurement": f"M{number}"}
        reliable = True

        for stage in ["Stage1", "Stage2"]:
            name = f"{stage}.Output.Measurement{number}.U"
            actual = df[f"{name}.Actual"]
            setpoint = df[f"{name}.Setpoint"].max()
            mean_error = (actual - setpoint).abs().mean()

            row[f"{stage}_error_mm"] = mean_error
            row[f"{stage}_error_pct"] = mean_error / setpoint * 100
            row[f"{stage}_std"] = actual.std()

            if actual.notna().mean() * 100 < MIN_VALID_PERCENT:
                reliable = False

        row["reliable"] = reliable
        rows.append(row)
    return pd.DataFrame(rows).round(2)


if __name__ == "__main__":
    data = load_clean_data()

    stats = describe_columns(data)
    outputs = stats[stats.index.str.contains("Output")]
    print(outputs.to_string())

    comparison = compare_stages(data)
    print(comparison.to_string(index=False))

    reliable = comparison[comparison["reliable"]]
    better_mm = reliable["Stage2_error_mm"] < reliable["Stage1_error_mm"]
    better_pct = reliable["Stage2_error_pct"] < reliable["Stage1_error_pct"]
    print("Reliable points                :", len(reliable))
    print("Smaller error in Stage2 (mm)   :", better_mm.sum())
    print("Smaller error in Stage2 (pct)  :", better_pct.sum())

    stats.to_csv(TABLES_DIR / "descriptive_stats.csv")
    comparison.to_csv(TABLES_DIR / "stage_comparison.csv", index=False)