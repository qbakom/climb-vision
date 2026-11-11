"""Aggregate-only summary of participant_form_data.csv (no per-person rows except the
non-identifying recording notes column).

Usage: python3 -I participants_aggregate.py <wayup-sample dir>
"""
import csv
import os
import re
import statistics as st
import sys
from collections import Counter

path = os.path.join(sys.argv[1], "participant_form_data.csv")
rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
print("columns:", list(rows[0].keys()))
print("n rows:", len(rows))


def num(s):
    m = re.search(r"\d+(\.\d+)?", s or "")
    return float(m.group()) if m else None


h = [num(r["height (in cm)"]) for r in rows]
h = [x for x in h if x is not None]
print("height cm: min", min(h), "max", max(h), "mean", round(st.mean(h), 2))
for col in ("Age", "gender", "For how long have you been climbing?", "How often do you climb?",
            "Do you prefer rope climbing or bouldering?", "Do you mostly climb in the gym or outdoors?"):
    print(f"{col}: {dict(Counter(r[col].strip() for r in rows))}")
print("Participant ID values:", [r["Participant ID"] for r in rows])
print("notes column (recording notes):")
for r in rows:
    print("  ", r["Participant ID"], "|", " ".join(r["notes"].split()))
