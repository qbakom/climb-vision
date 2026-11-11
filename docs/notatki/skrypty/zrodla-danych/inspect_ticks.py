import pickle, collections, re, datetime, sys


class R(pickle.Unpickler):
    def find_class(self, m, n):
        raise pickle.UnpicklingError('blocked %s.%s' % (m, n))


d = R(open(sys.argv[1], 'rb')).load()
rows = []
for i, (k, v) in enumerate(d.items()):
    t = int(re.search(r'\?(\d{15,})', v['setter']['ProfileImageUrl']).group(1))
    rows.append((i, int(k), t))


def t2d(t):
    return datetime.datetime(1, 1, 1) + datetime.timedelta(microseconds=t // 10)


print('first 3 in dict order', [(r[1], str(t2d(r[2]))) for r in rows[:3]])
print('last 3 in dict order', [(r[1], str(t2d(r[2]))) for r in rows[-3:]])
inc = sum(1 for a, b in zip(rows, rows[1:]) if b[2] >= a[2])
print('nondecreasing ticks pairs', inc, 'of', len(rows) - 1)
desc = sum(1 for a, b in zip(rows, rows[1:]) if b[1] < a[1])
print('decreasing id pairs', desc)
urls_by_setter = collections.defaultdict(lambda: set())
share_by_setter = collections.defaultdict(lambda: set())
for v in d.values():
    urls_by_setter[v['setter']['Id']].add(v['setter']['ProfileImageUrl'])
    share_by_setter[v['setter']['Id']].add(v['setter']['CanShareData'])
print('setters with >1 distinct ProfileImageUrl', sum(1 for s in urls_by_setter.values() if len(s) > 1), 'of', len(urls_by_setter))
print('unique setters with CanShareData False', sum(1 for s in share_by_setter.values() if False in s))
span = (rows[-1][2] - rows[0][2]) / 1e7
print('span seconds first->last', span, 'per problem', span / len(rows))
# id ranges -> rough look at dict order vs id
print('ids at positions 0, 10000, 20000, 30000:', [rows[i][1] for i in (0, 10000, 20000, 30000)])
# number of holds per problem
nh = collections.Counter(len(v['start']) + len(v['mid']) + len(v['end']) for v in d.values())
print('holds per problem min/max', min(nh), max(nh))
# user_grade present and repeats
print('user_grade not None', sum(1 for v in d.values() if v['user_grade'] is not None))
print('repeats>=1 and benchmark', sum(1 for v in d.values() if v['repeats'] >= 1 and v['is_benchmark']))
