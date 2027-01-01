import csv
import hashlib
import re
import shutil
from pathlib import Path

source = Path.home() / "Downloads"
target = Path("data/raw")
target.mkdir(parents=True, exist_ok=True)

records = []

for file in sorted(source.glob("wirkst_export*.csv")):

    with file.open(encoding="latin-1", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        rows = [
            row for row in reader
            if (row.get("ATC-Code") or "").strip()
        ]

    codes = {row["ATC-Code"].strip() for row in rows}
    years = {row["Jahr"].strip() for row in rows}

    if not codes or len(years) != 1:
        raise ValueError(f"Invalid export: {file.name}")

    year = years.pop()

    if all(re.fullmatch(r"L01[A-Z]", c) for c in codes):
        group = "L01"
    elif all(re.fullmatch(r"L01FF\d{2}", c) for c in codes):
        group = "L01FF"
    else:
        raise ValueError(f"Unexpected ATC codes: {codes}")

    destination = target / f"{group}_{year}.csv"

    if destination.exists():
        if destination.read_bytes() != file.read_bytes():
            raise ValueError(f"Conflicting export: {destination}")
    else:
        shutil.copy2(file, destination)

    records.append({
        "group": group,
        "year": year,
        "source_file": file.name,
        "records": len(rows),
        "sha256": hashlib.sha256(file.read_bytes()).hexdigest()
    })

    print(f"{file.name:25} -> {destination.name:18} | {len(rows)} records")

expected = {
    (group, str(year))
    for group in ["L01", "L01FF"]
    for year in range(2016, 2026)
}

observed = {(r["group"], r["year"]) for r in records}

with (target / "manifest.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(sorted(records, key=lambda r: (r["group"], r["year"])))

print("\nUnique exports:", len(observed))
print("Missing exports:", sorted(expected - observed))
print("Total data records:", sum(r["records"] for r in records))

if observed != expected:
    raise SystemExit("Dataset coverage check failed.")

print("Dataset coverage: OK")
