# -*- coding: utf-8 -*-
"""제목 띠(그물 무늬) 목록: 이름 → (묶음, [왼쪽부터 조각], 띠 시작 y 조각별, 한글). 화면에서 조각이 가로로 이어짐"""
B = {
 'course_qui': ('courseselect', ['new_cose_qui1.dds', 'new_cose_qui2.dds']), 'course_seg': ('courseselect', ['new_cose_seg1.dds', 'new_cose_seg2.dds']), 'course_tim': ('courseselect', ['new_cose_tim1.dds', 'new_cose_tim2.dds']),
 'car_chr': ('carselect', ['new_cs_back_chr1.dds', 'new_cs_back_chr2.dds', 'new_cs_back_chr22.dds']), 'maker_seg': ('carshop', ['new_cm_back_seg1.dds', 'new_cm_back_seg2.dds', 'new_cm_back_seg22.dds']), 'car_seg': ('carshop', ['new_cs_back_seg1.dds', 'new_cs_back_seg2.dds', 'new_cs_back_seg22.dds']),
 'maker_qui': ('singlerace', ['new_cm_back_qui1.dds', 'new_cm_back_qui2.dds', 'new_cm_back_qui22.dds']), 'car_qui': ('singlerace', ['new_cs_back_qui1.dds', 'new_cs_back_qui2.dds', 'new_cs_back_qui22.dds']),
 'maker_tim': ('timeattack', ['new_cm_back_tim1.dds', 'new_cm_back_tim2.dds', 'new_cm_back_tim22.dds']), 'car_tim': ('timeattack', ['new_cs_back_tim1.dds', 'new_cs_back_tim2.dds', 'new_cs_back_tim22.dds']),
 'event': ('eventrace01', ['new_eve_eveji1.dds', 'new_eve_eveji2.dds']), 'garage': ('garage', ['ga_ji_my1.dds', 'ga_ji_my2.dds']), 'mygarage': ('mygarage01', ['new_mg_ji1.dds', 'new_mg_ji2.dds']),
 'license': ('official01', ['new_li_ji1.dds', 'new_li_ji2.dds']), 'official': ('official01', ['new_off_back1X8.dds', 'new_off_back2X8.dds']), 'option': ('option', ['op_back01.dds', 'op_back02.dds']),
 'quick': ('quickbattle', ['new_qui_back1.dds', 'new_qui_back2.dds']), 'segagt': ('segagt01', ['new_segt_back1.dds', 'new_segt_back2.dds']), 'studio': ('stadio', ['sta_back1.dds', 'sta_back2.dds']),
}
Y0 = {'option': 33}
def strip(k):
    """이어 붙인 띠 → (RGBA 배열 40줄, y0, 조각 목록)"""
    import numpy as np, pics
    z, fs = B[k]; I = [pics.P(z, f) for f in fs]; arr = [np.asarray(i).copy() for i in I]; h = min(a.shape[0] for a in arr); a = np.concatenate([x[:h] for x in arr], 1)
    if k in Y0: y0 = Y0[k]
    else:
        s = a[:, :100, :3].astype(int); sat = (s.max(2) - s.min(2)).mean(1); ys = [y for y in range(h) if sat[y] > 70]; y0 = next(y for y in ys if any(abs(t - y - 36) <= 3 for t in ys))
    return a[y0:y0 + 42], y0, arr
def textbox(a):
    """글자 가로 범위: 안쪽 줄에 밝은 점(>170)이 세로로 3개 이상인 칸"""
    import numpy as np
    L = a[8:35, :, :3].astype(int).min(2); m = (L > 195).sum(0) >= 4; c = [x for x in range(60, a.shape[1] - 40) if m[x] and m[max(0, x - 6):x + 7].sum() >= 5]; return min(c) - 8, max(c) + 14
def plate(k):
    """빈 띠: 글자 칸을 같은 띠의 깨끗한 무늬에서 100×n 옮겨 복사(무늬 간격 25/3 → 100 에서 다시 맞음, 4의 배수라 블록 그대로)"""
    import numpy as np
    a, y0, arr = strip(k); p = a.copy(); x0, x1 = textbox(a); x0 &= ~3; x1 = (x1 + 3) & ~3; W = a.shape[1]; mid = (x0 + x1) // 2 & ~3; lim = x0
    if k == 'quick': mid = x1; lim = 128                         # 기둥 그림자(134~140) 앞 무늬만 씀
    for x in range(x0, x1, 4):
        if x < mid or x1 + 8 > W - 100:
            s = x
            while s >= lim: s -= 100
        else:
            s = x
            while s < x1: s += 100
            if s + 4 > W:
                s = x
                while s >= x0: s -= 100
        assert 0 <= s < W, (k, x, x0, x1); p[5:38, x:x + 4] = a[5:38, s:s + 4]
    return p, (x0, x1), y0, arr

TITLE = {'course_qui': '코스 선택', 'course_seg': '코스 선택', 'course_tim': '코스 선택', 'car_chr': '차 선택', 'car_seg': '차 선택', 'car_qui': '차 선택', 'car_tim': '차 선택',
         'maker_seg': '메이커 선택', 'maker_qui': '메이커 선택', 'maker_tim': '메이커 선택', 'event': '이벤트 레이스', 'garage': '내 차고', 'mygarage': '내 차고', 'license': '라이선스 테스트',
         'official': '공식전', 'option': '옵션', 'quick': '퀵 배틀', 'studio': '리플레이 스튜디오'}      # SEGA GT 2002 는 이름이라 그대로
def title(text, h=26, shear=0.2, wide=1.12, track=0.04):
    """기울임 제목: 흰 몸통(위 연회색)·검은 테두리 2px → RGBA(여백 포함)"""
    from PIL import Image, ImageDraw, ImageFont; import numpy as np, btn
    K = 8; f = ImageFont.truetype(btn.FD + btn.FONTS['나눔고딕 굵게'], 240); x = 40; L = Image.new('L', (280 * len(text) + 200, 420))
    d = ImageDraw.Draw(L)
    for c in text: d.text((x, 60), c, font=f, fill=255, stroke_width=3); x += f.getlength(c) * (0.8 if c == ' ' else 1) + 240 * track
    L = L.crop(L.getbbox()); L = L.resize((int(L.width * h * K / L.height * wide), h * K), Image.LANCZOS); ex = int(h * K * shear); pad = 5 * K
    M = Image.new('L', (L.width + ex + 2 * pad, h * K + 2 * pad)); M.paste(L, (pad, pad)); M = M.transform(M.size, Image.AFFINE, (1, shear, -shear * (h * K + pad), 0, 1, 0), Image.BICUBIC)
    M = M.resize((M.width // K * K, M.height // K * K)); a = np.asarray(M).astype(np.float32) / 255; e = np.zeros_like(a); r = 2 * K
    for dy in range(-r, r + 1, 3):
        for dx in range(-r, r + 1, 3):
            if dx * dx + dy * dy <= r * r: e = np.maximum(e, np.roll(np.roll(a, dy, 0), dx, 1))
    sm = lambda m: m.reshape(m.shape[0] // K, K, m.shape[1] // K, K).mean((1, 3)); A, Bd = sm(e), sm(a); H = A.shape[0]
    g = np.clip(np.linspace(206, 278, H), 0, 255)[:, None, None]; rgb = g * Bd[..., None] / np.maximum(A, 1e-6)[..., None]
    return Image.fromarray(np.dstack([np.repeat(rgb, 3, 2), A * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
def make(k):
    """→ (완성 띠, 원본 띠, y0, 조각)"""
    import numpy as np; from PIL import Image
    p, (x0, x1), y0, arr = plate(k); im = Image.fromarray(p); t = title(TITLE[k]); im.alpha_composite(t, ((x0 + 8 + x1 - 14) // 2 - t.width // 2, 21 - t.height // 2)); return np.asarray(im), strip(k)[0], y0, arr
