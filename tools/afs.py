# -*- coding: utf-8 -*-
"""AFS 묶음 읽기. python tools/afs.py <afs> → 목록"""
import struct, sys
def entries(d):
    assert d[:4]==b'AFS\0', d[:4]
    n=struct.unpack_from('<I',d,4)[0]; e=[struct.unpack_from('<II',d,8+8*i) for i in range(n)]
    nm=['']*n; o,z=struct.unpack_from('<II',d,8+8*n)
    if not o and e and e[0][0]>=8: o,z=struct.unpack_from('<II',d,e[0][0]-8)
    if o and z>=48*n and o+48*n<=len(d): nm=[d[o+48*i:o+48*i+32].split(b'\0')[0].decode('cp932','replace') for i in range(n)]
    return [(nm[i],a,s) for i,(a,s) in enumerate(e)]
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); d=open(sys.argv[1],'rb').read()
    for i,(n,a,s) in enumerate(entries(d)): print('%4d %9X %9d %-28s %s'%(i,a,s,n,d[a:a+16].hex(' ')))
