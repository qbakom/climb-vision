import pickle, sys, collections
class R(pickle.Unpickler):
    def find_class(self, m, n):
        raise pickle.UnpicklingError('blocked')
d = R(open(sys.argv[1], 'rb')).load()
rep = [v['repeats'] for v in d.values()]
for t in (1, 2, 5, 10, 20, 50, 100):
    print('repeats>=%d: %d' % (t, sum(1 for r in rep if r >= t)))
rep_sorted = sorted(rep)
print('median repeats', rep_sorted[len(rep_sorted) // 2])
bench = [v for v in d.values() if v['is_benchmark']]
print('benchmarks', len(bench), 'min repeats among benchmarks', min(v['repeats'] for v in bench))
