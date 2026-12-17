# -*- coding: utf-8 -*-
"""★XBE 그림 위치 표(lang.PICTAB, 24 B × 337): {표 주소, 개수, …} → 12 B {zip 안 머리 위치+4, 압축 크기, 그림 번호}.
게임은 zip 목차를 안 보고 이 값으로 바로 읽음 → 그림을 바꿔도 «머리 위치·압축 크기»가 원본과 같아야 함(12-17 시험판 크래시)."""
import sys, io, zipfile, struct, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import afs
from lang import d, v2o, PICTAB
def tables():
    out = []
    for k in range(337):
        t, c = struct.unpack_from('<II', d, v2o(PICTAB + 24 * k)); o = v2o(t)
        out.append([struct.unpack_from('<III', d, o + 12 * j) for j in range(c)])
    return out
def zipset(z): return {(i.header_offset + 4, i.compress_size) for i in zipfile.ZipFile(io.BytesIO(z)).infolist()}
def check(afsdir):
    """표마다 모든 그림이 들어맞는 zip 이 있는지. → (맞은 표 수, 안 맞은 표)"""
    sets = []
    for p in sorted(glob.glob(afsdir + '/*.afs')):
        x = open(p, 'rb').read()
        sets += [(n, zipset(x[a:a + s])) for n, a, s in afs.entries(x) if x[a:a + 2] == b'PK' and n.startswith('pic')]
    ok = 0; bad = []
    for k, T in enumerate(tables()):
        S = {(a, b) for a, b, _ in T}
        if any(S <= q for _, q in sets): ok += 1
        else: bad.append((k, len(T), max((len(S & q), n) for n, q in sets)))
    return ok, bad
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); print(sys.argv[1], check(sys.argv[1]))
