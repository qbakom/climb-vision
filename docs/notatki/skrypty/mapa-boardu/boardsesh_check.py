"""Cross-check boardsesh MOONBOARD_CELL_SETS layout 2 (MoonBoard 2016) vs hold-setup PDF set membership.
Usage: python3 -I boardsesh_check.py <moonboard-cell-sets.ts> <pdf_layout.json>
"""
import sys, re, json
from collections import Counter

ts = open(sys.argv[1], encoding="utf-8").read()
pdf = json.load(open(sys.argv[2]))["pdf"]
COLS = "ABCDEFGHIJK"
pdf_pos = {v[0]: int(k) for k, v in pdf.items()}

# extract block "  2: { ... },"
m = re.search(r"\n  2: \{(.*?)\n  \},", ts, re.S)
block = m.group(1)
cells = {int(a): int(b) for a, b in re.findall(r"(\d+):\s*(\d+)", block)}
print("layout 2 cells:", len(cells), "set counts:", Counter(cells.values()))

def pid_to_pos(pid):
    return COLS[(pid - 1) % 11] + str((pid - 1) // 11 + 1)

SETNAME = {2: "Hold Set A", 3: "Hold Set B", 4: "Original School Holds"}
def pdf_set(n):
    return "Original School Holds" if n <= 40 else ("Hold Set A" if n <= 99 else "Hold Set B")

pos = {pid_to_pos(c): s for c, s in cells.items()}
print("positions equal to PDF:", set(pos) == set(pdf_pos))
mism = [(p, SETNAME[s], pdf_set(pdf_pos[p])) for p, s in pos.items() if p in pdf_pos and SETNAME[s] != pdf_set(pdf_pos[p])]
print("set mismatches:", mism)
