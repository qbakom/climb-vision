"""Summarise GradeNet's raw MoonBoard scrape (moonGen_scrape_2016_final / _2017_final).

Usage: python3 -I inspect_gradenet_raw.py <path-to-pickle>
The pickle is loaded with an unpickler that refuses every global, so only plain
dict/list/str/int/bool/None data can be loaded (no code execution).
"""
import collections
import datetime
import pickle
import re
import sys


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError('blocked global %s.%s' % (module, name))


def ticks_to_dt(t):
    # .NET DateTime.Ticks: 100 ns intervals since 0001-01-01
    return datetime.datetime(1, 1, 1) + datetime.timedelta(microseconds=t // 10)


d = SafeUnpickler(open(sys.argv[1], 'rb')).load()
vals = list(d.values())
print('problems:', len(d))
ids = sorted(int(k) for k in d)
print('id range:', ids[0], ids[-1])
print('schema:', collections.Counter(tuple(sorted(v)) for v in vals).most_common(2))
nh = [len(v['start']) + len(v['mid']) + len(v['end']) for v in vals]
print('holds per problem min/max:', min(nh), max(nh))
print('grade:', collections.Counter(v['grade'] for v in vals).most_common())
print('user_grade not None:', sum(v['user_grade'] is not None for v in vals))
print('is_benchmark True:', sum(bool(v['is_benchmark']) for v in vals))
print('problem_type:', collections.Counter(v['problem_type'] for v in vals).most_common())
print('is_master True:', sum(bool(v['is_master']) for v in vals))
rep = [v['repeats'] for v in vals]
for t in (1, 2, 5, 10, 20, 50, 100):
    print('repeats>=%d: %d' % (t, sum(r >= t for r in rep)))
print('median repeats:', sorted(rep)[len(rep) // 2])
print('setter keys:', collections.Counter(tuple(sorted(v['setter'])) for v in vals).most_common(1))
setters = collections.defaultdict(lambda: {'urls': set(), 'share': set()})
for v in vals:
    s = v['setter']
    setters[s['Id']]['urls'].add(s['ProfileImageUrl'])
    setters[s['Id']]['share'].add(s['CanShareData'])
print('unique setter Id:', len(setters))
print('problems with CanShareData False:', sum(v['setter']['CanShareData'] is False for v in vals))
print('setters with CanShareData False:', sum(False in s['share'] for s in setters.values()))
print('setters with >1 distinct ProfileImageUrl:', sum(len(s['urls']) > 1 for s in setters.values()))
ticks = [int(re.search(r'\?(\d{15,})', v['setter']['ProfileImageUrl']).group(1)) for v in vals]
print('ProfileImageUrl ticks window:', ticks_to_dt(min(ticks)), '->', ticks_to_dt(max(ticks)))
print('ticks per date:', sorted(collections.Counter(ticks_to_dt(t).date().isoformat() for t in ticks).items()))
dec = sum(b < a for a, b in zip(ticks, ticks[1:]))
print('consecutive pairs with decreasing ticks (dict order):', dec, 'of', len(ticks) - 1)
span = abs(ticks[0] - ticks[-1]) / 1e7
print('span first->last record: %.0f s, %.2f s per problem' % (span, span / len(ticks)))
