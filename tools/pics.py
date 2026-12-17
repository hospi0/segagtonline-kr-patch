# -*- coding: utf-8 -*-
"""sprite.afs 그림 꺼내기: P('mainmenu','파일.dds') → 바로 선 RGBA"""
import sys, io, zipfile, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import afs, sheet
_D = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work/disc_jp/afs/sprite.afs'), 'rb').read()
Z = {n[8:-4]: zipfile.ZipFile(io.BytesIO(_D[a:a + s])) for n, a, s in afs.entries(_D) if _D[a:a + 2] == b'PK' and n.startswith('pic_spr_')}
def raw(z, f): return Z[z].read(f)
def P(z, f): return sheet.load(f, raw(z, f))
