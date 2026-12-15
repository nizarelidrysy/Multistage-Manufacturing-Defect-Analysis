import pandas as pd

from config import RAW_DATA_FILE


def load_raw_data():
    """Load the raw manufacturing CSV file."""
    df = pd.read_csv(RAW_DATA_FILE)
    return df


if __name__ == "__main__":
    data = load_raw_data()

    print("Shape :", data.shape)
    print("First 5 column names :", list(data.columns[:5]))
    print(data.iloc[:5, :3])