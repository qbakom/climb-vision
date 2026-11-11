"""Summarise the MoonBoard 2024 JSON-lines files shipped in fuppo27/patr2025 (read-only)."""
import collections
import json
import sys

d = sys.argv[1]
files = ["cleaned_moonboard2024.json", "cleaned_moonboard2024_rated.json", "cleaned_moonboard2024_grouped.json",
         "cleaned_moonboard2024_filtered_ds.json", "cleaned_moonboard2024_filtered_sf.json"]
sets = {}
for fn in files:
    rows = []
    bad = 0
    with open(f"{d}/{fn}", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1
    keys = collections.Counter(k for r in rows for k in r.keys())
    grades = collections.Counter(r.get("grade") for r in rows)
    bench = collections.Counter(r.get("benchmark") for r in rows)
    nh = [len(r.get("holds", [])) for r in rows]
    dup_within = sum(1 for r in rows if len(r.get("holds", [])) != len(set(r.get("holds", []))))
    names = collections.Counter(r.get("problem_name") for r in rows)
    sig = collections.Counter(tuple(sorted(r.get("holds", []))) for r in rows)
    print(f"== {fn}: n={len(rows)} badlines={bad}")
    print("   keys:", dict(keys))
    print("   grades:", dict(sorted(grades.items(), key=lambda x: (len(str(x[0])), str(x[0])))))
    print("   benchmark:", dict(bench))
    print(f"   holds per problem: min={min(nh)} max={max(nh)} mean={sum(nh)/len(nh):.2f}")
    print(f"   problems with repeated hold strings in 'holds': {dup_within}")
    print(f"   duplicate problem_name groups: {sum(1 for c in names.values() if c > 1)}; identical sorted-hold lists groups: {sum(1 for c in sig.values() if c > 1)} (rows in them {sum(c for c in sig.values() if c > 1)})")
    other = {k: collections.Counter(str(r.get(k))[:40] for r in rows).most_common(5) for k in keys if k not in ("holds", "problem_name", "grade", "benchmark")}
    if other:
        print("   other fields top values:", other)
    sets[fn] = rows

# relation between files
base = {(r.get("problem_name"), tuple(r.get("holds", []))) for r in sets["cleaned_moonboard2024.json"]}
for fn in files[1:]:
    s = {(r.get("problem_name"), tuple(r.get("holds", []))) for r in sets[fn]}
    print(f"{fn}: subset of cleaned_moonboard2024.json (name+holds)? {s <= base}; overlap {len(s & base)} of {len(s)}")
g = sets["cleaned_moonboard2024_grouped.json"]
r_ = sets["cleaned_moonboard2024_rated.json"]
same = [(a.get("problem_name"), tuple(a.get("holds", []))) == (b.get("problem_name"), tuple(b.get("holds", []))) for a, b in zip(g, r_)]
print("grouped vs rated aligned row-by-row:", len(g) == len(r_), sum(same))
if len(g) == len(r_):
    pairs = collections.Counter((b.get("grade"), a.get("grade")) for a, b in zip(g, r_))
    print("rated->grouped grade pairs:", dict(sorted(pairs.items(), key=lambda x: (str(x[0][0]), str(x[0][1])))))
