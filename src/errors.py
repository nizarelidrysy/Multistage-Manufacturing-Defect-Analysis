import pandas as pd

from config import ERRORS_FILE, TABLES_DIR
from load_data import load_clean_data


def calculate_errors(df):
    """Calculate signed and absolute errors for the 30 measurements."""
    errors = {"time_stamp": df["time_stamp"]}

    for stage in ["Stage1", "Stage2"]:
        for number in range(15):
            name = f"{stage}.Output.Measurement{number}.U"
            signed = df[f"{name}.Actual"] - df[f"{name}.Setpoint"]

            errors[f"{stage}.M{number}.SignedError"] = signed
            errors[f"{stage}.M{number}.AbsoluteError"] = signed.abs()

    return pd.DataFrame(errors)


def summarize_errors(errors):
    """Create a table with the mean errors of each measurement."""
    rows = []
    for stage in ["Stage1", "Stage2"]:
        for number in range(15):
            signed = errors[f"{stage}.M{number}.SignedError"]
            absolute = errors[f"{stage}.M{number}.AbsoluteError"]
            rows.append({
                "stage": stage,
                "measurement": f"M{number}",
                "mean_signed_error": signed.mean(),
                "mean_absolute_error": absolute.mean(),
                "valid_percent": signed.notna().mean() * 100,
            })
    return pd.DataFrame(rows).round(2)


if __name__ == "__main__":
    data = load_clean_data()
    errors = calculate_errors(data)
    summary = summarize_errors(errors)

    print("Errors shape :", errors.shape)
    print(summary.to_string(index=False))

    errors.to_csv(ERRORS_FILE, index=False)
    summary.to_csv(TABLES_DIR / "errors_summary.csv", index=False)