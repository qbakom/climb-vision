import pickle, sys
class R(pickle.Unpickler):
    def find_class(self, m, n):
        raise pickle.UnpicklingError('blocked')
a = R(open(sys.argv[1], 'rb')).load()
b = R(open(sys.argv[2], 'rb')).load()
ov = a.keys() & b.keys()
print('2016 n', len(a), '2017 n', len(b), 'overlap ids', len(ov))
print('367789 in 2016?', '367789' in a, '367789 in 2017?', '367789' in b)
