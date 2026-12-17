# -*- coding: utf-8 -*-
"""거라지 튠즈 소개(1171~1553) data/gtg_raw_1·2.txt → data/gtg_ko.tsv. 같은 글 칸은 data/gtg_dup.json 으로 공유. 가사(1554~1686)는 원문 유지(하스피 12-17)"""
import sys, os, json, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.stdout.reconfigure(encoding='utf-8')
K = {}
for f in ('data/gtg_raw_1.txt', 'data/gtg_raw_2.txt'):
    for l in open(f, encoding='utf-8').read().splitlines():
        k, t = l.split('|', 1); k = int(k); assert k not in K and t == t.strip(), k; K[k] = t
for a, b in json.load(open('data/gtg_dup.json')).items():
    if int(a) < 1554: assert int(a) not in K, a; K[int(a)] = K[b]
assert sorted(K) == list(range(1171, 1554)), [k for k in range(1171, 1554) if k not in K]
S = {int(l.split('\t')[0]): l.split('\t')[2] for l in open('work/strings_all.tsv', encoding='utf-8').read().splitlines()[1:]}
bad = 0
for k, t in K.items():
    s = S[k]; assert s.startswith('__RE'), k
    # 숫자·주소 대조(번역에서 빠진 연도·수)
    n = lambda x: set(re.findall(r'\d{3,}', x)); m = n(s.replace(',', '')) - n(t.replace(',', ''))
    if m: bad += 1; print('숫자 확인', k, m)
    for q in ('「」', '『』', '()'):
        if t.count(q[0]) != t.count(q[1]): print('짝 확인', k, q, t[:50])
    w = {x for x in re.findall(r'[A-Z][a-z]{3,}(?=[ ,.)])', t)} - set(re.findall(r'[A-Za-z]+', s)); 
    if w: print('원문에 없는 영어', k, w)
B = json.loads('{"b":"bdgklmnprt"}')['b']
# 영어 뒤 조사: 바로 붙은 조사 모두 뽑아 낱말별로 보기
J = {}
for k, t in K.items():
    for w, j in re.findall(r"([A-Za-z0-9'!.&]+)[」』)]*(은|는|이|가|을|를|과|와|으로|로)(?=[ ,.…\s]|$)", t): J.setdefault((w, j), []).append(k)
if '-j' in sys.argv: print(' '.join('%s+%s' % x for x in sorted(J)))
open('data/gtg_ko.tsv', 'w', encoding='utf-8', newline='\n').write('번호\t번역\n' + ''.join('%d\t__RE%s \n' % (k, K[k]) for k in sorted(K))); print('칸', len(K))
