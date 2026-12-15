r"""Independent, input-only audit for the v0.8.1 frozen manuscript.
Run python independent_check.py from any directory. Python 3.11+, standard library.
Expected values below are acceptance tests. No derived tables or other code are read.
"""
import csv
from pathlib import Path
from collections import defaultdict
from hashlib import sha256

src = Path(__file__).resolve().parent / 'input' / 'lookup.csv'
print('lookup.csv SHA256', sha256(src.read_bytes()).hexdigest())
def check(name, observed, expected):
    if observed != expected:
        raise ValueError(f'{name}: observed {observed}, expected {expected}')
    print(name, observed)

answers = defaultdict(dict)
gold = {}
with src.open(encoding='utf-8-sig', newline='') as f:
    for row in csv.DictReader(f):
        group, w = row['group'], int(row['world'])
        j, i, p = int(row['position']), int(row['seed']), row['prompt']
        g = int(row['gold'])
        if g != gold.setdefault((w,j), g) or (p,i,j) in answers[group,w]:
            raise ValueError('Key collision or conflicting label')
        answers[group,w][p,i,j] = int(row['first'])

check('Pairs', len(answers), 512)
check('Items', sum(map(len, answers.values())), 12288)
groups = {'70M_t16000','410M_t16000','70M_t143000','410M_t143000'}
if set(answers) != {(g,w) for g in groups for w in range(128)}:
    raise ValueError('Incomplete group panel')
masks = {}
tokens = {}
for pair, raw in answers.items():
    for p in 'PIC':
        tokens[pair,p] = tuple(tuple(raw[p,i,j] for j in range(4)) for i in (1,2))
        masks[pair,p] = tuple(sum(1<<j for j in range(4) if seq[j] == gold[pair[1],j])
                              for seq in tokens[pair,p])
def split(pair):
    return len({(a & b) == 15 for a,b in zip(masks[pair,'I'],masks[pair,'C'])}) == 2
def describe(pool):
    return len(pool), sum(map(split,pool))
score = [q for q in answers if len({x.bit_count() for x in masks[q,'P']}) == 1]
marks = [q for q in score if len(set(masks[q,'P'])) == 1]
matched = [q for q in marks if len(set(tokens[q,'P'])) == 1]
perfect = [q for q in matched if masks[q,'P'] == (15,15)]
check('Matched and split: scores, marks, tokens, perfect', list(map(describe,[score,marks,matched,perfect])),
      [(178,71),(141,60),(124,57),(112,54)])
check('Worlds among 57 splits', len({w for g,w in matched if split((g,w))}),48)

for w, expected in [(64,'1111 1111 1111 1101 1011 1111'),
                    (15,'1101 0111 1111 0110 1111 0110'),
                    (66,'0111 0111 1111 0111 1111 0111')]:
    pair = '410M_t16000', w
    check(f'World {w} P1 P2 I1 I2 C1 C2',
          ' '.join(format(v,'04b')[::-1] for p in 'PIC' for v in masks[pair,p]),expected)
pair = "410M_t16000", 66
check('World 66 ordinary first item gold and two choices',
      (gold[66,0], *(s[0] for s in tokens[pair,'P'])),(18536,9729,9729))

rescues = []
for aux, target, expected in [('I','C',[(94,94.5,94.5),(100,99.75,99.75),(91,98,101)]),
                              ('C','I',[(93,93.75,95),(99.5,98.75,99.5),(89,95,105)])]:
    eligible = list(perfect)
    s7 = []
    for condition in (lambda q: True,lambda q: len({m==15 for m in masks[q,aux]})==1,
                      lambda q: len(set(tokens[q,aux]))==1,lambda q: masks[q,aux]==(15,15)):
        eligible = list(filter(condition,eligible))
        s7.append((sum(len({m==15 for m in masks[q,target]})==2 for q in eligible),len(eligible)))
    check('S7 '+aux+' -> '+target,s7,[(50,112),(8,51),(4,44),(4,44)] if aux=='I'
          else [(61,112),(19,62),(12,52),(11,51)])

    for task, answer in zip(('primary','remove_gold','upper'),expected):
        probes = [15] if task=='upper' else [1,2,4,8]
        wins = [0,0,0]
        rescued, lost = set(), set()
        def required(w):
            if task == 'upper':
                return 15
            if task == 'primary':
                return 15 ^ probe
            return sum(1<<k for k in range(4) if gold[w,k] != gold[w,probe.bit_length()-1])
        def success(q, p, bits):
            if not bits:
                raise ValueError('Empty target')
            return tuple(int((value & bits) == bits) for value in masks[q,p])
        for probe in probes:
            for g in sorted(groups):
                panel = {w:success((g,w),target,required(w)) for w in range(128)}
                balance = sum(left-right for left,right in panel.values())
                for group,w in perfect:
                    if group != g:
                        continue
                    y = panel[w]
                    history = balance - (y[0]-y[1])
                    if history == 0:
                        raise ValueError('Review tie handling in LOO')
                    result = [y[int(history<0)]]
                    for p in (aux,target):
                        x = success((g,w),p,probe)
                        result.append(y[int((x[0]-x[1] or history)<0)])
                    wins = [a+b for a,b in zip(wins,result)]
                    if result[1] > result[0]:
                        rescued.add((g,w))
                    if result[1] < result[0]:
                        lost.add((g,w))
        check('S9 '+task+' target '+target+' H A D',tuple(v/len(probes) for v in wins),answer)
        if task=='upper':
            rescues.append(rescued)
            check('Four-question gains/losses', (len(rescued),len(lost)),(8,1 if target=='C' else 2))
check('Shared rescues',len(rescues[0] & rescues[1]),8)
print('PASS')
