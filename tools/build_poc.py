# -*- coding: utf-8 -*-
r"""PoC 빌드 파일(2026-12-17) — work/build/ 에 default.xbe · afs/fontpack.afs · afs/sprite.afs (디스크 쓰기 없음)
  글: data/poc_ko.tsv(번호·번역) → langus 구역 제자리(원문 길이 이하) · 언어 고정 0x16A0BE → mov eax,1
  글꼴: mainmenufont_us 를 128×256 으로 늘려 한글 추가(원래 영어 글자 블록 그대로)
  그림: 저장/불러오기·옵션 글자 그림(판은 그대로)"""
import sys, os, struct, hashlib, io, zlib, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.chdir(ROOT); sys.path.insert(0, HERE)
import afs, btn
import numpy as np
from PIL import Image, ImageDraw, ImageFont
PUNCT = ',.!?…~:;'
FONT = 'C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf'


def rows():
    import re
    out = {}
    for l in open('data/poc_ko.tsv', encoding='utf-8').read().splitlines()[1:]:
        k, t = l.split('\t'); out[int(k)] = re.sub('([%s]) +' % re.escape(PUNCT), r'\1', t)
    return out


# ---------- DXT
def alpha5(a):
    a = a.reshape(16).astype(int); hi, lo = a.max(), a.min()
    if hi == lo: return bytes([hi, lo]) + bytes(6)
    pal = [hi, lo] + [(hi * (7 - i) + lo * i) // 7 for i in range(1, 7)]; bits = 0
    for i, v in enumerate(a): bits |= min(range(8), key=lambda j: abs(pal[j] - v)) << (3 * i)
    return bytes([hi, lo]) + bits.to_bytes(6, 'little')


def dxt3(im):
    a = np.asarray(im).astype(int); h, w = a.shape[:2]; out = b''
    to = lambda c: (int(c[0]) * 31 + 127) // 255 << 11 | (int(c[1]) * 63 + 127) // 255 << 5 | (int(c[2]) * 31 + 127) // 255
    fr = lambda c: np.array([(c >> 11) * 255 // 31, (c >> 5 & 63) * 255 // 63, (c & 31) * 255 // 31])
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            b = a[y:y + 4, x:x + 4].reshape(16, 4); al = 0
            for i in range(16): al |= int((b[i, 3] * 15 + 127) // 255) << (4 * i)
            vis = b[b[:, 3] > 8][:, :3]
            if len(vis) == 0: vis = np.zeros((1, 3), int)
            s = vis.sum(1); c0, c1 = to(vis[s.argmax()]), to(vis[s.argmin()])
            if c0 < c1: c0, c1 = c1, c0
            C0, C1 = fr(c0), fr(c1); pal = np.array([C0, C1, (2 * C0 + C1) // 3, (C0 + 2 * C1) // 3])
            ix = ((b[:, None, :3] - pal[None]) ** 2).sum(2).argmin(1); bits = 0
            for i in range(16): bits |= int(ix[i]) << (2 * i)
            out += al.to_bytes(8, 'little') + struct.pack('<HHI', c0, c1, bits)
    return out


# ---------- 글꼴
def font_xpr(x, chars, size=15):
    n = struct.unpack_from('<I', x, 60)[0]; W, H0, H = 128, 128, 256; hd = struct.unpack_from('<I', x, 8)[0]
    recs = {}
    for i in range(n):
        g = struct.unpack_from('<4f4H', x, 64 + 24 * i); px = [round(v * 127) for v in g[:4]]
        recs[g[7]] = struct.pack('<4f4H', px[0] / 127, px[1] / 255, px[2] / 127, px[3] / 255, *g[4:])
    A = np.zeros((H, W), np.uint8); f = ImageFont.truetype(FONT, size); X, Y = 0, 19 * 5     # 4줄(0~75) 뒤, 블록 경계(76) 다음 줄부터
    asc = f.getbbox('한')
    for ch in sorted(set(chars)):
        if ord(ch) in recs: continue
        assert '가' <= ch <= '힣', ('글꼴에 없는 글자', ch)
        w = int(round(f.getlength(ch)))
        if X + w + 1 > 127: X = 0; Y += 19
        assert Y + 18 <= 255, '장 넘침'
        L = Image.new('L', (w, 18)); ImageDraw.Draw(L).text((0, 1 + (16 - (asc[3] - asc[1])) // 2 - asc[1]), ch, font=f, fill=255)
        A[Y:Y + 18, X:X + w] = np.maximum(A[Y:Y + 18, X:X + w], np.asarray(L))
        recs[ord(ch)] = struct.pack('<4f4H', X / 127, Y / 255, (X + w + 1) / 127, (Y + 18) / 255, 0, w, w, ord(ch)); X += w + 2
    tex = bytearray(x[hd:hd + W * H0])
    for by in range(H0, H, 4):
        for bx in range(0, W, 4): tex += alpha5(A[by:by + 4, bx:bx + 4]) + b'\xff\xff\xff\xff\0\0\0\0'
    for by in range(76, H0, 4):                                    # 원래 장의 빈 아래쪽
        for bx in range(0, W, 4):
            o = (by // 4) * (W // 4) * 16 + bx * 4
            if A[by:by + 4, bx:bx + 4].any(): tex[o:o + 16] = alpha5(A[by:by + 4, bx:bx + 4]) + b'\xff\xff\xff\xff\0\0\0\0'
    m = len(recs); body = b''.join(recs[k] for k in sorted(recs)); nh = (64 + len(body) + 4 + 0x7FF) & ~0x7FF
    fmt = struct.unpack_from('<I', x, 24)[0] & ~(15 << 24) | 8 << 24
    h = bytearray(x[:64]) + body + b'\xff\xff\xff\xff'; h += b'\xad' * (nh - len(h))
    struct.pack_into('<II', h, 4, nh + len(tex), nh); struct.pack_into('<I', h, 24, fmt); struct.pack_into('<I', h, 36, 24 + len(body))
    struct.pack_into('<I', h, 52, H); struct.pack_into('<I', h, 60, m)
    return bytes(h) + bytes(tex), m


# ---------- 묶음
def deflate_exact(raw, T):
    """★압축 크기를 원본과 똑같이(XBE 위치 표가 머리 위치·압축 크기를 박아 둠). 모자라면 앞에 빈 블록(00 00 00 FF FF, 5 B)을 채움"""
    for lv in range(9, 0, -1):
        for mem in range(9, 0, -1):
            for st in (0, 1, 2, 4):
                c = zlib.compressobj(lv, zlib.DEFLATED, -15, mem, st); x = c.compress(raw) + c.flush(); n = T - len(x)
                if n >= 0 and n % 5 == 0:
                    y = b'\0\0\0\xff\xff' * (n // 5) + x; q = zlib.decompressobj(-15); assert q.decompress(y) == raw and q.eof and not q.unused_data; return y
    raise SystemExit('⛔ 압축 크기를 원본 %d B 에 못 맞춤' % T)


def zip_replace(z, rep):
    """원래 순서·머리·압축 바이트 그대로, rep 의 파일만 다시 압축"""
    Z = zipfile.ZipFile(io.BytesIO(z)); out = bytearray(); cd = bytearray(); done = set()
    for i in Z.infolist():
        o = i.header_offset; nl, el = struct.unpack_from('<HH', z, o + 26); hdr = bytearray(z[o:o + 30 + nl + el]); data = z[o + len(hdr):o + len(hdr) + i.compress_size]
        crc, us = i.CRC, i.file_size
        if i.filename in rep:
            raw = rep[i.filename]; assert len(raw) == us; data = deflate_exact(raw, i.compress_size); crc = zlib.crc32(raw); done.add(i.filename)
        assert not i.flag_bits & 8; struct.pack_into('<III', hdr, 14, crc, len(data), us); off = len(out); out += hdr + data
        cd += struct.pack('<4s6H3I5H2I', b'PK\1\2', i.create_version | i.create_system << 8, i.extract_version, i.flag_bits, i.compress_type,
                          *struct.unpack_from('<HH', hdr, 10), crc, len(data), us, nl, 0, 0, 0, i.internal_attr, i.external_attr, off) + hdr[30:30 + nl]
    assert done == set(rep); n = len(Z.infolist())
    return bytes(out) + bytes(cd) + struct.pack('<4s4H2IH', b'PK\5\6', 0, 0, n, n, len(cd), len(out), 0)


def afs_replace(d, rep):
    """항목 바꿔 다시 쌓기(0x800 정렬·이름표 유지). rep 비면 원본과 바이트 동일해야 함"""
    E = afs.entries(d); n = len(E); first = E[0][1]; out = bytearray(d[:first]); pos = []
    to, tz = struct.unpack_from('<II', d, 8 + 8 * n); tpos = 8 + 8 * n
    if not to: tpos = first - 8; to, tz = struct.unpack_from('<II', d, tpos)
    tab = bytearray(d[to:to + tz])
    for k, (nm, o, s) in enumerate(E):
        x = rep.get(nm, d[o:o + s]); end = E[k + 1][1] if k + 1 < n else to
        pos.append((len(out), len(x))); pad = d[o + s:end] if nm not in rep else bytes(-len(x) % 0x800); out += x + pad
        if len(x) != s:
            if struct.unpack_from('<I', tab, 48 * k + 44)[0] == s: struct.pack_into('<I', tab, 48 * k + 44, len(x))
    for k, (o, s) in enumerate(pos): struct.pack_into('<II', out, 8 + 8 * k, o, s)
    struct.pack_into('<II', out, tpos, len(out), tz); out += tab + d[to + tz:]
    return bytes(out)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    R = rows(); src = lambda p: open('work/disc/' + p, 'rb').read()
    # 실행 파일
    d = bytearray(src('default.xbe')); B = struct.unpack_from('<I', d, 0x104)[0]; sh = struct.unpack_from('<I', d, 0x120)[0] - B; S = {}
    for i in range(struct.unpack_from('<I', d, 0x11C)[0]):
        fl, va, vs, ra, rs, na = struct.unpack_from('<6I', d, sh + 56 * i); S[bytes(d[na - B:na - B + 20]).split(b'\0')[0]] = (i, va, ra, rs)
    i, va, ra, rs = S[b'langus']
    for k, t in R.items():
        o = struct.unpack_from('<I', d, ra + 0x57180 + 4 * k)[0] - va + ra; e = o
        while d[e:e + 2] != b'\0\0': e += 2
        b = t.encode('utf-16le'); assert len(b) <= e - o, ('원문보다 긺', k); d[o:e] = b + bytes(e - o - len(b))
    i, va, ra, rs = S[b'.text']; o = 0x16A0BE - va + ra; assert d[o] == 0xE8 and struct.unpack_from('<i', d, o + 1)[0] + 0x16A0C3 == 0x189A14; d[o:o + 5] = b'\xb8\1\0\0\0'
    for nm in (b'langus', b'.text'):
        i, va, ra, rs = S[nm]; d[sh + 56 * i + 36:sh + 56 * i + 56] = hashlib.sha1(struct.pack('<I', rs) + d[ra:ra + rs]).digest()
    open('work/build/default.xbe', 'wb').write(d)
    # 글꼴
    F = src('afs/fontpack.afs'); assert afs_replace(F, {}) == F, 'fontpack 왕복 다름'
    nm = 'mainmenufont_us.xpr'; x = [F[a:a + s] for n, a, s in afs.entries(F) if n == nm][0]; nx, m = font_xpr(x, ''.join(R.values()))
    F2 = afs_replace(F, {nm: nx}); open('work/build/afs/fontpack.afs', 'wb').write(F2); open('work/build/%s' % nm, 'wb').write(nx)
    # 그림
    P = src('afs/sprite.afs'); assert afs_replace(P, {}) == P, 'sprite 왕복 다름'
    zn = 'pic_spr_mainmenu.zip'; z = [P[a:a + s] for n, a, s in afs.entries(P) if n == zn][0]; Z = zipfile.ZipFile(io.BytesIO(z)); assert zip_replace(z, {}) == z, 'zip 왕복 다름'
    rep = {}
    for fn, t, w, cx in (('new_ma_pu_save_ji.dds', '저장/불러오기', 256, 127.5), ('new_ma_pu_opti_ji.dds', '옵션', 128, 63)):
        b = Z.read(fn); im = btn.render(t, w, 16, cx, '나눔고딕 굵게', wide=1.15).transpose(Image.FLIP_TOP_BOTTOM); q = dxt3(im); assert len(b) == 128 + len(q); rep[fn] = b[:128] + q
    nz = zip_replace(z, rep); Zn = zipfile.ZipFile(io.BytesIO(nz)); assert Zn.testzip() is None
    assert [n for n in Z.namelist() if Z.read(n) != Zn.read(n)] == list(rep) or set(n for n in Z.namelist() if Z.read(n) != Zn.read(n)) == set(rep)
    P2 = afs_replace(P, {zn: nz}); open('work/build/afs/sprite.afs', 'wb').write(P2)
    import pictable, tempfile, shutil
    t = tempfile.mkdtemp(); shutil.copy('work/build/afs/sprite.afs', t); ok, bad = pictable.check(t); t2 = tempfile.mkdtemp(); shutil.copy('work/disc/afs/sprite.afs', t2); ok0, _ = pictable.check(t2)
    assert ok == ok0, ('그림 위치 표 어긋남', ok, ok0); print('그림 위치 표 sprite', ok, '=', ok0)
    print('글자 %d개 · 글꼴 %d → %d B · fontpack %d → %d · sprite %d → %d' % (m, len(x), len(nx), len(F), len(F2), len(P), len(P2)))


if __name__ == '__main__': main()
