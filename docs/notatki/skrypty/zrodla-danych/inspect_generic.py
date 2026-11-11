import pickle, collections, re, datetime, sys


class R(pickle.Unpickler):
    def find_class(self, m, n):
        raise pickle.UnpicklingError('blocked %s.%s' % (m, n))


def t2d(t):
    return datetime.datetime(1, 1, 1) + datetime.timedelta(microseconds=t // 10)


d = R(open(sys.argv[1], 'rb')).load()
print('type', type(d).__name__, 'n', len(d))
keys = collections.Counter(tuple(sorted(v.keys())) for v in d.values())
print('schemas', keys)
ids = sorted(int(k) for k in d)
print('id min/max', ids[0], ids[-1])
for f in ['grade', 'user_grade', 'is_benchmark', 'problem_type', 'is_master']:
    if all(f in v for v in d.values()):
        print(f, collections.Counter(v.get(f) for v in d.values()).most_common(20))
rep = [v.get('repeats') for v in d.values()]
print('repeats==0', sum(1 for x in rep if x == 0), '>=1', sum(1 for x in rep if isinstance(x, int) and x >= 1))
ticks = []
for v in d.values():
    s = v.get('setter') or {}
    m = re.search(r'\?(\d{15,})', s.get('ProfileImageUrl') or '')
    if m:
        ticks.append(int(m.group(1)))
if ticks:
    print('tick window', t2d(min(ticks)), '->', t2d(max(ticks)), 'n', len(ticks))
setters = len({(v.get('setter') or {}).get('Id') for v in d.values()})
print('unique setters', setters)
