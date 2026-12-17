# 바탕 = 일본판(2026-12-17 북미판에서 바꿈: km/h·ps·kgm). 주소 = 일본판, 괄호 = 북미판
import struct,sys
NAMES=0x43CC08; MAP=0x43D528; COMMON=0x459980; COMMON_END=0x47B980; PICTAB=0x386454; PICID=0x33CEA8  # (각 +0x480)
LANGCALL=0x169C2E; LANGFN=0x189584  # (0x16A0BE, 0x189A14)
sys.stdout.reconfigure(encoding='utf-8')
d=open('work/disc_jp/default.xbe','rb').read(); B=struct.unpack_from('<I',d,0x104)[0]
S={}
h=struct.unpack_from('<I',d,0x120)[0]-B
for i in range(struct.unpack_from('<I',d,0x11c)[0]):
    fl,va,vs,ra,rs,na=struct.unpack_from('<6I',d,h+56*i); nm=d[na-B:na-B+20].split(b'\0')[0].decode(); S[nm]=(va,vs,ra,rs,fl)
def o2v(o):
    for n,(va,vs,ra,rs,fl) in S.items():
        if ra<=o<ra+rs: return va+o-ra
def v2o(v):
    for n,(va,vs,ra,rs,fl) in S.items():
        if va<=v<va+rs: return ra+v-va
def ws(o,lim=20000):
    e=o
    while d[e:e+2]!=b'\0\0' and e-o<lim: e+=2
    return d[o:e].decode('utf-16le','replace')
def sec(n): va,vs,ra,rs,fl=S[n]; return d[ra:ra+rs]
