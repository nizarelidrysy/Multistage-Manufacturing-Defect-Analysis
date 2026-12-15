import pandas as pd

from config import TABLES_DIR
from load_data import load_raw_data


def get_category(column_name):
    """Return the category of a column, based on its name."""
    if column_name.endswith(".Setpoint"):
        return "setpoint"
    elif column_name.endswith(".C.Actual"):
        return "controlled"
    elif column_name.endswith(".U.Actual"):
        return "uncontrolled"
    elif "RawMaterial.Property" in column_name:
       
        return "raw_material"
    else:
        return "other"


def audit_columns(df):
    """Create a table that describes each column."""
    audit = pd.DataFrame({
        "column": df.columns,
        "dtype": df.dtypes.astype(str).values,
    })
    audit["category"] = audit["column"].apply(get_category)
    return audit


if __name__ == "__main__":
    data = load_raw_data()
    print("Shape :", data.shape)

    audit = audit_columns(data)
    print(audit["dtype"].value_counts())
    print(audit["category"].value_counts())

    audit.to_csv(TABLES_DIR / "columns_audit.csv", index=False)