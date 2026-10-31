
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "scholarships.csv"
DB_PATH = BASE_DIR / "journeyquest.db"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {CSV_PATH}")

with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
    records = list(csv.DictReader(file))

conn = sqlite3.connect(DB_PATH)

try:
    cursor = conn.cursor()

    for row in records:
        cursor.execute(
            """
            INSERT INTO scholarships (
                name, state, education_level, category,
                income_limit, minimum_marks, scholarship_type,
                benefit_amount, deadline, description,
                official_website, document_effort
            )
            SELECT ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM scholarships WHERE name = ?
            )
            """,
            (
                row["name"],
                row["state"],
                row["education_level"],
                row["category"],
                float(row["income_limit"])
                    if row["income_limit"] else None,
                float(row["minimum_marks"])
                    if row["minimum_marks"] else None,
                row["scholarship_type"],
                float(row["benefit_amount"] or 0),
                row["deadline"] or None,
                row["description"],
                row["official_website"],
                int(row["document_effort"] or 1),
                row["name"],
            ),
        )

    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM scholarships")
    total = cursor.fetchone()[0]

    print(f"Dataset processed: {len(records)} records")
    print(f"Total scholarships in database: {total}")

finally:
    conn.close()
