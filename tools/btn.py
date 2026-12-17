# -*- coding: utf-8 -*-
"""단추 글자 그림(판과 따로인 *_ji.dds) 한글 그리기: 8배로 그려 줄임(AA) · 몸통 한 색 + 바깥 테두리 2px, 원래 그림 크기·잉크 가운데 유지"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
FD = 'C:/claude/utils/font/'
FONTS = {'나눔고딕 굵게': 'nanum-gothic/NanumGothicExtraBold.ttf', '도현': 'dohyeon/DoHyeon-Regular.ttf', '블랙한산스': 'blackhansans/BlackHanSans-Regular.ttf'}
K = 8
def render(text, w, h, cx, font, body=(255, 255, 255), edge=(0, 0, 0), ol=1.5, wide=1.0, track=0.6):
    """글자 높이 = h − 테두리 양쪽. 세로 꽉 차게, 가로는 wide 배"""
    H = h * K; inner = int((h - 2 * ol) * K)
    f = ImageFont.truetype(FD + FONTS[font], 200)
    x = 0; L = Image.new('L', (200 * len(text) * 2, 400)); d = ImageDraw.Draw(L)
    for ch in text:
        d.text((x + 20, 60), ch, font=f, fill=255); x += f.getlength(ch) + track * K * 200 / inner
    L = L.crop(L.getbbox()); s = inner / L.height
    L = L.resize((int(L.width * s * wide), inner), Image.LANCZOS)
    c = Image.new('L', (w * K, H)); c.paste(L, (int(cx * K - L.width / 2), int(ol * K)))
    assert L.width + 2 * ol * K <= w * K, '글자가 그림 폭을 넘음'
    r = int(ol * K); a = np.asarray(c).astype(np.float32) / 255
    e = np.zeros_like(a)                                              # 둥근 테두리
    for dy in range(-r, r + 1, 2):
        for dx in range(-r, r + 1, 2):
            if dx * dx + dy * dy <= r * r: e = np.maximum(e, np.roll(np.roll(a, dy, 0), dx, 1))
    sm = lambda m: m.reshape(h, K, w, K).mean((1, 3))
    A, B = sm(e), sm(a); rgb = (np.array(body)[None, None] * B[..., None] + np.array(edge)[None, None] * (A - B)[..., None]) / np.maximum(A, 1e-6)[..., None]
    return Image.fromarray(np.dstack([rgb, A * 255]).clip(0, 255).round().astype(np.uint8), 'RGBA')
