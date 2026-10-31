"""
Run this next to journeyquest.db:

    python check_scholarships.py

It prints every scholarship and flags anything that keeps the
Funding Distribution and Upcoming Deadlines charts empty.
It only READS the database. Nothing is changed.
"""

import sqlite3
from datetime import date
from pathlib import Path

db_path = Path(__file__).resolve().parent / "journeyquest.db"

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

rows = conn.execute("""
    SELECT id, name, state, benefit_amount, deadline
    FROM scholarships
    ORDER BY id
""").fetchall()

conn.close()

today = date.today()

no_amount = 0
no_deadline = 0
bad_format = 0
past_deadline = 0
good_deadline = 0

print(f"Total scholarships: {len(rows)}\n")

for row in rows:
    problems = []

    amount = row["benefit_amount"] or 0
    if amount <= 0:
        problems.append("benefit_amount is 0/blank")
        no_amount += 1

    deadline = (row["deadline"] or "").strip()
    if not deadline:
        problems.append("deadline is blank")
        no_deadline += 1
    else:
        try:
            d = date.fromisoformat(deadline)
            if d < today:
                problems.append("deadline is in the past")
                past_deadline += 1
            else:
                good_deadline += 1
        except ValueError:
            problems.append("deadline not in YYYY-MM-DD format")
            bad_format += 1

    status = "OK" if not problems else "; ".join(problems)
    print(
        f"[{row['id']:>3}] {row['name'][:45]:<45} | "
        f"{row['state']:<12} | amount={amount:<8} | "
        f"deadline={deadline or '-':<12} | {status}"
    )

print("\n----- SUMMARY -----")
print(f"Missing benefit amount (hidden from Funding chart): {no_amount}")
print(f"Blank deadline:                                     {no_deadline}")
print(f"Wrong date format (needs YYYY-MM-DD):               {bad_format}")
print(f"Deadline already passed:                            {past_deadline}")
print(f"Valid upcoming deadlines (shown in chart):          {good_deadline}")