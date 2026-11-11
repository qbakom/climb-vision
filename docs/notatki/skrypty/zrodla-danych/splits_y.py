import pickle, sys, collections
import numpy
ALLOWED = {('numpy', 'dtype'), ('numpy', 'ndarray'), ('numpy.core.multiarray', '_reconstruct')}
class R(pickle.Unpickler):
    def find_class(self, m, n):
        if (m, n) in ALLOWED:
            return super().find_class(m, n)
        raise pickle.UnpicklingError('blocked %s.%s' % (m, n))
allk = []
for f in sys.argv[1:]:
    d = R(open(f, 'rb')).load()
    y = d['Y']
    allk += [str(k) for k in d['keys']]
    print(f.split('/')[-1], 'n', len(y), 'Y classes', sorted(collections.Counter(int(v) for v in y).items()))
print('unique keys across splits', len(set(allk)), 'of', len(allk), 'example', allk[:2])
