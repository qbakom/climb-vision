"""Read HoldFeature2016.xlsx without any third-party lib (zipfile + regex-guarded ElementTree).
Usage: python3 -I read_xlsx.py <path.xlsx> <out.csv>
"""
import sys, zipfile, re, csv
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

def safe_parse(data: bytes):
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise SystemExit("refusing XML with DOCTYPE/ENTITY")
    return ET.fromstring(data)

def col_to_idx(ref):
    letters = re.match(r"([A-Z]+)", ref).group(1)
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1

def main(path, out):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        print("zip members:", names)
        ss = []
        if "xl/sharedStrings.xml" in names:
            root = safe_parse(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
        wb = safe_parse(z.read("xl/workbook.xml"))
        for s in wb.iter("{%s}sheet" % NS["m"]):
            print("sheet:", s.attrib)
        sheets = [n for n in names if n.startswith("xl/worksheets/sheet")]
        rows_out = []
        for sh in sheets:
            root = safe_parse(z.read(sh))
            dim = root.find("m:dimension", NS)
            print(sh, "dimension:", dim.attrib if dim is not None else None)
            for row in root.iter("{%s}row" % NS["m"]):
                vals = {}
                for c in row.findall("m:c", NS):
                    ref = c.attrib.get("r")
                    t = c.attrib.get("t")
                    v = c.find("m:v", NS)
                    f = c.find("m:f", NS)
                    isv = c.find("m:is", NS)
                    val = None
                    if t == "s" and v is not None:
                        val = ss[int(v.text)]
                    elif t == "inlineStr" and isv is not None:
                        val = "".join(x.text or "" for x in isv.iter("{%s}t" % NS["m"]))
                    elif v is not None:
                        val = v.text
                    if f is not None:
                        val = f"{val} [formula: {f.text}]"
                    vals[col_to_idx(ref)] = (val, t, c.attrib.get("s"))
                maxc = max(vals) if vals else -1
                rows_out.append([vals.get(i, (None, None, None)) for i in range(maxc + 1)])
            # comments / other parts
        for n in names:
            if "comment" in n.lower() or "drawing" in n.lower():
                print("extra part:", n)
                print(z.read(n)[:3000])
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        for r in rows_out:
            w.writerow([x[0] for x in r])
    # print a summary
    for r in rows_out[:5]:
        print(r)
    print("rows:", len(rows_out))
    # cell types for Difficulties column
    types = {}
    for r in rows_out[1:]:
        if len(r) > 2:
            types[r[2][1]] = types.get(r[2][1], 0) + 1
    print("Difficulties cell types:", types)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
