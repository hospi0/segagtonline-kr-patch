# -*- coding: utf-8 -*-
"""fontpack 의 XPR0 글꼴 읽기: 머리 12 B · 텍스처 20 B · 0x80000000+길이 · 머리 28 B(높이·폭·장높이·?·글자수) · 글자 24 B"""
import struct, io
from PIL import Image
def parse(x):
    tot, hd = struct.unpack_from('<II', x, 4); f = struct.unpack_from('<I', x, 24)[0]
    w, h = 1 << ((f >> 20) & 15), 1 << ((f >> 24) & 15); fmt = (f >> 8) & 255
    head = struct.unpack_from('<7I', x, 40); n = head[5 - 1 + 0] if 0 else struct.unpack_from('<I', x, 60)[0]
    g = [x[72 + 24 * i:96 + 24 * i] for i in range(n)]
    cc = {0x0C: b'DXT1', 0x0E: b'DXT3', 0x0F: b'DXT5'}[fmt]
    dds = b'DDS ' + struct.pack('<7I44x', 124, 0x1007, h, w, 0, 0, 0) + struct.pack('<II4s20x', 32, 4, cc) + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    return dict(w=w, h=h, fmt=fmt, head=head, glyphs=g, im=Image.open(io.BytesIO(dds + x[hd:tot])).convert('RGBA'))
