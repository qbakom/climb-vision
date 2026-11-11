"""STATIC opcode scan (no unpickling): report url + section of problems that contain a given (x,y).
Usage: python3 -I static_find_pos.py <pickle> <x> <y>"""
import sys, pickletools
STR_OPS = {"BINUNICODE", "SHORT_BINUNICODE", "BINUNICODE8", "UNICODE", "SHORT_BINSTRING", "BINSTRING"}
INT_OPS = {"BININT1", "BININT2", "BININT", "INT", "LONG1"}
REF_OPS = {"BINGET", "LONG_BINGET", "GET"}
PUT_OPS = {"BINPUT", "LONG_BINPUT", "PUT"}
tx, ty = int(sys.argv[2]), int(sys.argv[3])
memo, last_str, section, buf, prev_key, cur_url = {}, None, None, [], None, None
with open(sys.argv[1], "rb") as fh:
    for op, arg, _ in pickletools.genops(fh):
        if op.name in PUT_OPS:
            memo[int(arg)] = last_str; continue
        if op.name == "MEMOIZE":
            memo[len(memo)] = last_str; continue
        is_str = op.name in STR_OPS
        if op.name in REF_OPS and isinstance(memo.get(int(arg)), str):
            is_str, arg = True, memo[int(arg)]
        last_str = arg if op.name in STR_OPS else None
        if is_str:
            if section is not None:
                pairs = [(buf[i], buf[i+1]) for i in range(0, len(buf)-1, 2)]
                if (tx, ty) in pairs:
                    print("found in section", section, "url:", cur_url, "pairs:", pairs)
            if prev_key == "url":
                cur_url = arg
            prev_key = arg
            section = arg if arg in ("start", "mid", "end") else None
            buf = []
        elif section is not None and op.name in INT_OPS:
            buf.append(int(arg))
