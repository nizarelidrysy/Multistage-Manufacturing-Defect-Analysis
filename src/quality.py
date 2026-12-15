import pandas as pd

from config import TABLES_DIR
from load_data import load_raw_data


def check_missing_and_zeros(df):
    """Count missing values and zeros in each numeric column."""
    numbers = df.select_dtypes("number")
    result = pd.DataFrame({
        "missing": numbers.isna().sum(),
        "zeros": (numbers == 0).sum(),
    })
    result["zeros_percent"] = (result["zeros"] / len(df) * 100).round(2)
    return result.sort_values("zeros", ascending=False)


def check_duplicates(df):
    """Count duplicated rows and timestamps, and list identical columns."""
    print("Duplicated rows       :", df.duplicated().sum())
    print("Duplicated timestamps :", df["time_stamp"].duplicated().sum())

    same_columns = df.columns[df.T.duplicated(keep=False)]
    print("Identical columns     :", list(same_columns))


def check_time_steps(df):
    """Count the number of seconds between consecutive rows."""
    times = pd.to_datetime(df["time_stamp"])
    steps = times.diff().dt.total_seconds()
    print("Time steps in seconds :")
    print(steps.value_counts())


def check_zero_setpoints(df):
    """Find rows where all Stage 1 setpoints are zero."""
    setpoints = [c for c in df.columns
                 if c.startswith("Stage1") and c.endswith(".Setpoint")]
    actuals = [c for c in df.columns
               if c.startswith("Stage1") and c.endswith(".Actual")]

    zero_setpoints = (df[setpoints] == 0).all(axis=1)
    zero_actuals = (df[actuals] == 0).all(axis=1)

    print("Rows with all setpoints = 0 :", zero_setpoints.sum())
    print("Rows with all actuals = 0   :", zero_actuals.sum())
    print("Rows with both              :", (zero_setpoints & zero_actuals).sum())


if __name__ == "__main__":
    data = load_raw_data()

    quality = check_missing_and_zeros(data)
    print("Total missing values  :", quality["missing"].sum())
    print(quality.head(10))
    quality.to_csv(TABLES_DIR / "missing_and_zeros.csv")

    check_duplicates(data)
    check_time_steps(data)
    check_zero_setpoints(data)