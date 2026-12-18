from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA_FILE = PROJECT_ROOT / "data" / "raw" / "Multistage-Manufacturing-Facility.csv"
NOTES_FILE = PROJECT_ROOT / "docs" / "notes_on_dataset.txt"
TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
CLEAN_DATA_FILE = PROJECT_ROOT / "data" / "processed" / "cleaned_manufacturing.csv"
ERRORS_FILE = PROJECT_ROOT / "data" / "processed" / "errors.csv"

if __name__ == "__main__":
    print("Project root :", PROJECT_ROOT)
    print("CSV found    :", RAW_DATA_FILE.exists())
    print("Notes found  :", NOTES_FILE.exists())
    print("Clean found  :", CLEAN_DATA_FILE.exists())