import pyarrow.parquet as pq, re, collections, sys
t = pq.read_table(sys.argv[1]).to_pydict()
ins, out = t['instruction'], t['output']
c = collections.Counter()
kinds = collections.Counter()
probs = collections.defaultdict(lambda: set())
for i, o in zip(ins, out):
    m = re.search(r'Moonboard \{?(\w[\w ]*?)\}? Degree: \{?(\d+)\}?', i)
    key = (m.group(1), m.group(2)) if m else ('?', '?')
    c[key] += 1
    if i.startswith('Generate'):
        kinds['generate'] += 1
        probs[key].add(o)
    elif i.startswith('Guess'):
        kinds['guess'] += 1
        probs[key].add(i.split('moves:')[-1].strip())
    else:
        kinds[i[:30]] += 1
print('rows', len(ins))
print('kinds', kinds.most_common(5))
print('setup/angle rows', c.most_common(20))
print('unique hold sequences per setup/angle', {k: len(v) for k, v in probs.items()})
