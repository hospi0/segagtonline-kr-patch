# -*- coding: utf-8 -*-
"""그림 번호(코드가 쓰는 id) → (묶음 이름, 파일). 표 0x33D328: 아래 16비트 = 묶음 표 번호, 위 16비트 = 그 안 순번(0x3868D4)"""
import struct, zipfile, io, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import afs, pictable; from lang import d, v2o
T = pictable.tables(); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ZI = []
for p in sorted(glob.glob(R + '/work/disc_jp/afs/*.afs')):
    x = open(p, 'rb').read()
    for n, a, s in afs.entries(x):
        if x[a:a + 2] == b'PK' and n.startswith('pic'): ZI.append((n[4:-4], {i.header_offset + 4: i.filename for i in zipfile.ZipFile(io.BytesIO(x[a:a + s])).infolist()}, {(i.header_offset + 4, i.compress_size) for i in zipfile.ZipFile(io.BytesIO(x[a:a + s])).infolist()}))
NAME = {}
for k, t in enumerate(T):
    S = {(a, b) for a, b, _ in t}; m = [z for z in ZI if S <= z[2]]; NAME[k] = m[0] if m else None
ID = {}
for k, t in enumerate(T):
    for a, b, i in t: ID[i] = (NAME[k][0], NAME[k][1][a]) if NAME[k] else None
def name(i): return ID.get(i)
