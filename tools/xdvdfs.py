# -*- coding: utf-8 -*-
"""XISO(XDVDFS) 파일 표 읽기(읽기 전용, 2026-12-17). python tools/xdvdfs.py <iso> → 목록"""
import struct, sys
def walk(f, base=0):
    f.seek(base+0x10000); h=f.read(0x800); assert h[:20]==b'MICROSOFT*XBOX*MEDIA','XDVDFS 아님'
    s,z=struct.unpack_from('<II',h,20); out=[]
    def rec(sec,size,path):
        if not size: return
        f.seek(base+sec*2048); d=f.read(size); st=[0]; seen=set()
        while st:
            o=st.pop()
            if o in seen or o+14>len(d): continue
            seen.add(o); l,r,s2,z2,at,n=struct.unpack_from('<HHIIBB',d,o)
            if l==0xFFFF: continue
            nm=d[o+14:o+14+n].decode('latin1'); p=path+'/'+nm
            if at&0x10: rec(s2,z2,p)
            else: out.append((p,s2,z2))
            for c in (l,r):
                if c: st.append(c*4)
    rec(s,z,''); return sorted(out)
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        for p,s,z in walk(f): print('%10d %9d %s'%(s,z,p))
