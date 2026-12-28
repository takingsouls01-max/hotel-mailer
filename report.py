"""Owner report: python report.py   (add --all to include test-mode rows)"""
import sys

import feedback_db as db

include_test = "--all" in sys.argv
conn = db.get_conn()
modes = ("live", "test") if include_test else ("live",)
marks = ",".join("?" * len(modes))

rows = conn.execute(
    f"SELECT * FROM feedback WHERE mode IN ({marks}) ORDER BY created_at DESC", modes
).fetchall()
answered = [r for r in rows if r["rating"] is not None]

print(f"Feedback requests sent: {len(rows)}")
print(f"Answered:               {len(answered)}")
if answered:
    avg = sum(r["rating"] for r in answered) / len(answered)
    print(f"Average rating:         {avg:.2f} / 5\n")
    for star in range(5, 0, -1):
        count = sum(1 for r in answered if r["rating"] == star)
        print(f"  {star} stars  {'#' * count} ({count})")
    print("\nLatest comments:")
    for r in answered[:10]:
        if r["comment"]:
            print(f"  [{r['rating']}/5] {r['name']}: {r['comment']}")
    low = [r for r in answered if r["rating"] <= 2]
    if low:
        print(f"\nNeeds follow-up ({len(low)} low rating{'s' if len(low) > 1 else ''}):")
        for r in low:
            print(f"  {r['name']} <{r['email']}> - {r['rating']}/5")
else:
    print("\nNo answers yet." + ("" if include_test else " (use --all to include test mode)"))
