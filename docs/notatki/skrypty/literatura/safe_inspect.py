"""Inspect GradeNet pickles with a whitelist unpickler (no arbitrary code execution).

Usage: python3 -I safe_inspect.py <dl-moonrnn dir>
Prints counts and label checks only.
"""
import collections
import io
import pickle
import sys

import numpy as np

ALLOWED = {
    ("numpy.core.multiarray", "_reconstruct"),
    ("numpy._core.multiarray", "_reconstruct"),
    ("numpy.core.multiarray", "scalar"),
    ("numpy._core.multiarray", "scalar"),
    ("numpy", "ndarray"),
    ("numpy", "dtype"),
    ("collections", "OrderedDict"),
    ("builtins", "set"),
    ("builtins", "frozenset"),
    ("builtins", "slice"),
    ("builtins", "complex"),
}


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in ALLOWED:
            if module.startswith("numpy._core") or module.startswith("numpy.core"):
                mod = "numpy._core.multiarray" if hasattr(np, "_core") else "numpy.core.multiarray"
                return getattr(__import__(mod, fromlist=[name]), name)
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"blocked global {module}.{name}")


def load(path):
    with open(path, "rb") as f:
        return SafeUnpickler(f, encoding="latin1").load()


def main(d):
    raw = load(f"{d}/moonGen_scrape_2016_final")
    print("RAW type", type(raw).__name__, "n", len(raw))
    k0 = next(iter(raw))
    print("RAW key example", repr(k0), "fields", sorted(raw[k0].keys()))
    # field stats
    grades = collections.Counter(v.get("grade") for v in raw.values())
    print("RAW grade counts", dict(sorted(grades.items(), key=lambda x: str(x[0]))))
    ug_none = sum(1 for v in raw.values() if v.get("user_grade") is None)
    print("RAW user_grade None", ug_none)
    bench = sum(1 for v in raw.values() if v.get("is_benchmark"))
    print("RAW is_benchmark True", bench)
    rep0 = sum(1 for v in raw.values() if v.get("repeats") == 0)
    print("RAW repeats==0", rep0, "repeats>=1", sum(1 for v in raw.values() if (v.get("repeats") or 0) >= 1))
    master = collections.Counter(v.get("is_master") for v in raw.values())
    print("RAW is_master", dict(master))
    ptype = collections.Counter(v.get("problem_type") for v in raw.values())
    print("RAW problem_type top", ptype.most_common(8))
    # dedup by hold set
    sig = collections.Counter()
    for v in raw.values():
        s = (tuple(sorted(map(tuple, v.get("start", [])))), tuple(sorted(map(tuple, v.get("mid", [])))), tuple(sorted(map(tuple, v.get("end", [])))))
        sig[s] += 1
    print("RAW unique hold configurations", len(sig), "dup groups", sum(1 for c in sig.values() if c > 1),
          "problems in dup groups", sum(c for c in sig.values() if c > 1))

    fmap = {'6B': 0, '6B+': 0, '6C': 1, '6C+': 1, '7A': 2, '7A+': 3, '7B': 4, '7B+': 4,
            '7C': 5, '7C+': 6, '8A': 7, '8A+': 8, '8B': 9}
    for name in ["training_seq_n_12_rmrp0", "dev_seq_n_12_rmrp0", "test_seq_n_12_rmrp0"]:
        s = load(f"{d}/{name}")
        keys = [str(k) for k in s["keys"]]
        Y = np.asarray(s["Y"]).astype(int)
        X = np.asarray(s["X"])
        print(f"== {name}: type {type(s).__name__} fields {sorted(s.keys())} X{X.shape} n={len(keys)} unique keys={len(set(keys))}")
        print("   label counts", dict(sorted(collections.Counter(Y.tolist()).items())))
        miss = [k for k in keys if k not in raw]
        print("   keys missing from raw", len(miss))
        agree_setter = agree_user = agree_avg = n_user = 0
        rep_min = min(raw[k]["repeats"] for k in keys if k in raw)
        bench_n = sum(1 for k in keys if k in raw and raw[k]["is_benchmark"])
        for k, y in zip(keys, Y):
            if k not in raw:
                continue
            g = raw[k]["grade"]
            if fmap.get(g) == y:
                agree_setter += 1
            ug = raw[k].get("user_grade")
            if ug is not None and ug in fmap:
                n_user += 1
                if fmap[ug] == y:
                    agree_user += 1
        print(f"   label==setter grade (Font->V map) {agree_setter}/{len(keys)}; label==user_grade {agree_user}/{n_user}")
        print(f"   min repeats {rep_min}; benchmarks {bench_n}")
    # overlaps
    sets = {n: set(str(k) for k in load(f"{d}/{n}")["keys"]) for n in ["training_seq_n_12_rmrp0", "dev_seq_n_12_rmrp0", "test_seq_n_12_rmrp0"]}
    names = list(sets)
    for i in range(3):
        for j in range(i + 1, 3):
            print("overlap", names[i], names[j], len(sets[names[i]] & sets[names[j]]))
    # duplicate hold configurations across splits
    def sig_of(k):
        v = raw[k]
        return (tuple(sorted(map(tuple, v["start"]))), tuple(sorted(map(tuple, v["mid"]))), tuple(sorted(map(tuple, v["end"]))))
    tr = collections.Counter(sig_of(k) for k in sets[names[0]] if k in raw)
    te = [sig_of(k) for k in sets[names[2]] if k in raw]
    print("test problems whose exact hold set also appears in training:", sum(1 for s in te if s in tr))


if __name__ == "__main__":
    main(sys.argv[1])
