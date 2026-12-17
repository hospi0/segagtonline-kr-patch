# -*- coding: utf-8 -*-
"""data/car_raw_*.txt + 영어판 머리(차 이름) → data/car_ko.tsv, 검사"""
import re, glob, sys, os
sys.stdout.reconfigure(encoding='utf-8'); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = {int(p[0]): (p[1], p[2]) for p in (l.rstrip('\n').split('\t') for l in open('work/tr_car.tsv', encoding='utf-8'))}
K = {}
for f in sorted(glob.glob('data/car_raw_*.txt')):
    for l in open(f, encoding='utf-8'):
        if l.strip(): k, t = l.rstrip('\n').split('|', 1); assert int(k) not in K and int(k) in T, k; K[int(k)] = t
print('번역', len(K), '/', len(T), '빠짐', [k for k in T if k not in K]); out = []; bad = []
for k in sorted(K):
    m = re.match(r'(.*?)(･{2,}|・{2,})', T[k][1]); assert m, (k, T[k][1][:40])
    out.append((k, m.group(1).rstrip() + '…' + K[k]))
    if re.search('[\u3040-\u30ff\u4e00-\u9fff]', K[k]): bad.append((k, '원문 남음'))
    n = set(re.findall(r'\d{3,}', T[k][0].split('･･', 1)[1])) - set(re.findall(r'\d{3,}', K[k] + m.group(1)))
    if n: bad.append((k, '숫자 빠짐', n))
open('data/car_ko.tsv', 'w', encoding='utf-8').write('번호\t번역\n' + ''.join('%d\t%s\n' % x for x in out)); print('검사', bad)
print(out[0][1][:60], '|', out[51][1][:60]); print('머리', len({t.split('…')[0] for _, t in out}), '글자 합', sum(len(t) for _, t in out))
