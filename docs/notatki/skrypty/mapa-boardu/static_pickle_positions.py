"""STATIC scan of a pickle opcode stream (pickletools.genops) - does NOT unpickle, constructs no objects,
executes no code. Collects integer pairs that follow the string keys 'start'/'mid'/'end' until the next
string opcode, i.e. hold coordinates [x, y] in moonGen-style problem dicts.
Usage: python3 -I static_pickle_positions.py <pickle_file>
"""
import sys, pickletools
from collections import Counter

STR_OPS = {"BINUNICODE", "SHORT_BINUNICODE", "BINUNICODE8", "UNICODE", "SHORT_BINSTRING", "BINSTRING"}
INT_OPS = {"BININT1", "BININT2", "BININT", "INT", "LONG1"}
REF_OPS = {"BINGET", "LONG_BINGET", "GET"}
DANGER = {"GLOBAL", "STACK_GLOBAL", "REDUCE", "BUILD", "INST", "OBJ", "NEWOBJ", "NEWOBJ_EX", "EXT1", "EXT2", "EXT4", "PERSID", "BINPERSID"}

path = sys.argv[1]
section = None
buf = []
pos_counts = Counter()
section_counts = Counter()
op_counts = Counter()
refs_in_section = 0
odd_sections = 0
n_url = 0
memo = {}          # memo index -> literal string (only strings are tracked; never objects)
last_str = None
PUT_OPS = {"BINPUT", "LONG_BINPUT", "PUT"}
with open(path, "rb") as fh:
    for op, arg, _ in pickletools.genops(fh):
        op_counts[op.name] += 1
        if op.name in PUT_OPS:
            memo[int(arg)] = last_str
            continue
        if op.name == "MEMOIZE":
            memo[len(memo)] = last_str
            continue
        is_str = op.name in STR_OPS
        if op.name in REF_OPS and isinstance(memo.get(int(arg)), str):
            is_str = True
            arg = memo[int(arg)]
        last_str = arg if op.name in STR_OPS else None
        if is_str:
            # close previous section
            if section is not None:
                if len(buf) % 2:
                    odd_sections += 1
                for i in range(0, len(buf) - 1, 2):
                    pos_counts[(buf[i], buf[i + 1])] += 1
                    section_counts[section] += 1
            section = arg if arg in ("start", "mid", "end") else None
            if arg == "url":
                n_url += 1
            buf = []
        elif section is not None and op.name in INT_OPS:
            buf.append(int(arg))
        elif section is not None and op.name in REF_OPS:
            refs_in_section += 1

print("dangerous opcodes present (not executed):", {k: v for k, v in op_counts.items() if k in DANGER})
print("'url' keys seen (~ number of problems):", n_url)
print("hold references per section:", dict(section_counts))
print("memo refs inside hold sections (would hide data):", refs_in_section, "odd-length sections:", odd_sections)
print("distinct (x,y) positions:", len(pos_counts))
xs = sorted({p[0] for p in pos_counts}); ys = sorted({p[1] for p in pos_counts})
print("x range:", xs[0], "-", xs[-1], " y range:", ys[0], "-", ys[-1])
COLS = "ABCDEFGHIJK"
print("positions:", " ".join(sorted((COLS[x] + str(y + 1) for x, y in pos_counts), key=lambda s: (int(s[1:]), s[0]))))
rare = sorted(pos_counts.items(), key=lambda kv: kv[1])[:8]
print("rarest positions:", [(COLS[x] + str(y + 1), c) for (x, y), c in rare])
