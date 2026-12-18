import pandas as pd

from config import TABLES_DIR
from load_data import load_clean_data

TOLERANCE_PERCENTS = [3, 5, 10]
MIN_TOLERANCE_MM = 0.10


def calculate_tolerance(setpoint, percent):
    """Return the provisional tolerance in mm."""
    return max(round(setpoint * percent / 100, 6), MIN_TOLERANCE_MM)


def calculate_rate(absolute_error, tolerance):
    """Return the percentage of valid measurements out of tolerance."""
    valid = absolute_error.dropna()
    return (valid > tolerance).mean() * 100


def build_tolerance_table(df):
    """Calculate out-of-tolerance rates for the 30 measurements."""
    rows = []
    for stage in ["Stage1", "Stage2"]:
        for number in range(15):
            name = f"{stage}.Output.Measurement{number}.U"
            actual = df[f"{name}.Actual"]
            setpoint = df[f"{name}.Setpoint"].max()
            absolute_error = (actual - setpoint).abs().round(6)

            row = {
                "stage": stage,
                "measurement": f"M{number}",
                "setpoint": setpoint,
                "valid_percent": actual.notna().mean() * 100,
            }
            for percent in TOLERANCE_PERCENTS:
                tolerance = calculate_tolerance(setpoint, percent)
                row[f"out_{percent}pct"] = calculate_rate(absolute_error, tolerance)
            rows.append(row)
    return pd.DataFrame(rows).round(2)


if __name__ == "__main__":
    data = load_clean_data()
    table = build_tolerance_table(data)

    print(table.to_string(index=False))
    table.to_csv(TABLES_DIR / "out_of_tolerance.csv", index=False)