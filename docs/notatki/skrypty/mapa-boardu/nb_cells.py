"""Print source of notebook cells (markdown + code), optionally short outputs. Never executes anything.
Usage: python3 -I nb_cells.py <nb.ipynb> [--outputs N]
"""
import sys, json

path = sys.argv[1]
show_out = 0
if len(sys.argv) > 3 and sys.argv[2] == "--outputs":
    show_out = int(sys.argv[3])
nb = json.load(open(path, encoding="utf-8"))
for i, c in enumerate(nb.get("cells", [])):
    src = "".join(c.get("source", []))
    print(f"--- cell {i} [{c.get('cell_type')}]")
    print(src)
    if show_out and c.get("cell_type") == "code":
        for o in c.get("outputs", []):
            t = ""
            if "text" in o:
                t = "".join(o["text"])
            elif "data" in o and "text/plain" in o["data"]:
                t = "".join(o["data"]["text/plain"])
            if t:
                print("  [out]", t[:show_out].replace("\n", "\n  [out] "))
