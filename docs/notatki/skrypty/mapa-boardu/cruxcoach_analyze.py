"""Analyze CruxCoach moonboard.json (hold types, machine-labelled) and board_images/moonboard_2016.json.
Usage: python3 -I cruxcoach_analyze.py <hold_types_moonboard.json> <board_images_moonboard_2016.json> <pdf_layout.json>
"""
import sys, json
from collections import Counter, defaultdict

ht = json.load(open(sys.argv[1]))
bi = json.load(open(sys.argv[2]))
pdf = json.load(open(sys.argv[3]))["pdf"]
pdf_pos = {v[0]: (int(k), v[1]) for k, v in pdf.items()}
COLS = "ABCDEFGHIJK"

print("top-level keys:", list(ht.keys()))
print("format/version:", ht.get("format"), ht.get("version"))
holds = ht["holds"]
print("n holds:", len(holds))
print("keys of a hold:", sorted(holds[0].keys()))
by_layout = Counter(h["layoutId"] for h in holds)
print("per layoutId:", sorted(by_layout.items()))
print("per (layoutId,setId):", sorted(Counter((h["layoutId"], h["setId"]) for h in holds).items()))

# board image metadata
print("board image keys:", list(bi.keys()), "grid:", bi.get("grid"), "n holds:", len(bi["holds"]))
occ = [h for h in bi["holds"] if h.get("occupied")]
print("occupied cells in moonboard_2016 image json:", len(occ))
print("sample hold keys:", sorted(bi["holds"][0].keys()))

def pid_to_pos(pid):
    r = (pid - 1) // 11 + 1
    c = (pid - 1) % 11
    return COLS[c] + str(r)

occ_pos = {pid_to_pos(h["holdId"]) for h in occ}
print("occupied - pdf:", sorted(occ_pos - set(pdf_pos)), " pdf - occupied:", sorted(set(pdf_pos) - occ_pos))

# which layout matches the 2016 positions?
for lid in sorted(by_layout):
    pos = {pid_to_pos(h["placement"]) for h in holds if h["layoutId"] == lid}
    inter = len(pos & set(pdf_pos))
    print(f"layout {lid}: n={len(pos)} overlap_with_2016={inter} extra={len(pos - set(pdf_pos))}")

# pick the layout with full overlap = 140
cand = [lid for lid in by_layout if {pid_to_pos(h["placement"]) for h in holds if h["layoutId"] == lid} == set(pdf_pos)]
print("layouts exactly matching 2016 positions:", cand)
for lid in cand:
    hs = [h for h in holds if h["layoutId"] == lid]
    print("types:", Counter(h["type"] for h in hs))
    print("directions:", Counter(h["direction"] for h in hs))
    print("setIds:", Counter(h["setId"] for h in hs))
    conf = [h["confidence"]["type"] for h in hs]
    print("type confidence min/mean/max:", min(conf), round(sum(conf)/len(conf), 3), max(conf))
    dconf = [h["confidence"]["direction"] for h in hs]
    print("direction confidence min/mean/max:", min(dconf), round(sum(dconf)/len(dconf), 3), max(dconf))
    print("sources:", Counter(json.dumps(h["source"], sort_keys=True) for h in hs).most_common(5))
    print("review flags:", Counter(f for h in hs for f in h.get("review", [])).most_common(10))
    # setId vs official set by hold number
    def hset(n):
        return "OS" if n <= 40 else ("A" if n <= 99 else "B")
    print("setId vs PDF set:", Counter((h["setId"], hset(pdf_pos[pid_to_pos(h["placement"])][0])) for h in hs))
    for p in ["A18", "D3", "F6", "E6", "K18"]:
        for h in hs:
            if pid_to_pos(h["placement"]) == p:
                print(p, pdf_pos[p], {k: h[k] for k in ("type", "second", "size", "direction", "footOnly", "confidence", "footprintCm", "setId")})
