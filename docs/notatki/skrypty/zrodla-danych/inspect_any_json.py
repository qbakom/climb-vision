import json, sys, collections

INTEREST = ('grade', 'Grade', 'UserGrade', 'userGrade', 'IsBenchmark', 'isBenchmark', 'benchmark', 'Repeats', 'repeats',
            'Rating', 'UserRating', 'rating', 'stars', 'Stars', 'quality', 'Method', 'method', 'angle', 'Angle',
            'MoonBoardConfiguration', 'MoonBoardConfigurationId', 'Holdsetup', 'holdsetup', 'setup', 'DateInserted',
            'dateInserted', 'date', 'DateUpdated', 'IsMaster', 'Setter', 'setter', 'Name', 'name', 'Moves', 'moves',
            'Id', 'id', 'ApiId', 'apiId', 'Upgraded', 'Downgraded', 'IsAssessmentProblem', 'FirstAscender', 'Attempts')


def summarize_records(recs, label):
    recs = [r for r in recs if isinstance(r, dict)]
    print('  [%s] records=%d' % (label, len(recs)))
    if not recs:
        return
    ks = collections.Counter(k for r in recs for k in r.keys())
    print('   keys:', dict(ks.most_common(40)))
    for k in INTEREST:
        if k in ks:
            vals = [r.get(k) for r in recs if k in r]
            if all(not isinstance(v, (list, dict)) for v in vals):
                c = collections.Counter(str(v) for v in vals)
                print('   %s: distinct=%d %s' % (k, len(c), c.most_common(12) if len(c) <= 40 else 'top=' + str(c.most_common(5))))
            else:
                ex = next(v for v in vals if v is not None) if any(v is not None for v in vals) else None
                if isinstance(ex, dict):
                    print('   %s: dict keys=%s' % (k, sorted(ex.keys())[:20]))
                    if k in ('MoonBoardConfiguration', 'Holdsetup', 'holdsetup'):
                        c = collections.Counter(json.dumps({kk: vv for kk, vv in (v or {}).items() if kk in ('Description', 'Id')}) for v in vals)
                        print('     values:', c.most_common(8))
                else:
                    print('   %s: e.g. %s' % (k, str(ex)[:160]))


for f in sys.argv[1:]:
    raw = open(f, 'rb').read()
    try:
        d = json.loads(raw.decode('utf-8-sig'))
    except Exception:
        rows = [json.loads(l) for l in raw.decode('utf-8-sig').splitlines() if l.strip()]
        d = rows
    print('==', f.split('/')[-1], 'bytes=%d' % len(raw), 'type=%s' % type(d).__name__)
    if isinstance(d, list):
        summarize_records(d, 'list')
    elif isinstance(d, dict):
        print('  top keys (%d):' % len(d), list(d.keys())[:12])
        vals = list(d.values())
        if vals and all(isinstance(v, dict) for v in vals[:50]):
            summarize_records(vals, 'dict-values')
        for k, v in list(d.items())[:12]:
            if isinstance(v, list):
                summarize_records(v, 'key=%s' % k)
            elif isinstance(v, dict) and len(v) > 0 and all(isinstance(x, list) for x in list(v.values())[:5]):
                for kk, vv in list(v.items())[:6]:
                    summarize_records(vv, 'key=%s/%s' % (k, kk))
