# -*- coding: utf-8 -*-
"""원본 XISO 사본에 바뀐 파일들을 끝에 붙이고 폴더 항목(시작 섹터·크기)만 고침 (12-17: 하위 폴더 파일까지)
  build_iso.py <원본> <출력> — work/build 의 default.xbe · afs/fontpack.afs · afs/sprite.afs (세가 GT, 멕어썰트 2 build_iso 바탕)"""
import sys, os, struct, shutil, hashlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xiso import Xiso, entry_offsets
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda *p: os.path.join(ROOT, 'work', *p)
REPL = [(p, W('build', *p.split('\\')), W('disc_jp', *p.split('\\'))) for p in ('default.xbe', 'afs\\fontpack.afs', 'afs\\sprite.afs')]
HF = os.path.join(ROOT, 'data', 'afs_sizes.json'); HIST = json.load(open(HF)) if os.path.exists(HF) else {}
src, dst = sys.argv[1:3]; assert os.path.abspath(src) != os.path.abspath(dst)
x = Xiso(src); E = entry_offsets(x); F = x.files()
size = os.path.getsize(src); assert size % 2048 == 0
shutil.copyfile(src, dst); end = size; done = []
with open(dst, 'r+b') as f:
    for path, newp, oldp in REPL:
        if not os.path.exists(newp): continue
        new = open(newp, 'rb').read(); old = open(oldp, 'rb').read()
        if path.endswith('.afs'):                              # ★하드 사본(Z:\\afs)은 크기만 비교(0x19F980: 사본 ≥ 디스크+0x800 이면 그대로 씀) → 내용이 바뀌면 예전 어느 판보다도 크게
            h = hashlib.md5(new).hexdigest(); L = HIST.setdefault(path, {'': len(old)})
            if h in L: size_ = L[h]
            else: size_ = max(max(L.values()) + 0x800, len(new) + (-len(new) % 0x800)); L[h] = size_
            new += bytes(size_ - len(new))
        eo = E[path]; o, n = F[path]; x.f.seek(o); assert n == len(old) and x.f.read(n) == old, ('원본이 다름', path)
        f.seek(end); f.write(new + b'\0' * (-len(new) % 2048))
        f.seek(eo + 4); f.write(struct.pack('<II', end // 2048, len(new)))
        end += len(new) + (-len(new) % 2048); done.append((path, new))
a, b = Xiso(src).files(), Xiso(dst).files()
assert a.keys() == b.keys(); print('위치·크기 바뀐 파일', len([k for k in a if a[k] != b[k]]), [k.split('\\')[-1] for k in a if a[k] != b[k]], '전체', len(a))
with open(dst, 'rb') as f:
    for path, new in done:
        o, n = b[path]; f.seek(o); assert f.read(n) == new, path
print('검산 통과', os.path.getsize(dst))

json.dump(HIST, open(HF, 'w'), indent=1); print('afs 크기 기록', {k: max(v.values()) for k, v in HIST.items()})
