from pathlib import Path

root = Path(__file__).resolve().parent

directories = (
    "data/raw",
    "data/processed",
    "notebooks",
    "src",
    "sql",
    "dashboards",
    "visualisations",
    "reports",
    "tests",
)

for directory in directories:
    (root / directory).mkdir(parents=True, exist_ok=True)