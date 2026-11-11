import json, sys, collections
for f in sys.argv[1:]:
    rows = [json.loads(l) for l in open(f, encoding='utf-8-sig') if l.strip()]
    name = f.split('/')[-1]
    ks = collections.Counter(tuple(sorted(r.keys())) for r in rows)
    print(name, 'n', len(rows), 'schemas', list(ks.items())[:2])
    for key in rows[0]:
        vals = [r.get(key) for r in rows]
        if all(not isinstance(v, (list, dict)) for v in vals):
            c = collections.Counter(str(v) for v in vals)
            print('   ', key, 'distinct', len(c), c.most_common(8) if len(c) < 50 else '(many)')
        else:
            print('   ', key, 'complex e.g.', str(vals[0])[:150])
