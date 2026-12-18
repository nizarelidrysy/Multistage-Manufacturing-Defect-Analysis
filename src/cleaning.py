import pandas as pd

from config import CLEAN_DATA_FILE
from load_data import load_raw_data

MIN_VALID_MM = 0.01
COMBINER_TEMP = "FirstStage.CombinerOperation.Temperature1.U.Actual"
FEEDERS = [
    "Machine2.RawMaterialFeederParameter.U.Actual",
    "Machine3.RawMaterialFeederParameter.U.Actual",
]


def clean_time(df):
    """R1 and R2: convert the time and mark repeated timestamps."""
    df["time_stamp"] = pd.to_datetime(df["time_stamp"])
    df["is_duplicate_time"] = df["time_stamp"].duplicated()
    return df


def clean_outputs(df):
    """R3 and R4: mark invalid setpoints and measurements as missing."""
    setpoints = [c for c in df.columns
                 if c.startswith("Stage1") and c.endswith(".Setpoint")]
    actuals = [c for c in df.columns
               if ".Output." in c and c.endswith(".Actual")]

    df[setpoints] = df[setpoints].mask(df[setpoints] == 0)
    df[actuals] = df[actuals].mask(df[actuals] < MIN_VALID_MM)
    return df


def clean_machines(df):
    """R5, R6 and R7: clean the machine variables."""
    df[FEEDERS] = df[FEEDERS].mask(df[FEEDERS] == 0)
    df[COMBINER_TEMP] = df[COMBINER_TEMP].mask(df[COMBINER_TEMP] == 45.3)
    df = df.drop(columns="Machine4.Temperature4.C.Actual")
    return df


def clean_data(df):
    """Apply all cleaning rules to a copy of the data."""
    df = df.copy()
    df = clean_time(df)
    df = clean_outputs(df)
    df = clean_machines(df)
    return df


if __name__ == "__main__":
    raw = load_raw_data()
    clean = clean_data(raw)

    print("Raw shape       :", raw.shape)
    print("Clean shape     :", clean.shape)
    print("Duplicate times :", clean["is_duplicate_time"].sum())
    print("Missing before  :", raw.isna().sum().sum())
    print("Missing after   :", clean.isna().sum().sum())

    clean.to_csv(CLEAN_DATA_FILE, index=False)
    print("File saved      :", CLEAN_DATA_FILE.exists())