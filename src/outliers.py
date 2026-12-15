import pandas as pd

from config import TABLES_DIR
from load_data import load_raw_data

WINDOW = 11
SPIKE_FACTOR = 6


def find_negatives(df):
    """Count negative values in each output measurement."""
    outputs = [c for c in df.columns if ".Output." in c and c.endswith(".Actual")]
    result = pd.DataFrame({
        "negatives": (df[outputs] < 0).sum(),
        "minimum": df[outputs].min(),
    })
    return result[result["negatives"] > 0]


def count_iqr_outliers(values):
    """Count values outside the IQR limits."""
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    low = q1 - 1.5 * iqr
    high = q3 + 1.5 * iqr
    return ((values < low) | (values > high)).sum()


def find_spikes(values):
    """Mark values far from the median of their neighbours."""
    local_median = values.rolling(WINDOW, center=True, min_periods=1).median()
    distance = (values - local_median).abs()
    limit = SPIKE_FACTOR * values.std()
    return distance > limit


def check_outliers(df):
    """Create a table with outliers and spikes for each Actual column."""
    rows = []
    for column in df.columns:
        if column.endswith(".Actual"):
            values = df[column]
            spikes = find_spikes(values)
            rows.append({
                "column": column,
                "iqr_outliers": count_iqr_outliers(values),
                "spikes": spikes.sum(),
                "spikes_at_zero": (spikes & (values == 0)).sum(),
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    data = load_raw_data()

    negatives = find_negatives(data)
    print("Total negatives :", negatives["negatives"].sum())
    print("Largest negatives :")
    print(negatives.sort_values("minimum").head(5))

    outliers = check_outliers(data)
    print("Columns with the most spikes :")
    print(outliers.sort_values("spikes", ascending=False).head(10).to_string(index=False))

    negatives.to_csv(TABLES_DIR / "negatives.csv")
    outliers.to_csv(TABLES_DIR / "outliers.csv", index=False)