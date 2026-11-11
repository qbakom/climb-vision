import json, sys, re, datetime, collections
for f in sys.argv[1:]:
    d = json.load(open(f, encoding='utf-8-sig'))
    vals = d.values() if isinstance(d, dict) else d
    ds = []
    for v in vals:
        m = re.search(r'/Date\((\d+)\)/', str(v.get('DateInserted', '')))
        if m:
            ds.append(int(m.group(1)) / 1000)
    ds.sort()
    if ds:
        f2 = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%Y-%m-%d')
        print(f.split('/')[-1], 'n', len(ds), 'DateInserted min', f2(ds[0]), 'max', f2(ds[-1]))
    rep = [v.get('Repeats') for v in vals if isinstance(v.get('Repeats'), int)]
    if rep:
        print('   repeats>=5:', sum(1 for r in rep if r >= 5), ' >=1:', sum(1 for r in rep if r >= 1))
