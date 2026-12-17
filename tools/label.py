# -*- coding: utf-8 -*-
"""글자만 있는 그림(판과 따로)을 원본에서 잰 몸통색·테두리색·높이·가운데 그대로 한글로. python tools/label.py → 비교 그림"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pics, btn; import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def find(z, stem):
    N = pics.Z[z].namelist(); f = [n for n in N if n == stem + '.dds'] or [n for n in N if n[:-4].endswith(stem)]
    assert len(f) == 1, (z, stem, f, [n for n in N if stem[-6:] in n][:5]); return f[0]
def measure(im):
    a = np.asarray(im).astype(int); A = a[..., 3]; s = A > 40; ys, xs = np.nonzero(s); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    op = A > 220; lum = a[..., :3].sum(2)
    # 바깥 테두리 = 불투명 점 가운데 투명(또는 그림 밖)에 붙은 점, 몸통 = 나머지 중 가장 흔한 색
    pad = np.pad(A, 1); near = np.minimum.reduce([pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]]) < 120
    E, I = a[op & near][:, :3], a[op & ~near][:, :3]
    q = (a[op][:, :3] // 24); u, c = np.unique(q, axis=0, return_counts=True); top = [tuple(u[i] * 24 + 12) for i in np.argsort(-c)[:6]]
    edge = tuple(np.median(E, 0)) if len(E) else None
    body = next((t for t in top if edge is None or np.abs(np.array(t) - edge).sum() > 150), None)
    if body is None: body, edge = tuple(np.median(a[op][:, :3], 0)), None
    sel = a[op][np.abs(a[op][:, :3] - np.array(body)).sum(1) < 70][:, :3]; body = tuple(np.median(sel, 0)) if len(sel) else body
    soft = ((A > 10) & (A < 200)).sum() / max(1, op.sum())
    return bb, body, edge, soft
def draw(im, text, font='나눔고딕 굵게', name=''):
    if '|' in text:                                                   # 두 줄: 위아래 반씩
        p = text.split('|'); h2 = im.height // 2; (x0, y0, x1, y1), *_ = measure(im); o = Image.new('RGBA', im.size, (0, 0, 0, 0)); m = (y0 + y1) // 2
        for i, t in enumerate(p): o.alpha_composite(draw(im.crop((0, y0 if i == 0 else m, im.width, m if i == 0 else y1)), t, font, name), (0, y0 if i == 0 else m))
        return o
    w, h = im.size; (x0, y0, x1, y1), body, edge, soft = measure(im); H = y1 - y0; cx = (x0 + x1) / 2; glow = 'actv' in name; left = x0 <= 6 and w - x1 > 10
    ol = 0 if edge is None or glow else (1.5 if H <= 17 else 2)
    if glow: H0 = H - 6; y0 += 3
    else: H0 = H
    H0 = max(H0, min(h - (6 if glow else 0), 12 if not ol else 15)) ; y0 = min(y0, h - H0); y0 = max(0, y0)
    wide = 1.15
    while True:
        try: t = btn.render(text, w, int(H0), cx, font, body=body, edge=edge or body, ol=ol, wide=wide); break
        except AssertionError:
            wide -= 0.05
            if wide < 0.8: raise
    if left:
        b = t.getchannel('A').getbbox(); u = Image.new('RGBA', t.size, (0, 0, 0, 0)); u.paste(t.crop(b), (x0, b[1])); t = u
    out = Image.new('RGBA', (w, h), tuple(int(v) for v in (edge or body)) + (0,)); 
    if glow:
        g = Image.new('RGBA', (w, h), tuple(int(v) for v in body) + (0,)); g.alpha_composite(t, (0, int(y0))); al = g.getchannel('A').filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(150, int(v * 1.1))); g2 = Image.new('RGBA', (w, h), tuple(int(v) for v in body) + (255,)); g2.putalpha(al); out = g2
    out.alpha_composite(t, (0, int(y0))); return out
def rows():
    for l in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data/gfx_labels.tsv'), encoding='utf-8').read().splitlines()[1:]:
        if l.strip(): z, s, t = l.split('\t'); yield z, find(z, s), t
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); R = list(rows()); only = sys.argv[1:]; R = [r for r in R if not only or r[0] in only]; f = ImageFont.truetype(btn.FD + btn.FONTS['나눔고딕 굵게'], 13)
    cells = [(pics.P(z, n), z, n, t) for z, n, t in R]; S = Image.new('RGB', (1640, 4000), (70, 70, 100)); D = ImageDraw.Draw(S); x = y = rowh = 0
    for im, z, n, t in cells:
        k = draw(im, t, name=n); W = 2 * im.width + 20
        if x + W > 1640: x = 0; y += rowh; rowh = 0
        D.text((x + 2, y), n[:-4][-30:], font=f, fill='yellow'); S.paste(im, (x, y + 18), im); S.paste(k, (x + im.width + 6, y + 18), k); x += W; rowh = max(rowh, im.height + 22)
    S.crop((0, 0, 1640, y + rowh)).save('work/preview/단추글자_비교.png'); print(len(cells), y + rowh)
