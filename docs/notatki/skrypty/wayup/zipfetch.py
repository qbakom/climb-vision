"""List / extract selected members of a remote ZIP via HTTP Range requests.

Usage:
  python3 -I zipfetch.py list  <url> <total_size> <cache_dir>
  python3 -I zipfetch.py fetch <url> <total_size> <cache_dir> <out_dir> <regex>

Only small members matching <regex> are fetched (never the videos).
Polite: 1.5 s pause between requests, stops on non-206 answers.
"""
import json
import os
import re
import struct
import sys
import time
import urllib.request
import zlib

UA = "Mozilla/5.0 (compatible; research-notes-script)"
PAUSE = 1.5
MAX_MEMBER = 200_000  # bytes, refuse to fetch anything larger (videos are MB/GB)


def get_range(url, start, end):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": f"bytes={start}-{end}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        status = r.status
        cr = r.headers.get("Content-Range")
        data = r.read()
    time.sleep(PAUSE)
    if status != 206:
        raise SystemExit(f"server answered {status} (no range support) - aborting, nothing large downloaded")
    if len(data) != end - start + 1:
        raise SystemExit(f"short read {len(data)} vs {end - start + 1} ({cr})")
    return data


def read_central_directory(url, total, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    tail_path = os.path.join(cache_dir, "tail.bin")
    tail_len = 262144
    if os.path.exists(tail_path):
        tail = open(tail_path, "rb").read()
    else:
        tail = get_range(url, total - tail_len, total - 1)
        open(tail_path, "wb").write(tail)
    base = total - len(tail)
    eocd = tail.rfind(b"PK\x05\x06")
    if eocd < 0:
        raise SystemExit("EOCD not found in tail")
    (_, disk, cd_disk, n_disk, n_total, cd_size, cd_off, clen) = struct.unpack("<IHHHHIIH", tail[eocd:eocd + 22])
    zip64 = False
    if cd_off == 0xFFFFFFFF or n_total == 0xFFFF or cd_size == 0xFFFFFFFF:
        loc = tail.rfind(b"PK\x06\x07", 0, eocd)
        if loc < 0:
            raise SystemExit("zip64 locator not found")
        _, _, z64_eocd_off, _ = struct.unpack("<IIQI", tail[loc:loc + 20])
        rel = z64_eocd_off - base
        sig, size_rec, vmade, vneed, d1, d2, n1, n2, cd_size, cd_off = struct.unpack("<IQHHIIQQQQ", tail[rel:rel + 56])
        assert sig == 0x06064B50
        n_total = n2
        zip64 = True
    rel = cd_off - base
    if rel < 0:
        raise SystemExit(f"central directory starts before cached tail (need {-rel} more bytes)")
    cd = tail[rel:rel + cd_size]
    entries = []
    p = 0
    for _ in range(n_total):
        sig, vmade, vneed, flag, method, mtime, mdate, crc, csize, usize, nlen, xlen, cmlen, dstart, iattr, eattr, lho = struct.unpack(
            "<IHHHHHHIIIHHHHHII", cd[p:p + 46])
        assert sig == 0x02014B50, hex(sig)
        name = cd[p + 46:p + 46 + nlen].decode("utf-8", "replace")
        extra = cd[p + 46 + nlen:p + 46 + nlen + xlen]
        # zip64 extra field
        q = 0
        while q + 4 <= len(extra):
            hid, hsz = struct.unpack("<HH", extra[q:q + 4])
            body = extra[q + 4:q + 4 + hsz]
            if hid == 0x0001:
                vals = []
                k = 0
                while k + 8 <= len(body):
                    vals.append(struct.unpack("<Q", body[k:k + 8])[0])
                    k += 8
                it = iter(vals)
                if usize == 0xFFFFFFFF:
                    usize = next(it)
                if csize == 0xFFFFFFFF:
                    csize = next(it)
                if lho == 0xFFFFFFFF:
                    lho = next(it)
            q += 4 + hsz
        entries.append({"name": name, "method": method, "crc": crc, "csize": csize, "usize": usize, "lho": lho,
                        "flag": flag, "mtime": mtime, "mdate": mdate})
        p += 46 + nlen + xlen + cmlen
    return entries, zip64


def dos_dt(d, t):
    return f"{((d >> 9) & 0x7F) + 1980:04d}-{(d >> 5) & 0xF:02d}-{d & 0x1F:02d} {(t >> 11) & 0x1F:02d}:{(t >> 5) & 0x3F:02d}:{(t & 0x1F) * 2:02d}"


def main():
    mode, url, total, cache_dir = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    entries, zip64 = read_central_directory(url, total, cache_dir)
    json.dump(entries, open(os.path.join(cache_dir, "central_directory.json"), "w"), indent=1)
    if mode == "list":
        print(f"zip64={zip64} entries={len(entries)}")
        for e in entries:
            print(f"{e['csize']:>12} {e['usize']:>12} m={e['method']} {dos_dt(e['mdate'], e['mtime'])} off={e['lho']} {e['name']}")
        return
    out_dir, pattern = sys.argv[5], re.compile(sys.argv[6])
    sel = [e for e in entries if pattern.search(e["name"]) and not e["name"].endswith("/")]
    big = [e for e in sel if e["csize"] > MAX_MEMBER]
    if big:
        raise SystemExit(f"refusing: selection contains large members {[b['name'] for b in big]}")
    print(f"selected {len(sel)} members, {sum(e['csize'] for e in sel)} compressed bytes")
    os.makedirs(out_dir, exist_ok=True)
    manifest = []
    for e in sorted(sel, key=lambda x: x["lho"]):
        # local header (30 bytes) + name + extra; fetch generous window
        span = 30 + 1024 + e["csize"]
        blob = get_range(url, e["lho"], e["lho"] + span - 1)
        sig, vneed, flag, method, mtime, mdate, crc, csize, usize, nlen, xlen = struct.unpack("<IHHHHHIIIHH", blob[:30])
        assert sig == 0x04034B50, hex(sig)
        start = 30 + nlen + xlen
        comp = blob[start:start + e["csize"]]
        if e["method"] == 0:
            raw = comp
        elif e["method"] == 8:
            raw = zlib.decompress(comp, -15)
        else:
            raise SystemExit(f"unsupported method {e['method']} for {e['name']}")
        if zlib.crc32(raw) & 0xFFFFFFFF != e["crc"]:
            raise SystemExit(f"CRC mismatch for {e['name']}")
        dest = os.path.join(out_dir, *e["name"].split("/"))
        if os.path.commonpath([os.path.abspath(dest), os.path.abspath(out_dir)]) != os.path.abspath(out_dir):
            raise SystemExit(f"unsafe path {e['name']}")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(raw)
        manifest.append({"name": e["name"], "bytes": len(raw), "crc32": f"{e['crc']:08x}", "zip_mtime": dos_dt(e["mdate"], e["mtime"])})
        print(f"ok {e['name']} {len(raw)}B crc={e['crc']:08x}")
    json.dump(manifest, open(os.path.join(cache_dir, "fetched_manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
