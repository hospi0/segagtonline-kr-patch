# -*- coding: utf-8 -*-
"""일본판에서 일본어 그림이 따로 있는 것만 한글로(하스피 12-17 기준). 영어판 파일 자리에 넣음. python tools/jpimg.py → 비교 그림"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pics, btn; import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, R, G, K = (255, 255, 255), (255, 0, 0), (48, 160, 40), (0, 0, 0); S = 8
def line(segs, h, ol=1.5, edge=K, shear=0, wide=1.05, grad=None):
    """segs=[(글, 색)…] 높이 h(테두리 빼고 한글 잉크 높이) → RGBA"""
    f = ImageFont.truetype(btn.FD + btn.FONTS['나눔고딕 굵게'], 200); bb = f.getbbox('합'); sc = h * S / (bb[3] - bb[1]); pad = 4
    tot = sum(f.getlength(t) for t, _ in segs); cv = Image.new('RGBA', (int(tot) + 80, 420), (0, 0, 0, 0)); x = 40
    for t, c in segs: ImageDraw.Draw(cv).text((x, 100 - bb[1]), t, font=f, fill=tuple(c) + (255,)); x += f.getlength(t)
    top = 100 - 30; cv = cv.crop((0, top, cv.width, 100 + (bb[3] - bb[1]) + 50)); cv = cv.resize((int(cv.width * sc * wide), int(cv.height * sc)), Image.LANCZOS)
    P = pad * S; M = Image.new('RGBA', ((cv.width + 2 * P) // S * S + S, (cv.height + 2 * P) // S * S + S), (0, 0, 0, 0)); M.paste(cv, (P, P))
    if shear: M = M.transform((M.width + int(M.height * shear) // S * S + S, M.height), Image.AFFINE, (1, shear, -shear * M.height, 0, 1, 0), Image.BICUBIC)
    a = np.asarray(M).astype(np.float32); al = a[..., 3] / 255; e = al.copy(); r = int(ol * S)
    for dy in range(-r, r + 1, 2):
        for dx in range(-r, r + 1, 2):
            if r and dx * dx + dy * dy <= r * r: e = np.maximum(e, np.roll(np.roll(al, dy, 0), dx, 1))
    sm = lambda m: m.reshape(m.shape[0] // S, S, m.shape[1] // S, S).mean((1, 3)); A, B = sm(e), sm(al); rgb = np.stack([sm(a[..., i] * al) for i in range(3)], 2)
    if grad is not None:
        H = A.shape[0]; t = np.clip((np.arange(H) - pad - 30 * sc / S) / h, 0, 1)[:, None, None]; g = (1 - t) * np.array(grad[0]) + t * np.array(grad[1]); rgb = g * B[..., None]
    rgb = (rgb + np.array(edge) * (A - B)[..., None]) / np.maximum(A, 1e-6)[..., None]
    im = Image.fromarray(np.dstack([rgb, A * 255]).clip(0, 255).astype(np.uint8)); return im.crop(im.getchannel('A').getbbox())
def seg(s):
    out = []; c = W
    for t in re.split(r'(\{.\})', s):
        if t in ('{r}', '{w}', '{g}'): c = {'r': R, 'w': W, 'g': G}[t[1]]
        elif t: out.append((t, c))
    return out
def canvas(u): return Image.new('RGBA', u.size, (0, 0, 0, 0))
def block(u, lines, x, y, h, pitch, **k):
    """가운뎃줄 기준 왼쪽 맞춤: 줄마다 한글 잉크 위 = y + n*pitch"""
    o = canvas(u)
    for n, s in enumerate(lines):
        t = line(seg(s), h, **k); ref = line([('합', W)], h, **k); o.alpha_composite(t, (x, y + n * pitch + min(0, ref.height - t.height) // 2)); assert x + t.width <= u.width, (s, t.width)
    return o
def center(u, s, h, cx, cy, segs=None, **k):
    o = canvas(u); t = line(segs or seg(s), h, **k); assert t.width <= u.width and t.height <= u.height, (s, t.size, u.size); o.alpha_composite(t, (max(0, min(u.width - t.width, int(cx - t.width / 2))), max(0, min(u.height - t.height, int(cy - t.height / 2))))); return o
def box(u):
    """수리 중 판: 글자 뺀 빈 판(안쪽 한 색) 위에"""
    a = np.asarray(u).copy(); inner = a[18:46, 36:218]; v, c = np.unique(inner.reshape(-1, 4), axis=0, return_counts=True); a[18:46, 36:218] = v[c.argmax()]; o = Image.fromarray(a)
    t = line([('수리 중', (10, 10, 14))], 18, ol=0); o.alpha_composite(t, (127 - t.width // 2, 32 - t.height // 2)); return o
E_, C1, OF, LE, LR, PR, EV = 'licenserace_e', 'chronicle01', 'official01', 'licenserace_e', 'licenserace', 'prize', 'eventrace01'
J = {
 (C1, 'new_ch_quick_kanou_us'): lambda u: block(u, ['{g}QUICK BATTLE{w}에서', '새 차를 쓸 수 있습니다!!'], 12, 8, 17, 25),
 (C1, 'new_ch_setu_ji_us'): lambda u: block(u, ['모두 6개 스테이지를 3위 안에 들며 나아갑니다.', '{r}1위는 5포인트{w}, {r}2위는 3포인트{w},', '{r}3위는 2포인트{w}를 얻을 수 있습니다.', '스테이지를 클리어할 때마다 포인트를 써서', '파츠를 강화할 수 있습니다.'], 54, 2, 16, 24),
 (LR, 'li_testcyuu_us'): lambda u: center(u, '', 14, 64, 10, [('테스트 중!!', R)]),
 (OF, 'new_2sizun_us'): lambda u: block(u, ['두 번째 시즌이 시작됐다!!', '모든 레이스에서 1위를 차지해', '세계 최고의 자리를 노려라!!'], 62, 0, 16, 21),
 (OF, 'lic_njyou_syotei_us'): lambda u: block(u, ['{r}정해진 차{w}로 지정된 코스를 제한 시간 안에', '완주하세요. 단, 잘못된 운전을 하면 화면 오른쪽', '게이지가 줄어들고, 게이지가 0이 되면', '그 시점에서 실격됩니다.'], 77, 26, 14, 19, ol=1.2),
 (PR, 'cong_dama_abody'): box,
 (PR, 'cong_ji_goods'): lambda u: center(u, '상품을 획득했습니다!!', 24, 128, 24, shear=0.15, ol=2, wide=0.95),
 (PR, 'cong_ji_you'): lambda u: center(u, '특별상을 획득했습니다!!', 24, 256, 15, shear=0.15, ol=2),
 (EV, 'eve_pu_no_ji'): lambda u: center(u, '', 20, 64, 16, [('출전 불가', R)], ol=2),
 (E_, 'eng_lic_keiko_ji_enseki'): lambda u: center(u, '연석 올라타기', 14, 128, 8, ol=0),
 (E_, 'eng_lic_keiko_ji_harf'): lambda u: center(u, '하프 스핀', 15, 64, 16, ol=0), (E_, 'eng_lic_keiko_ji_kousu'): lambda u: center(u, '코스 이탈', 14, 64, 8, ol=0),
 (E_, 'eng_lic_keiko_ji_pairon'): lambda u: center(u, '파일런 접촉', 15, 64, 16, ol=0), (E_, 'eng_lic_keiko_ji_sokuhe'): lambda u: center(u, '측벽 접촉', 14, 64, 8, ol=0),
 (E_, 'eng_lic_keiko_ji_supin'): lambda u: center(u, '스핀', 15, 64, 16, ol=0), (E_, 'eng_lic_kyu_seikou'): lambda u: center(u, '라이선스를 획득했습니다!!', 18, 222, 16, ol=0),
}
def images():
    """{묶음: {파일: 저장 방향(위아래 뒤집힌) RGBA}}"""
    out = {}
    for (z, n), fn in J.items(): out.setdefault('pic_spr_%s.zip' % z, {})[n + '.dds'] = fn(pics.P(z, n + '.dds')).transpose(Image.FLIP_TOP_BOTTOM)
    return out
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); Q = Image.new('RGB', (1060, 3000), (70, 70, 110)); D = ImageDraw.Draw(Q); y = 0
    for (z, n), fn in J.items():
        u = pics.P(z, n + '.dds'); k = fn(u); D.text((2, y), z + '/' + n, fill='yellow'); Q.paste(u, (0, y + 12), u); Q.paste(k, (530, y + 12), k); y += u.height + 18
    Q.crop((0, 0, 1060, y)).save('work/preview/안내그림_영어_한글.png'); print(len(J), y)
