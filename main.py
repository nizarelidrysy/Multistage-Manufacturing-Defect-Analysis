import subprocess
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"

SCRIPTS = [
    "audit.py",
    "quality.py",
    "outliers.py",
    "cleaning.py",
    "errors.py",
    "tolerance.py",
    "descriptive.py",
    "plots.py",
]


def run_script(script_name):
    """Run one Python script and stop if it fails."""
    print(f"\n===== {script_name} =====", flush=True)
    subprocess.run([sys.executable, str(SRC_DIR / script_name)], check=True)


if __name__ == "__main__":
    for script in SCRIPTS:
        run_script(script)

    print("\n.CSV cleaned successfully.")