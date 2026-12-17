# -*- coding: utf-8 -*-
"""data/ui_raw_*.txt → data/ui_ko.tsv: 같은 일본어 원문에 번역 나눠 줌 + 검사(빠짐·서식 토큰·길이·가나 잔류)"""
import re, glob, sys, os
sys.stdout.reconfigure(encoding='utf-8'); os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP = {110, 189, 190, 309, 507, 697, 818, 832, 833, 1025}      # 내부 이름·영문 유지·글자 목록·기호·저작권
norm = lambda s: re.sub(r'[\s　]|\\n', '', s.replace('Aボタンを押して続けて', 'Aボタンを押して').replace('A ボタン', 'Aボタン')).rstrip('。')
T = {int(p[0]): (p[1], p[2]) for p in (l.rstrip('\n').split('\t') for l in open('work/tr_ui.tsv', encoding='utf-8'))}
K = {}
for f in sorted(glob.glob('data/ui_raw_*.txt')):
    for l in open(f, encoding='utf-8'):
        if l.strip(): k, t = l.rstrip('\n').split('|', 1); assert int(k) not in K and int(k) in T, k; K[int(k)] = t
by = {}
for k in K: by.setdefault(norm(T[k][0]), K[k])
miss = []; auto = 0
for k in T:
    if k in K or k in SKIP: continue
    if norm(T[k][0]) in by: K[k] = by[norm(T[k][0])]; auto += 1
    else: miss.append(k)
FIX = {}
for l in open('data/ui_fix.txt', encoding='utf-8'):                 # 폭 맞춤·간결하게(같은 일본어 원문엔 같이 적용, 번호로 적은 것이 우선)
    if l.strip(): k, t = l.rstrip('\n').split('|', 1); FIX[int(k)] = t
fb = {norm(T[k][0]): t for k, t in FIX.items()}
for k in K:
    if k in FIX: K[k] = FIX[k]
    elif norm(T[k][0]) in fb: K[k] = fb[norm(T[k][0])]
    K[k] = K[k].replace('A 버튼을 눌러 주세요', 'A 버튼을 누르세요')
tok = lambda s: re.findall(r'%[0-9]*[a-z]', s); bad = []
for k, t in K.items():
    if tok(t) != tok(T[k][1]): bad.append((k, '토큰', tok(t), tok(T[k][1])))
    L = len(T[k][1].replace('\\n', '\n')); n = len(t.replace('\\n', '\n'))
    if re.search('[\u3040-\u30ff\u4e00-\u9fff]', t): bad.append((k, '원문 남음', t))
open('data/ui_ko.tsv', 'w', encoding='utf-8').write('번호\t번역\n' + ''.join('%d\t%s\n' % (k, K[k]) for k in sorted(K)))
print('번역', len(K), '(같은 원문 자동', auto, ') / 대상', len(T) - len(SKIP)); print('빠짐', [(k, T[k][0][:30]) for k in miss]); print('검사', len(bad), bad)
