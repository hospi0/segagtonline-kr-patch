# -*- coding: utf-8 -*-
r"""전체 빌드 파일(2026-12-17): work/build/ default.xbe · afs/fontpack.afs · afs/sprite.afs (디스크 쓰기 없음)
  글: data/ui_ko.tsv·car_ko.tsv → langus 구역을 처음부터 다시 쌓음(번역 없는 칸은 원문) · 언어 고정
  글꼴: 글 번호→글꼴(lang.MAP) 로 필요한 글자를 모아 us 글꼴에 추가(원래 블록 유지). 공용 글꼴(4번)은 XBE .data lang.COMMON(다른 언어 자리 COMMON_END 앞까지 씀)
  검사: 글자 빠짐 0 · 줄 수(게임 줄바꿈 규칙)"""
import sys, os, struct, hashlib, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.chdir(ROOT); sys.path.insert(0, HERE)
import afs, build_poc as P, pictable, lang as L_
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = P.FONT; NAMES = L_.NAMES; MAP = L_.MAP; N = 1702
SQ = re.compile('([,.!?…~:;]) +(?=[가-힣「0-9A-Za-z%<(])')


def load_ko():
    K = {}
    for f in ('data/ui_ko.tsv', 'data/car_ko.tsv', 'data/gtg_ko.tsv'):
        for l in open(f, encoding='utf-8').read().splitlines()[1:]:
            k, t = l.split('\t'); t = t.replace('\\n', '\n')
            # 부호 뒤 공백: 줄을 낱말 단위로 꺾는 엔진이라 문장 사이 공백은 남겨야 꺾을 자리가 생김 → 글꼴의 부호 오른쪽 여백 대신 공백 유지(아래 font 에서 공백 폭은 원래 값)
            K[int(k)] = t
    return K


def glyphs(x):
    n = struct.unpack_from('<I', x, 60)[0]; return {g[7]: g for g in (struct.unpack_from('<4f4H', x, 64 + 24 * i) for i in range(n))}


def add_glyphs(x, chars, maxh=1024):
    """원래 글꼴 장(블록 그대로) + 빠진 글자. 장은 필요한 만큼만 키움"""
    hd = struct.unpack_from('<I', x, 8)[0]; f0 = struct.unpack_from('<I', x, 24)[0]; W0, H0 = 1 << (f0 >> 20 & 15), 1 << (f0 >> 24 & 15)
    assert f0 >> 8 & 255 == 0x0F; h = struct.unpack_from('<I', x, 44)[0]; G = glyphs(x); need = sorted({ord(c) for c in chars if c != '\n'} - set(G))
    if not need: return x, 0
    size = round(15 * h / 17); f = ImageFont.truetype(FONT, size); bb = f.getbbox('한'); pit = h + 2
    used = max(round(g[3] * (H0 - 1)) for g in G.values()) + 1; start = (used + 3) & ~3          # 원래 글자 아래 첫 블록 줄
    w = {c: max(2, int(round(f.getlength(chr(c))))) for c in need}
    for W, H in sorted(((a, b) for a in (128, 256, 512) for b in (128, 256, 512, 1024) if a >= W0 and b >= H0), key=lambda t: (t[0] * t[1], abs(t[0] - t[1]))):
        pos = {}; X, Y = 0, start
        for c in need:
            if X + w[c] + 1 > W - 1: X = 0; Y += pit
            pos[c] = (X, Y); X += w[c] + 2
        if Y + h + 1 <= H - 1: break
    else: raise SystemExit('장 넘침')
    A = np.zeros((H, W), np.uint8); ty = (h - 1 - (bb[3] - bb[1]) + 1) // 2 - bb[1] + (1 if h >= 17 else 0)
    for c in need:
        X, Y = pos[c]; L = Image.new('L', (w[c], h + 1)); ImageDraw.Draw(L).text((0, ty), chr(c), font=f, fill=255); A[Y:Y + h + 1, X:X + w[c]] = np.asarray(L)
    tex = bytearray()
    for by in range(0, H, 4):
        for bx in range(0, W, 4):
            if by < start and bx < W0 and by < H0: o = hd + (by // 4) * (W0 // 4) * 16 + bx * 4; tex += x[o:o + 16]
            elif A[by:by + 4, bx:bx + 4].any(): tex += P.alpha5(A[by:by + 4, bx:bx + 4]) + b'\xff\xff\xff\xff\0\0\0\0'
            else: tex += bytes(8) + b'\xff\xff\xff\xff\0\0\0\0'
    recs = {}
    for c, g in G.items():
        q = [round(g[0] * (W0 - 1)), round(g[1] * (H0 - 1)), round(g[2] * (W0 - 1)), round(g[3] * (H0 - 1))]
        recs[c] = struct.pack('<4f4H', q[0] / (W - 1), q[1] / (H - 1), q[2] / (W - 1), q[3] / (H - 1), *g[4:])
    for c in need: X, Y = pos[c]; recs[c] = struct.pack('<4f4H', X / (W - 1), Y / (H - 1), (X + w[c] + 1) / (W - 1), (Y + h + 1) / (H - 1), 0, w[c], w[c], c)
    body = b''.join(recs[c] for c in sorted(recs)); nh = (64 + len(body) + 4 + 0x7FF) & ~0x7FF
    lg = lambda v: v.bit_length() - 1; hh = bytearray(x[:64]) + body + b'\xff\xff\xff\xff'; hh += b'\xad' * (nh - len(hh))
    struct.pack_into('<II', hh, 4, nh + len(tex), nh); struct.pack_into('<I', hh, 24, f0 & ~(0xFF << 20) | lg(W) << 20 | lg(H) << 24); struct.pack_into('<I', hh, 36, 24 + len(body))
    struct.pack_into('<II', hh, 48, W, H); struct.pack_into('<I', hh, 60, len(recs)); return bytes(hh) + bytes(tex), len(need)


def wrap(t, w, G, sp):
    """게임 0x15EA50(영어) 흉내 → 줄 목록"""
    out = []
    while t:
        x = 0; k = None
        for i, c in enumerate(t):
            if c == '\n': k = i + 1; break
            g = G.get(ord(c))
            if g is None: continue
            x += g[4] + g[6] + sp
            if x > w: k = i; break
        if k is None: out.append(t); break
        if t[k - 1:k] == '\n': out.append(t[:k - 1]); t = t[k:].lstrip(' '); continue
        j = k
        while j > 0 and t[j] != ' ': j -= 1
        k = j or k; k = max(k, 1); out.append(t[:k]); t = t[k:].lstrip(' ')
    return out


def width(t, G): return max((sum(G[ord(c)][4] + G[ord(c)][6] for c in l if ord(c) in G) for l in t.split('\n')), default=0)


def build_sprite():
    """일본어판이 따로 있던 안내 그림만 한글(tools/jpimg.py). 제목·단추는 영어 유지. 압축 크기는 원본과 똑같이"""
    import io, zipfile, jpimg, shutil, tempfile
    S0 = open('work/disc_jp/afs/sprite.afs', 'rb').read(); assert P.afs_replace(S0, {}) == S0; E = {n: S0[a:a + s] for n, a, s in afs.entries(S0)}; rep = {}; cnt = 0
    for zn, F in jpimg.images().items():
        z = E[zn]; Z = zipfile.ZipFile(io.BytesIO(z)); r = {}
        for fn, im in F.items():
            b = Z.read(fn); assert b[84:88] == b'DXT3'; lim = Z.getinfo(fn).compress_size; a0 = np.asarray(im).astype(int)
            for st in (1, 2, 3, 4, 5):                                       # 넘치면 알파 단계를 줄여 다시(모양은 그대로)
                a = a0.copy(); lv = (a[..., 3] * 15 + 127) // 255; lv = np.where((lv > 0) & (lv < 15), np.minimum(15, (lv + st // 2) // st * st), lv); a[..., 3] = lv * 17
                if st > 1: a[..., :3] = np.where(a[..., 3:] < 120, a[..., :3] // 64 * 64, a[..., :3]) if 'testcyuu' not in fn else np.where(a[..., :3] > 128, 255, 0)
                if 'keiko' in fn or 'seikou' in fn: a[..., :3] = 255          # 테두리 없는 흰 글자: 색은 흰색 하나
                a[a[..., 3] == 0] = 0
                q = P.dxt3(Image.fromarray(a.astype(np.uint8))); assert len(b) == 128 + len(q)
                try: P.deflate_exact(b[:128] + q, lim); break
                except SystemExit: pass
            else: raise SystemExit('!! 그림 용량 넘침 %s/%s (한도 %d)' % (zn, fn, lim))
            print('  그림 %-28s 한도 %5d · 알파 단계 %d' % (fn, lim, st)); r[fn] = b[:128] + q; cnt += 1
        nz = P.zip_replace(z, r); A, N_ = Z, zipfile.ZipFile(io.BytesIO(nz)); assert N_.testzip() is None and {n for n in A.namelist() if A.read(n) != N_.read(n)} == set(r); rep[zn] = nz
    out = P.afs_replace(S0, rep); assert len(out) == len(S0); open('work/build/afs/sprite.afs', 'wb').write(out)
    t = tempfile.mkdtemp(); shutil.copy('work/build/afs/sprite.afs', t); ok, bad = pictable.check(t); assert ok == 102, bad; print('그림 %d장 · 위치 표 %d/102' % (cnt, ok))


def main():
    sys.stdout.reconfigure(encoding='utf-8'); K = load_ko(); build_sprite()
    d = bytearray(open('work/disc_jp/default.xbe', 'rb').read()); B = struct.unpack_from('<I', d, 0x104)[0]; sh = struct.unpack_from('<I', d, 0x120)[0] - B; S = {}
    for i in range(struct.unpack_from('<I', d, 0x11C)[0]):
        fl, va, vs, ra, rs, na = struct.unpack_from('<6I', d, sh + 56 * i); S[bytes(d[na - B:na - B + 20]).split(b'\0')[0]] = (i, va, ra, rs)
    v2o = lambda v: next(ra + v - va for i, va, ra, rs in S.values() if va <= v < va + rs)
    i, va, ra, rs = S[b'langus']; T = 0x57180; txt = []
    for k in range(N):
        o = struct.unpack_from('<I', d, ra + T + 4 * k)[0] - va + ra; e = o
        while d[e:e + 2] != b'\0\0': e += 2
        txt.append(bytes(d[o:e]).decode('utf-16le'))
    new = [K.get(k, txt[k]) for k in range(N)]; blob = bytearray(); ptr = []; seen = {}
    for t in new:
        if t not in seen: seen[t] = len(blob); blob += t.encode('utf-16le') + b'\0\0'
        ptr.append(va + seen[t])
    assert len(blob) <= T, ('langus 넘침', len(blob), T); d[ra:ra + T] = blob + bytes(T - len(blob)); struct.pack_into('<%dI' % N, d, ra + T, *ptr)
    # 글꼴
    M = struct.unpack_from('<%di' % N, d, v2o(MAP)); chars = collections.defaultdict(set)
    for k in K: chars[M[k]] |= set(K[k])
    F = open('work/disc_jp/afs/fontpack.afs', 'rb').read(); E = {n: F[a:a + s] for n, a, s in afs.entries(F)}; rep = {}; GL = {}; GO = {}
    for s in sorted(chars):
        p = struct.unpack_from('<I', d, v2o(NAMES) + 4 * s)[0]; q = v2o(p); nm = bytes(d[q:q + 40]).split(b'\0')[0].decode() + '.xpr'
        if s == 4: o = v2o(L_.COMMON); x = bytes(d[o:o + struct.unpack_from('<I', d, o + 4)[0]])
        else: x = E[nm]
        y, n = add_glyphs(x, chars[s]); GL[s] = glyphs(y); GO[s] = glyphs(x); jp = len(E[nm.replace('_us', '_jp')]); f = struct.unpack_from('<I', y, 24)[0]
        print('%2d %-26s +%3d자 %4dx%-4d %7d → %7d B (일본어판 %d)%s' % (s, nm, n, 1 << (f >> 20 & 15), 1 << (f >> 24 & 15), len(x), len(y), jp, ' ★일본어판보다 큼' if len(y) > jp else ''))
        if s == 4: assert len(y) <= L_.COMMON_END - L_.COMMON; d[o:o + len(y)] = y
        else: rep[nm] = y
        for k in K:
            if M[k] == s: assert all(ord(c) in GL[s] or c == '\n' for c in K[k]), k
    open('work/build/afs/fontpack.afs', 'wb').write(P.afs_replace(F, rep))
    i, va, ra2, rs2 = S[b'.text']; o = L_.LANGCALL - va + ra2; assert d[o] == 0xE8 and struct.unpack_from('<i', d, o + 1)[0] + L_.LANGCALL + 5 == L_.LANGFN; d[o:o + 5] = b'\xb8\1\0\0\0'
    c = struct.unpack_from('<I', d, 0x118)[0] - B; assert struct.unpack_from('<I', d, c + 0xA0)[0] == 2; struct.pack_into('<I', d, c + 0xA0, 7)   # 지역: 일본 → 전부
    for nm in (b'langus', b'.text', b'.data'):
        i, va, r, z = S[nm]; d[sh + 56 * i + 36:sh + 56 * i + 56] = hashlib.sha1(struct.pack('<I', z) + d[r:r + z]).digest()
    open('work/build/default.xbe', 'wb').write(d)
    print('langus', len(blob), '/', T)
    # 줄 수·폭 검사: 어느 폭에서든 영어보다 줄이 늘면, 한 줄짜리(영어 폭 < 206)는 폭이 넓어지면 보고
    more = []; wide = []
    for k in sorted(K):
        s = M[k]; a, b = width(txt[k], GO[s]), width(K[k], GL[s])
        W = [w for w in (190, 206, 260, 330, 400, 480, 560) if len(wrap(K[k], w, GL[s], 0)) > len(wrap(txt[k], w, GO[s], 0))]
        if W: more.append((k, s, a, b, W, K[k][:30]))
        elif b > a and b < 190 and b > a * 1.15 and b - a > 8: wide.append((k, s, a, b, K[k]))
    print('줄 늘어남', len(more)); [print('  ', m) for m in more]; print('폭 넓어짐', len(wide)); [print('  ', m) for m in wide]


if __name__ == '__main__': main()
