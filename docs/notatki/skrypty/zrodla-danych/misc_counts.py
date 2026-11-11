"""Small counters used in data-sources.md (one sub-command per dataset).

python3 -I misc_counts.py scajanus  <flat.json>            # scajanus/moonboardsearch
python3 -I misc_counts.py guidebook <benchmarks.json>      # smchase/Moonboard-Guidebook
python3 -I misc_counts.py patr      <cleaned_moonboard2024*.json ...>  # fuppo27/patr2025 (JSON Lines)
python3 -I misc_counts.py manifest  <boardsesh manifest.json>
python3 -I misc_counts.py kiltercsv <nnott3 climbs_cleaned.csv>
"""
import collections
import csv
import json
import re
import sys
import datetime

cmd, paths = sys.argv[1], sys.argv[2:]

if cmd == 'scajanus':
    d = json.load(open(paths[0], encoding='utf-8-sig'))
    def desc(x):
        return x.get('Description') if isinstance(x, dict) else str(x)
    print('records:', len(d))
    print('by (MoonBoardHoldSetup, MoonboardConfiguration):',
          collections.Counter((desc(r.get('MoonBoardHoldSetup')), desc(r.get('MoonboardConfiguration'))) for r in d).most_common())
    ts = [int(m.group(1)) / 1000 for r in d for m in [re.search(r'/Date\((\d+)\)/', str(r.get('DateInserted')))] if m]
    f = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date().isoformat()
    print('DateInserted range:', f(min(ts)), f(max(ts)))
    print('keys:', sorted(collections.Counter(k for r in d for k in r)))
elif cmd == 'guidebook':
    d = json.load(open(paths[0]))
    mb_types = ["2016-40", "2017-40", "2017-25", "2019-40", "2019-25", "2020-40"]  # setup/mb_types.py
    c = collections.Counter(r['mb_type'] for r in d)
    print('benchmarks:', len(d))
    print('by mb_type:', {mb_types[k]: v for k, v in sorted(c.items())})
    print('date_created range:', min(r['date_created'] for r in d), max(r['date_created'] for r in d))
    print('keys:', sorted(d[0].keys()))
elif cmd == 'patr':
    for p in paths:
        rows = [json.loads(l) for l in open(p, encoding='utf-8-sig') if l.strip()]
        print(p.split('/')[-1], 'rows:', len(rows), 'grades:', sorted(collections.Counter(r['grade'] for r in rows).items(), key=lambda x: int(x[0][1:])),
              'benchmark:', sum(bool(r.get('benchmark')) for r in rows),
              'rows with repeated hold ids:', sum(len(r['holds']) != len(set(r['holds'])) for r in rows),
              'keys:', sorted(collections.Counter(k for r in rows for k in r)))
elif cmd == 'manifest':
    j = json.load(open(paths[0]))
    print('generatedAt:', j['generatedAt'], 'formatVersion:', j.get('formatVersion'))
    for e in j['entries']:
        t = e.get('tables', {})
        print(e['boardType'], e['layoutId'], 'climbs=%s stats=%s builtAt=%s' % (
            t.get('board_climbs', {}).get('rowCount'), t.get('board_climb_stats', {}).get('rowCount'), e.get('builtAt')))
elif cmd == 'kiltercsv':
    csv.field_size_limit(10 ** 9)
    with open(paths[0], newline='', encoding='utf-8', errors='replace') as fh:
        r = csv.DictReader(fh)
        rows = list(r)
    print('rows:', len(rows), 'columns:', len(r.fieldnames), r.fieldnames)
    print('layout_id:', collections.Counter(x['layout_id'] for x in rows).most_common(3))
    print('angle_y:', collections.Counter(x['angle_y'] for x in rows).most_common(12))
    print('created_at range:', min(x['created_at'][:10] for x in rows), max(x['created_at'][:10] for x in rows))
    def num(v):
        try:
            return float(v)
        except ValueError:
            return None
    print('ascensionist_count>=5:', sum((num(x['ascensionist_count']) or 0) >= 5 for x in rows))
